"""modelis.py - modeļa apmācība un salīdzināšana ar bāzes līniju.

Nolasa tirs.csv, sadala datus treniņa un testa daļā, apmāca vienu scikit-learn
modeli (RandomForestClassifier) un salīdzina tā precizitāti ar bāzes līniju.

Palaišana (no repozitorija mapes):  python modelis.py   (vispirms jāizpilda tirisana.py)
"""

from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

MAPE = Path(__file__).parent
df = pd.read_csv(MAPE / "tirs.csv")

# Ko prognozējam: kolonnu Downtime (1 = iekārta stāv atteices dēļ, 0 = nav atteices).
y = df["Downtime"]

# No kā prognozējam: sensoru rādījumi + iekārtas nosaukums.
# Datumu neizmantojam, jo jaunai dienai modelim jāspēj strādāt tikai pēc sensoru rādījumiem.
X = df.drop(columns=["Downtime", "Date"])
X = pd.get_dummies(X, columns=["Machine_ID"], dtype=int)  # iekārtas nosaukumu pārvērš 0/1 kolonnās

# Sadalām: 80% treniņam, 20% testam. stratify=y saglabā atteiču īpatsvaru abās daļās,
# random_state=42 liek sadalījumu katrā palaišanas reizē darīt vienādi.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Treniņa rindas: {len(X_train)}, testa rindas: {len(X_test)}")

# Viens modelis: nejaušo koku mežs (daudz lēmumu koku, kas balso kopā).
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# Precizitāte uz testa datiem (modelis šīs rindas treniņā nav redzējis).
y_pred = model.predict(X_test)
precizitate = accuracy_score(y_test, y_pred)

# Bāzes līnija: kāda būtu precizitāte, ja VIENMĒR nosauktu biežāko atbildi no treniņa datiem.
biezaka_atbilde = y_train.mode()[0]
bazes_linija = (y_test == biezaka_atbilde).mean()

print()
print(f"Modeļa precizitāte uz testa datiem : {precizitate:.3f}")
print(f"Bāzes līnija (vienmēr '{biezaka_atbilde}')     : {bazes_linija:.3f}")
if precizitate > bazes_linija:
    starpiba = (precizitate - bazes_linija) * 100
    print(f"Modelis PĀRSPĒJ bāzes līniju par {starpiba:.1f} procentpunktiem.")
else:
    print("Modelis NEPĀRSPĒJ bāzes līniju - tas nav labāks par vienkāršu biežākās atbildes minēšanu.")

# Kļūdu veidi: kuros virzienos modelis kļūdās (vajadzīgs interpretācijai rezultati.md).
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
print()
print(f"Pareizi atpazītas atteices        : {tp}")
print(f"Pareizi atpazītas 'nav atteices'  : {tn}")
print(f"Nepamatota trauksme (modelis: atteice, īstenībā nav): {fp}")
print(f"Nepamanīta atteice (modelis: nav atteices, īstenībā ir): {fn}")

# Kuri rādītāji modelim bijuši svarīgākie.
svarigums = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
print()
print("Pieci svarīgākie rādītāji:")
print(svarigums.head(5).round(3).to_string())
