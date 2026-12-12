import os
import csv
import io
import urllib.request
from html.parser import HTMLParser
import numpy as np

URL = "http://172.20.241.102/measurements.php"
OMA_MAC = "F5:46:DC:79:69:36"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "src"))


class TaulukkoParseri(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rivit = []
        self.nykyinen_rivi = []
        self.nykyinen_solu = []
        self.solussa = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.nykyinen_rivi = []
        elif tag == "td":
            self.solussa = True
            self.nykyinen_solu = []

    def handle_data(self, data):
        if self.solussa:
            self.nykyinen_solu.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.solussa:
            self.nykyinen_rivi.append("".join(self.nykyinen_solu).strip())
            self.solussa = False
        elif tag == "tr" and self.nykyinen_rivi:
            self.rivit.append(self.nykyinen_rivi)


def _poimi_rivit(taulukko_rivit, mac_suodatin=None):
    rivit_kaikki = []
    rivit_mac = []

    for rivi in taulukko_rivit:
        mac_idx = next((i for i, solu in enumerate(rivi) if len(solu) == 17 and solu.count(":") == 5), None)
        if mac_idx is None or len(rivi) < mac_idx + 5:
            continue

        mac = rivi[mac_idx].upper()
        try:
            suunta = int(float(rivi[mac_idx + 1]))
            x = int(round(float(rivi[mac_idx + 2])))
            y = int(round(float(rivi[mac_idx + 3])))
            z = int(round(float(rivi[mac_idx + 4])))

            if 0 <= suunta <= 5:
                rivit_kaikki.append((suunta, x, y, z))
                if mac_suodatin and mac == mac_suodatin.upper():
                    rivit_mac.append((suunta, x, y, z))
        except ValueError:
            continue

    return rivit_mac if rivit_mac else rivit_kaikki


def hae_mitattu_data(url, mac_suodatin=None):
    with urllib.request.urlopen(url, timeout=5) as vastaus:
        html = vastaus.read().decode("utf-8", errors="ignore")

    parseri = TaulukkoParseri()
    parseri.feed(html)
    valitut = _poimi_rivit(parseri.rivit, mac_suodatin)

    if len({r[0] for r in valitut}) < 6:
        try:
            csv_url = f"{url}?download=csv"
            with urllib.request.urlopen(csv_url, timeout=5) as vastaus:
                teksti = vastaus.read().decode("utf-8", errors="ignore")
            if "<html" not in teksti.lower():
                erotin = ";" if teksti.count(";") > teksti.count(",") else ","
                lukija = csv.reader(io.StringIO(teksti), delimiter=erotin)
                csv_valitut = _poimi_rivit(list(lukija), mac_suodatin)
                if len(csv_valitut) > len(valitut):
                    valitut = csv_valitut
        except Exception:
            pass

    if not valitut:
        raise RuntimeError("Osoitteesta measurements.php ei löytynyt kelvollisia mittausrivejä (suunnat 0..5).")

    data = np.array(valitut, dtype=int)
    return data[:, 1:4], data[:, 0]


def opeta_kmeans(X, y):
    min_arvot = np.min(X, axis=0).astype(float)
    max_arvot = np.max(X, axis=0).astype(float)
    keskipisteet = min_arvot + np.random.rand(6, 3) * (max_arvot - min_arvot)

    while True:
        etaisyydet = np.linalg.norm(X[:, None, :] - keskipisteet[None, :, :], axis=2)
        voittajat = np.argmin(etaisyydet, axis=1)

        uudet = np.zeros_like(keskipisteet)
        for j in range(6):
            ryhma = X[voittajat == j]
            if len(ryhma) > 0:
                uudet[j] = np.mean(ryhma, axis=0)
            else:
                uudet[j] = min_arvot + np.random.rand(3) * (max_arvot - min_arvot)

        if np.allclose(keskipisteet, uudet, atol=1e-4):
            keskipisteet = uudet
            break
        keskipisteet = uudet

    oletus_ref = np.array([
        [1800, 1500, 1500],
        [1200, 1500, 1500],
        [1500, 1800, 1500],
        [1500, 1200, 1500],
        [1500, 1500, 1800],
        [1500, 1500, 1200],
    ], dtype=float)

    ref = np.array([
        np.mean(X[y == d], axis=0) if np.any(y == d) else oletus_ref[d]
        for d in range(6)
    ])

    etaisyys_matriisi = np.linalg.norm(ref[:, None, :] - keskipisteet[None, :, :], axis=2)
    jarjestetty = np.zeros_like(keskipisteet)
    for _ in range(6):
        r, c = np.unravel_index(np.argmin(etaisyys_matriisi), etaisyys_matriisi.shape)
        jarjestetty[r] = keskipisteet[c]
        etaisyys_matriisi[r, :] = np.inf
        etaisyys_matriisi[:, c] = np.inf

    return np.round(jarjestetty).astype(int)


def _gini(y):
    if len(y) == 0:
        return 0.0
    counts = np.bincount(y, minlength=6)
    probs = counts / len(y)
    return 1.0 - np.sum(probs ** 2)


def _rakenna_puu(X, y, syvyys, max_syvyys, nodes):
    node_idx = len(nodes)
    counts = np.bincount(y, minlength=6)
    enemmistoluokka = int(np.argmax(counts))
    nodes.append([-1, 0, -1, -1, enemmistoluokka])

    if syvyys >= max_syvyys or len(np.unique(y)) <= 1 or len(y) < 4:
        return node_idx

    paras_gini = _gini(y)
    paras_feat = -1
    paras_thresh = 0
    paras_mask = None

    piirteet = np.random.choice(3, size=2, replace=False)
    for feat in piirteet:
        arvot = np.unique(X[:, feat])
        if len(arvot) < 2:
            continue
        kynnykset = (arvot[:-1] + arvot[1:]) // 2
        for thresh in np.unique(kynnykset):
            vasen_mask = X[:, feat] <= thresh
            n_v = int(np.sum(vasen_mask))
            n_o = len(y) - n_v
            if n_v == 0 or n_o == 0:
                continue
            g = (n_v * _gini(y[vasen_mask]) + n_o * _gini(y[~vasen_mask])) / len(y)
            if g < paras_gini:
                paras_gini = g
                paras_feat = int(feat)
                paras_thresh = int(thresh)
                paras_mask = vasen_mask

    if paras_feat == -1:
        return node_idx

    vasen_idx = _rakenna_puu(X[paras_mask], y[paras_mask], syvyys + 1, max_syvyys, nodes)
    oikea_idx = _rakenna_puu(X[~paras_mask], y[~paras_mask], syvyys + 1, max_syvyys, nodes)
    nodes[node_idx] = [paras_feat, paras_thresh, vasen_idx, oikea_idx, enemmistoluokka]
    return node_idx


def opeta_ja_vie_random_forest(X, y, tiedostopolku, n_trees=10, max_syvyys=5):
    nodes = []
    roots = []
    n = len(y)

    for _ in range(n_trees):
        idx = np.random.choice(n, size=n, replace=True)
        root = _rakenna_puu(X[idx], y[idx], 0, max_syvyys, nodes)
        roots.append(root)

    with open(tiedostopolku, "w", encoding="utf-8") as f:
        f.write("#ifndef RANDOM_FOREST_MODEL_H\n")
        f.write("#define RANDOM_FOREST_MODEL_H\n\n")
        f.write(f"#define RF_N_TREES {n_trees}\n")
        f.write(f"#define RF_N_NODES {len(nodes)}\n\n")
        f.write(f"static const int rf_roots[RF_N_TREES] = {{{', '.join(map(str, roots))}}};\n\n")
        f.write("static const int rf_nodes[RF_N_NODES][5] = {\n")
        for i, node in enumerate(nodes):
            pilkku = "," if i < len(nodes) - 1 else ""
            f.write(f"    {{{node[0]}, {node[1]}, {node[2]}, {node[3]}, {node[4]}}}{pilkku}\n")
        f.write("};\n\n")
        f.write("static inline int rf_predict(const int xyz[3])\n")
        f.write("{\n")
        f.write("    int votes[6] = {0, 0, 0, 0, 0, 0};\n")
        f.write("    for (int t = 0; t < RF_N_TREES; t++) {\n")
        f.write("        int idx = rf_roots[t];\n")
        f.write("        while (rf_nodes[idx][0] != -1) {\n")
        f.write("            int feat = rf_nodes[idx][0];\n")
        f.write("            int thresh = rf_nodes[idx][1];\n")
        f.write("            if (xyz[feat] <= thresh) {\n")
        f.write("                idx = rf_nodes[idx][2];\n")
        f.write("            } else {\n")
        f.write("                idx = rf_nodes[idx][3];\n")
        f.write("            }\n")
        f.write("        }\n")
        f.write("        int cls = rf_nodes[idx][4];\n")
        f.write("        if (cls >= 0 && cls < 6) {\n")
        f.write("            votes[cls]++;\n")
        f.write("        }\n")
        f.write("    }\n")
        f.write("    int best_cls = 0;\n")
        f.write("    for (int c = 1; c < 6; c++) {\n")
        f.write("        if (votes[c] > votes[best_cls]) {\n")
        f.write("            best_cls = c;\n")
        f.write("        }\n")
        f.write("    }\n")
        f.write("    return best_cls;\n")
        f.write("}\n\n")
        f.write("#endif\n")


def tallenna_mitattu_data_h(X, y, tiedostopolku):
    with open(tiedostopolku, "w", encoding="utf-8") as f:
        f.write("#ifndef MITATTU_DATA_H\n")
        f.write("#define MITATTU_DATA_H\n\n")
        f.write(f"#define MITATTU_DATA_COUNT {len(y)}\n\n")
        f.write("static const int MITATTU_DATA[MITATTU_DATA_COUNT][4] = {\n")
        for i in range(len(y)):
            pilkku = "," if i < len(y) - 1 else ""
            f.write(f"    {{{y[i]}, {X[i, 0]}, {X[i, 1]}, {X[i, 2]}}}{pilkku}\n")
        f.write("};\n\n")
        f.write("#endif\n")


def tallenna_keskipisteet_h(cp, tiedostopolku):
    with open(tiedostopolku, "w", encoding="utf-8") as f:
        f.write("#ifndef KESKIPISTEET_H\n")
        f.write("#define KESKIPISTEET_H\n\n")
        f.write("int CP[6][3] = {\n")
        for i in range(6):
            pilkku = "," if i < 5 else ""
            f.write(f"    {{{cp[i, 0]}, {cp[i, 1]}, {cp[i, 2]}}}{pilkku}\n")
        f.write("};\n\n")
        f.write("#endif\n")


if __name__ == "__main__":
    os.makedirs(SRC_DIR, exist_ok=True)
    X, y = hae_mitattu_data(URL, OMA_MAC)
    print(f"Haettiin yhteensä {len(y)} riviä osoitteesta {URL}")
    for d in range(6):
        print(f"  Suunta {d}: {np.sum(y == d)} riviä")

    cp = opeta_kmeans(X, y)
    tallenna_mitattu_data_h(X, y, os.path.join(SRC_DIR, "mitattu_data.h"))
    tallenna_keskipisteet_h(cp, os.path.join(SRC_DIR, "keskipisteet.h"))
    opeta_ja_vie_random_forest(X, y, os.path.join(SRC_DIR, "random_forest_model.h"))

    print("Päivitettiin tiedostot: src/mitattu_data.h, src/keskipisteet.h, src/random_forest_model.h")
