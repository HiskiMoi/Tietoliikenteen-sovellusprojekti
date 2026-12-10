## Tietoliikenteen-sovellusprojekti


### Johdanto

Kyseessä on TVT25SPL-kouluprojekti toisen vuoden opiskelijoille. Projekissa tehdään tietokanta, johon tallennetaan Nordic Semiconductorsin nRF5340 DK -kehitysalustalta saatua kiihtyvyysdataa. Kiihtyvyysdata siirretään ensin Bluetooth Low Energyn avulla kehitysalustalta Raspberry Pille, josta se siirrettään edelleen Internetin välityksellä koulun hostaamalle Linux-palvelimelle. Kiihtyvyysdatalla opetetaan koneoppimismalli, joka arpoo kuusi keskipistettä ja siirtää niitä datan perusteella. Datasta piirretään kuvaaja.

Projektin tavoitteena on tutustua langattomaan tiedonsiirtoon Bluetooth Low Energyn ja Internetin yli eri protokollia käyttäen sekä erilaisiin koneoppimismalleihin.


### Ominaisuudet

nRF5340 DK -kehitysalustalla ja kiihtyvyysanturilla otetaan 6 kertaa 100 kpl kiihtyvyysmittauksia kehitysalustan nappia 2 painamalla. Kiihtyvyysanturi käännetään aina eri asentoon eri lukemien saamiseksi. 

l4_e2_sol -tehtäväpohjassa yhdistetyt adc- ja my_lbs-koodit muuttavat kiihtyvyysanturidatan analogisesta digitaaliseksi ja lähettää sen BLE:n välityksellä Raspberry Pille.

datan_lähetys.py kuuntelee nRF5340 DK:n lähettämää BLE-signaalia ja lähettää vastaanotetun datan Raspberry Piltä Ubuntu Linux-palvelimen tietokantaan ryhmän tunnuksella.

http_haku hakee ryhmän kiihtyvyysdatan tietokannasta selaimeen tarkasteltavaksi HTTP:n ja php-skriptien avulla.

mysql_haku hakee kaikki rawdata-taulun rivit MySQL-tietokannasta CSV-tiedostoon.


### Työkalut ja laitteet

Nordic Semiconductors nRF5340 DK
- Nordic Semiconductorsin valmistama kehitysalusta, jolle kirjoitetaan ohjelma kiihtyvyysdatan muuttamiseksi analogisesta digitaaliseksi ja sen siirtämiseen Bluetooth Low Energyn (BLE) välityksellä ja koneoppimismallit

Visual Studio Code
- Visual Studio Codea hyödynnetään projektissa C- ja Python-ohjelmien tekemiseen.

Raspberry Pi
- Raspberry Pi toimii projektissa välikätenä kiihtyvyysdatan siirtämisessä. nRF5340 DK lähettää Raspberrylle kiihtyvyysdatan BLE:n yli ja Raspberry lähettää sen edelleen Ubuntu Linux-palvelimelle TCP/IP-protokollalla Internetin yli.

Ubuntu Linux-palvelin
- Ubuntu Linux-palvelimella on tietokanta, johon kiihtyvyysdata tallennetaan ja josta sitä voi tarkastella verkkoselaimessa HTTP-pyynnöillä. Kiihtyvyysdata tallennetaan myös .csv-muotoon, josta se voidaan antaa koneoppimismallille opetusdataksi.

Github
- Toimii projektin ja dokumennoinnin etusivuna.

Arkkitehtuurikuva

![Arkkitehtuurikuva](documents/arkkitehtuurikuva.png)

Posteri

![Posteri](documents/tlsposteri.png)
