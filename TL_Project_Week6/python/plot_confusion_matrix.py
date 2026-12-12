import sys
import serial
import numpy as np
import matplotlib.pyplot as plt

def lue_matriisi_sarjaportista(portti, baudrate=115200):
    cm = np.zeros((6, 6), dtype=int)
    suunnat = ["0: X+", "1: X-", "2: Y+", "3: Y-", "4: Z+", "5: Z-"]

    print(f"Avataan sarjaportti {portti} ({baudrate} baud)...")
    print("Paina nRF5340 DK:n Button 1 -nappia (tai RESET) tulostaaksesi Confusion Matrixin.")

    with serial.Serial(portti, baudrate, timeout=1) as ser:
        lukemassa = False
        while True:
            rivi = ser.readline().decode("utf-8", errors="ignore").strip()
            if not rivi:
                continue
            print(rivi)

            if "CM_START" in rivi:
                lukemassa = True
                continue
            if "CM_END" in rivi and lukemassa:
                break

            if rivi.startswith("cp") and ":" in rivi:
                otsikko, arvot_str = rivi.split(":", 1)
                rivi_idx = int(otsikko.replace("cp", "").strip()) - 1
                arvot = [int(x) for x in arvot_str.strip().split()]
                if 0 <= rivi_idx < 6 and len(arvot) == 6:
                    cm[rivi_idx] = arvot
                    if rivi_idx == 5 and not lukemassa:
                        break

    return cm, suunnat

def piirra_matriisi(cm, suunnat, tallennuspolku, otsikko):
    fig, ax = plt.subplots(figsize=(8, 6.5))
    im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
    plt.colorbar(im, ax=ax)

    ax.set_title(otsikko)
    ax.set_ylabel("Todellinen suunta (valittuSuunta)")
    ax.set_xlabel("Ennustettu suunta (tunnistettuSuunta)")

    ax.set_xticks(range(6))
    ax.set_yticks(range(6))
    ax.set_xticklabels(suunnat)
    ax.set_yticklabels(suunnat)

    kynnys = cm.max() / 2.0 if cm.max() > 0 else 0
    for i in range(6):
        for j in range(6):
            ax.text(
                j, i, str(cm[i, j]),
                ha="center", va="center",
                fontweight="bold",
                color="white" if cm[i, j] > kynnys else "black"
            )

    plt.tight_layout()
    plt.savefig(tallennuspolku, dpi=150)
    print(f"Tallennettu kuva: {tallennuspolku}")
    plt.show()

if __name__ == "__main__":
    portti = sys.argv[1] if len(sys.argv) > 1 else "COM6"
    tiedosto = sys.argv[2] if len(sys.argv) > 2 else "confusion_matrix.png"
    otsikko = sys.argv[3] if len(sys.argv) > 3 else "Confusion Matrix (nRF5340 DK)"

    cm, suunnat = lue_matriisi_sarjaportista(portti)
    piirra_matriisi(cm, suunnat, tiedosto, otsikko)
