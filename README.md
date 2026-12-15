# Modelis no sistēmas datiem: rūpniecisko iekārtu dīkstāve

Mācību darbs: no neapstrādātiem sensoru datiem līdz modelim un secinājumiem.

Projekts nolasa trīs Makino ražošanas iekārtu dienas sensoru rādījumus
(spiedieni, temperatūras, vibrācijas, apgriezieni, griezes moments, griešanas spēks),
sakārto datus (`tirisana.py`), apmāca vienu scikit-learn modeli, kas pēc rādījumiem
nosaka, vai iekārta konkrētajā dienā bijusi atteices stāvoklī (`modelis.py`), un salīdzina
tā precizitāti ar bāzes līniju (vienmēr nosaukt biežāko atbildi). Rezultātu skaidrojums
ir failā `rezultati.md`.

## Kā palaist

Vajadzīgs Python 3.10 vai jaunāks. Bibliotēkas:

- pandas
- scikit-learn

Uzstādīšana: `pip install pandas scikit-learn`

Palaišana (no repozitorija mapes, šādā secībā):

```
python tirisana.py
python modelis.py
```

1. `tirisana.py` nolasa `dati/machine_downtime.csv` (oriģināls netiek mainīts), izvada rindu
   skaitu sākumā un beigās un saglabā sakārtotos datus failā `tirs.csv`.
2. `modelis.py` nolasa `tirs.csv`, sadala datus treniņa un testa daļā, apmāca modeli un izvada
   precizitāti blakus bāzes līnijai.

Pārbaudīts ar Python 3.12, pandas 3.0 un scikit-learn 1.9.

## Faili

- `dati/` - lejupielādētā datu kopa un `AVOTS.txt` ar avotu, datumu un licences piezīmi
- `tirisana.py` - datu tīrīšana
- `modelis.py` - modelis un bāzes līnija
- `tirs.csv` - sakārtotie dati
- `rezultati.md` - interpretācija, lēmums un pašvērtējums
