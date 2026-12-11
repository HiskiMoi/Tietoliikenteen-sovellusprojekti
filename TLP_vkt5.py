import re
import urllib.request
import numpy as np
import matplotlib.pyplot as plt

URL = "http://172.20.241.102/measurements.php"
OMA_MAC = "F5:46:DC:79:69:36"

html = urllib.request.urlopen(URL, timeout=5).read().decode("utf-8", errors="ignore")
rivit = [
    [re.sub(r"<[^>]+>", "", solu).strip() for solu in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S)
]

data = []
for rivi in rivit:
    mac_idx = next((i for i, s in enumerate(rivi) if len(s) == 17 and s.count(":") == 5), None)
    if mac_idx is not None and len(rivi) >= mac_idx + 5:
        if not OMA_MAC or rivi[mac_idx].upper() == OMA_MAC.upper():
            try:
                suunta = int(float(rivi[mac_idx + 1]))
                if 0 <= suunta <= 5:
                    data.append([suunta, float(rivi[mac_idx + 2]), float(rivi[mac_idx + 3]), float(rivi[mac_idx + 4])])
            except ValueError:
                pass

data = np.array(data)
valittuSuunta = data[:, 0].astype(int)
mitattuData = data[:, 1:4]
print(f"Haettiin {len(mitattuData)} mittausriviä osoitteesta {URL}")

min_arvot = mitattuData.min(axis=0)
max_arvot = mitattuData.max(axis=0)
keskipisteet = min_arvot + np.random.rand(6, 3) * (max_arvot - min_arvot)

while True:
    voittajat = np.argmin(np.linalg.norm(mitattuData[:, None] - keskipisteet, axis=2), axis=1)
    uudet = np.array([
        mitattuData[voittajat == j].mean(axis=0) if np.any(voittajat == j)
        else min_arvot + np.random.rand(3) * (max_arvot - min_arvot)
        for j in range(6)
    ])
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
referenssit = np.array([
    mitattuData[valittuSuunta == d].mean(axis=0) if np.any(valittuSuunta == d) else oletus_ref[d]
    for d in range(6)
])

etaisyys_matriisi = np.linalg.norm(referenssit[:, None] - keskipisteet, axis=2)
jarjestetyt_kp = np.zeros_like(keskipisteet)
for _ in range(6):
    r, c = np.unravel_index(np.argmin(etaisyys_matriisi), etaisyys_matriisi.shape)
    jarjestetyt_kp[r] = keskipisteet[c]
    etaisyys_matriisi[r, :] = np.inf
    etaisyys_matriisi[:, c] = np.inf
keskipisteet = jarjestetyt_kp

kp_int = np.round(keskipisteet).astype(int)
print("Opitut keskipisteet:\n", kp_int)

rivit_h = ",\n".join(f"    {{{r[0]}, {r[1]}, {r[2]}}}" for r in kp_int)
with open("keskipisteet.h", "w", encoding="utf-8") as f:
    f.write(f"#ifndef KESKIPISTEET_H\n#define KESKIPISTEET_H\n\nint CP[6][3] = {{\n{rivit_h}\n}};\n\n#endif\n")

tunnistettuSuunta = np.argmin(np.linalg.norm(mitattuData[:, None] - keskipisteet, axis=2), axis=1)
cm = np.zeros((6, 6), dtype=int)
np.add.at(cm, (valittuSuunta, tunnistettuSuunta), 1)
suunnat = ["0: X+", "1: X-", "2: Y+", "3: Y-", "4: Z+", "5: Z-"]

fig1, ax1 = plt.subplots(figsize=(8, 6.5))
im = ax1.imshow(cm, cmap="Blues")
plt.colorbar(im, ax=ax1)
ax1.set_title("K-means Confusion Matrix (Mitattu data)")
ax1.set_ylabel("Todellinen suunta (valittuSuunta)")
ax1.set_xlabel("Ennustettu suunta (tunnistettuSuunta)")
ax1.set_xticks(range(6))
ax1.set_yticks(range(6))
ax1.set_xticklabels(suunnat)
ax1.set_yticklabels(suunnat)
for i in range(6):
    for j in range(6):
        ax1.text(j, i, str(cm[i, j]), ha="center", va="center", fontweight="bold",
                 color="white" if cm[i, j] > cm.max() / 2 else "black")
plt.tight_layout()

fig2 = plt.figure(figsize=(9, 7))
ax2 = fig2.add_subplot(111, projection="3d")
for d in range(6):
    pisteet = mitattuData[valittuSuunta == d]
    ax2.scatter(pisteet[:, 0], pisteet[:, 1], pisteet[:, 2], label=suunnat[d], alpha=0.6, s=20)
ax2.scatter(keskipisteet[:, 0], keskipisteet[:, 1], keskipisteet[:, 2],
            color="black", marker="X", s=220, label="Keskipisteet (CP)")
for i, kp in enumerate(keskipisteet):
    ax2.text(kp[0], kp[1], kp[2], f"  CP{i}", color="black", fontweight="bold")
for i in range(len(mitattuData)):
    kp = keskipisteet[tunnistettuSuunta[i]]
    ax2.plot([kp[0], mitattuData[i, 0]], [kp[1], mitattuData[i, 1]], [kp[2], mitattuData[i, 2]],
             color="gray", alpha=0.12, linewidth=0.6)
ax2.set_title("Mitattu data ja K-means keskipisteet (3D)")
ax2.set_xlabel("X-akseli")
ax2.set_ylabel("Y-akseli")
ax2.set_zlabel("Z-akseli")
ax2.legend()
plt.tight_layout()

plt.show()
