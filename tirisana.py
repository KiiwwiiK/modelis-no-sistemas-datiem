"""tirisana.py - datu sagatavošana.

Nolasa neapstrādātos datus no dati/machine_downtime.csv un saglabā sakārtotu
failu tirs.csv. Oriģinālais fails netiek mainīts - tas tiek tikai nolasīts.

Palaišana (no repozitorija mapes):  python tirisana.py
"""

from pathlib import Path

import pandas as pd

MAPE = Path(__file__).parent  # mape, kurā atrodas šis skripts
SAKUMA_FAILS = MAPE / "dati" / "machine_downtime.csv"
REZULTATA_FAILS = MAPE / "tirs.csv"

df = pd.read_csv(SAKUMA_FAILS)
rindas_sakuma = len(df)
print(f"Rindu skaits sākumā: {rindas_sakuma}")

# 1. solis: datumu pārvērš no teksta īstā datuma tipā.
# Kolonna Date failā ir teksts formātā dd-mm-gggg (piem. 31-12-2021), un kā teksts to nevar pareizi kārtot.
df["Date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y")

# 2. solis: rindas sakārto pēc datuma.
# Failā rindas nav hronoloģiskā secībā (31-12-2021 seko 31-05-2022 un 31-03-2022), tāpēc sakārto, lai dati būtu pārskatāmi.
df = df.sort_values("Date", kind="stable").reset_index(drop=True)

# 3. solis: noņem kolonnu Assembly_Line_No.
# Katrai iekārtai (Machine_ID) šajos datos ir tieši viena montāžas līnija, tāpēc šī kolonna atkārto to pašu informāciju.
viena_linija = df.groupby("Machine_ID")["Assembly_Line_No"].nunique().max() == 1
viena_iekarta = df.groupby("Assembly_Line_No")["Machine_ID"].nunique().max() == 1
assert viena_linija and viena_iekarta, "Machine_ID un Assembly_Line_No nav viens pret vienu"
df = df.drop(columns=["Assembly_Line_No"])

# 4. solis: mērķa kolonnu Downtime pārvērš par skaitļiem (1 = atteice, 0 = nav atteices).
# Failā tā ir teksts ('Machine_Failure' / 'No_Machine_Failure'), bet scikit-learn modelim vajadzīgi skaitļi.
df["Downtime"] = (df["Downtime"] == "Machine_Failure").astype(int)

# 5. solis: pārbauda un izmet pilnīgi vienādas rindas (dublikātus).
# Dublikāts varētu nonākt gan treniņa, gan testa daļā un mākslīgi uzlabot precizitāti; šajā datu kopā to gan nav (0), pārbaude to apstiprina.
dublikati = df.duplicated().sum()
df = df.drop_duplicates()
print(f"Izmesti dublikāti: {dublikati}")

# 6. solis: neiespējamas negatīvas vērtības aizstāj ar trūkstošu vērtību (NaN).
# Spiediens un vibrācija nevar būt negatīvi, bet datos ir, piemēram, -14,3 bar hidrauliskajam spiedienam un -0,46 vibrācijai - tie ir sensoru kļūdas.
# Nulles (Spindle_Speed(RPM) = 0, Torque(Nm) = 0) netiek aiztiktas: iekārta atteices brīdī var stāvēt, un visas 7 nulles apgriezienos ir tieši atteices rindās.
nedrikst_but_negativas = [
    "Hydraulic_Pressure(bar)",
    "Coolant_Pressure(bar)",
    "Air_System_Pressure(bar)",
    "Spindle_Vibration",
    "Tool_Vibration",
]
for kolonna in nedrikst_but_negativas:
    negativas = (df[kolonna] < 0).sum()
    df[kolonna] = df[kolonna].mask(df[kolonna] < 0)  # mask(...) liek NaN tur, kur nosacījums ir patiess
    print(f"Negatīvas vērtības kolonnā {kolonna}: {negativas}")

# 7. solis: izmet rindas ar jebkuru trūkstošu vērtību.
# Trūkstošu rādījumu ir maz (apmēram 5% rindu), tāpēc labāk izmest šīs rindas, nekā izdomāt sensoru rādījumus, kurus iekārta nekad nav izmērījusi.
tuksas_rindas = df.isna().any(axis=1).sum()
print(f"Rindas ar trūkstošām vērtībām (tiks izmestas): {tuksas_rindas}")
df = df.dropna().reset_index(drop=True)

df.to_csv(REZULTATA_FAILS, index=False)

rindas_beigas = len(df)
print(f"Rindu skaits sākumā: {rindas_sakuma}")
print(f"Rindu skaits beigās: {rindas_beigas}")
print(f"Kopā izmestas rindas: {rindas_sakuma - rindas_beigas}")
print(f"Sakārtotie dati saglabāti: {REZULTATA_FAILS.name}")
