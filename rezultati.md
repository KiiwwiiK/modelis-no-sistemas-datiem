# Rezultāti un interpretācija

## 1. Kas ir šie dati un no kurienes tie nāk?

Datu kopa "Predicting Industrial Machine Downtime" ir rūpniecisko iekārtu dienas sensoru rādījumi. Tajā ir 2500 rindu un 16 kolonnu par trīs Makino iekārtām (no 2021. gada novembra līdz 2022. gada jūnijam). Katrā rindā ir viena iekārtas diena: spiedieni, temperatūras, vibrācijas, vārpstas apgriezieni, spriegums, griezes moments, griešanas spēks un atzīme `Downtime`, vai iekārta tajā dienā stāvēja atteices dēļ.

Datu kopa ir DataCamp izaicinājuma dati. Es to lejupielādēju no GitHub lietotāja mikel-imaz repozitorija (saite un datums ir `dati/AVOTS.txt`). Nav skaidrs, vai dati ir reāli vai sintētiski, un to uzskatu par ierobežojumu (skat. 3. punktu).

## 2. Kas ar datiem bija nepareizi un ko es ar tiem izdarīju?

- **Trūkstošas vērtības.** 143 tukšas šūnas 12 sensoru kolonnās (no 6 līdz 21 katrā), kas skar 119 rindas. Šīs rindas izmetu, jo to ir tikai ap 5% un es negribēju izdomāt sensoru rādījumus.
- **Neiespējamas vērtības.** Hidrauliskais spiediens -14,3 bar un vārpstas vibrācija -0,46 (abas nevar būt negatīvas). Pārvērsu par trūkstošām un izmetu šīs 2 rindas. Nulles apgriezienos (7 rindas) atstāju, jo visas ir atteices rindās un iekārta tad var stāvēt.
- **Nepareizi datu tipi.** Datums bija teksts (`31-12-2021`), mērķa kolonna arī teksts (`Machine_Failure`). Datumu pārvērtu par datuma tipu, atteici par 1 un 0.
- **Nesakārtots formāts.** Rindas nebija pēc datuma, tāpēc sakārtoju hronoloģiski.
- **Lieka kolonna.** `Assembly_Line_No` katrai iekārtai atbilst tieši vienai vērtībai, tāpēc to noņēmu.
- **Dublikāti.** Pārbaudīju, to nebija (0).

Rezultātā bija 2500 rindu, palika 2379 (izmestas 121).

Divas lietas, ko pamanīju vēlāk un kas nav "salabotas":

- Trūkstošie rādījumi nav nejauši: no 119 rindām ar tukšumiem atteice ir tikai 28,6%, bet visos datos 50,6%. Izmetot tās, atteiču īpatsvars pieauga līdz 51,7%.
- Hidrauliskais spiediens atšķiras pēc pieraksta veida: visās 1225 "nav atteices" rindās, kurās tas ir norādīts, ir vairāk nekā 2 cipari aiz komata (no 1226), bet nevienā no 1264 atteices rindām. Tas liecina, ka abu grupu dati ir iegūti vai apstrādāti atšķirīgi. Es nezinu iemeslu.

## 3. Ko modelis prognozē un cik labi? Salīdzinājums ar bāzes līniju

Modelis (RandomForestClassifier) pēc vienas iekārtas dienas sensoru rādījumiem prognozē, vai iekārta tajā dienā ir atteices stāvoklī (1) vai nav (0). Tas nav prognoze par nākotni, bet atteices stāvokļa atpazīšana.

| | Precizitāte uz testa datiem (476 rindas) |
|---|---|
| Modelis | **0,989** (471 no 476 pareizi) |
| Bāzes līnija (vienmēr "atteice") | **0,517** |

Modelis bāzes līniju pārspēj par 47,3 procentpunktiem, tātad tas patiešām atrod likumsakarības, nevis min biežāko atbildi. No 246 īstajām atteicēm atrastas 243, no 230 "nav atteices" rindām 228 pareizi. Svarīgākie rādītāji: griezes moments, hidrauliskais spiediens, griešanas spēks, dzesēšanas šķidruma spiediens.

Tik augsts rezultāts ir aizdomīgi labs, tāpēc to nevar uzskatīt par pierādījumu, ka modelis strādātu reālā ražotnē:

- tas ir viens sadalījums uz 476 rindām (viena rinda ir 0,2 procentpunkti);
- 2. punktā aprakstītā atšķirība hidrauliskā spiediena pierakstā liecina, ka grupas atšķiras pēc datu izcelsmes, ne tikai pēc fizikas;
- modelis redzējis tikai trīs iekārtas.

## 4. Ko es darītu ar šī modeļa prognozi?

Ja iekārtas dienas rādījumiem modelis prognozē "atteice" (1), sistēma automātiski izveido remonta pieteikumu ar augstu prioritāti un nosūta tehniķim paziņojumu. Tehniķis pirms nākamās maiņas pārbauda hidraulisko spiedienu, griezes momentu un griešanas spēku (modeļa svarīgākos rādītājus) un lemj, vai iekārtu apturēt. Iekārtu automātiski neapturu, lēmumu pieņem cilvēks.

## 5. Kas notiek, ja modelis kļūdas?

**Nepamatota trauksme** (modelis saka "atteice", īstenībā nav). Tehniķis velti pārbauda iekārtu, kas izmaksā darba laiku un dažkārt īsu apstāšanos. Ja tādu trauksmju ir daudz, cilvēki sāk paziņojumus ignorēt. Testā tādu bija 2 no 230.

**Nepamanīta problēma** (modelis saka "nav atteices", īstenībā ir). Iekārta turpina strādāt bojātā stāvoklī, kas var radīt brāķi (iekārtas ražo aviācijas, auto un medicīnas detaļas) un lielāku bojājumu vai ilgāku neplānotu dīkstāvi. Šo kļūdu neviens nepamana, jo trauksmes nav. Testā tādu bija 3 no 246.

**Sliktāka ir nepamanītā problēma.** Nepamatotas trauksmes cena ir viena pārbaude, bet nepamanīta problēma var maksāt brāķi un lielu remontu, un par to uzzina par vēlu. Piebilde: šajos datos atteices ir apmēram puse no dienām, reālā ražotnē tās ir retas. Ar tādu pašu kļūdu īpatsvaru lielākā daļa trauksmju tad būtu nepamatotas.

## 6. Ko ar šo modeli NEDRĪKST darīt

Nedrīkst uz modeļa atbildes "nav atteices" pamata atcelt plānoto apskati vai ļaut iekārtai strādāt bez pārbaudes. Iemesli: modelis atpazīst stāvokli tajā pašā dienā, nevis paredz, kas notiks rīt, tāpēc "0" nenozīmē, ka iekārta nenolūzīs. Turklāt tas pārbaudīts tikai uz vienas datu kopas ar trīs iekārtām un vienu testu, tāpēc uz citām iekārtām un citiem apstākļiem tas var kļūdīties daudz biežāk.

## Pašvērtējums

Izdevās izveidot pilnu ķēdi no neapstrādātā faila līdz modelim un secinājumiem un parādīt, ka modelis bāzes līniju skaidri pārspēj (0,989 pret 0,517). Neizdevās noskaidrot, vai dati ir reāli vai sintētiski, un tāpēc nevar zināt, vai tik augsta precizitāte pārnestos uz īstu ražotni. Nākamreiz es pārbaudītu rezultātu ar vairākiem datu sadalījumiem un meklētu datus, kuros ir arī prognoze uz priekšu (piemēram, atteice nākamajā nedēļā), nevis tikai tās pašas dienas stāvoklis.
