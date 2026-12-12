# TL_Project_Week6 (Valmiiksi mitattu data: measurements.php)

Projekti ei enää mittaa anturia eikä käytä Bluetoothia. Data haetaan osoitteesta `http://172.20.241.102/measurements.php` ja luokitellaan suoraan nRF5340 DK -kortilla.

## Käyttöohje

1. **Hae mitattu data osoitteesta `http://172.20.241.102/measurements.php`:**
   ```powershell
   cd C:\TL_Project_Week6\python
   python hae_ja_opeta.py
   ```
2. **Käännä ja flashaa nRF5340 DK VS Codessa:**
   - Aja **Pristine Build** ja **Flash** (`nrf5340dk_nrf5340_cpuapp`).
   - Kortti luokittelee kaiken haetun datan **automaattisesti heti käynnistyessä** ja tulostaa Confusion Matrixin sarjaporttiin.
3. **Painikkeet nRF5340 DK -kortilla:**
   - **Button 1:** Tulosta Confusion Matrix sarjaporttiin (`COM6`)
   - **Button 2:** Vaihda malli (`K-means` <-> `Random Forest`), luokittele ja tulosta matriisi
   - **Button 4:** Luokittele kaikki haetut rivit uudelleen
4. **Piirrä ja tallenna Confusion Matrix PC:llä (sulje VS Coden sarjaporttimonitori ensin):**
   ```powershell
   python plot_confusion_matrix.py COM6 ..\confusion_matrix_kmeans.png "K-means Confusion Matrix"
   ```
