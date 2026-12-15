# Papildomi bandymai (Klaudija)

Komandos failai nekeisti. Visi skriptai naudoja `improved_gru.ipynb` paruošimo celę, todėl duomenys, langai, vertinimas
ir pusės A / B yra tokie patys kaip ten. Paleisti iš šio aplanko (`python sensors.py`, `python new_ideas.py`), kiekvienas ~5–15 min CPU.
Rekomenduojamas modelis visur: DAE σ = 0,5, 6 IMU, L = 9, trys paleidimai (seed 0, 1, 2).

## 1. Mokymas be vieno jutiklio (`sensors.py`, `runs_sensors.csv`)

| Duomenys | Eilučių AUROC |
|---|---|
| Tik pagreitis (3 stulpeliai) | 0,778 |
| Tik magnetinis laukas (3 stulpeliai) | 0,767 |
| Abu (komandos rekomenduojamas modelis) | 0,843 |

Abu jutikliai papildo vienas kitą. Pagreitis rodo gravitacijos kryptį ir purtymą, magnetinis laukas rodo pasisukimą Žemės lauko atžvilgiu.
Netinka tik absoliutus magnetinio lauko lygis, nes jis priklauso nuo sesijos (komandos EXPERIMENTS.md 1 ir 5.2 skyriai).

## 2. Kitos idėjos be vėlavimo (`new_ideas.py`, `naujos_idejos.csv`)

Fiksuotas sąrašas, parinkta pagal pusę A, tikrinta pusėje B. TP / FP imti tada, kai pažymima ~36 % langų.

| Idėja | AUROC | Rasta iš 39 |
|---|---|---|
| Komandos DAE | 0,843 | 36 |
| Mokymas nepersidengiančiais langais (1 202 vietoj 10 578) | 0,851 | 33 |
| Du langų ilgiai (9 ir 5) | 0,846 | 36 |
| DAE + pasvirimo kampas nuo ankstesnių sesijos eilučių | 0,843 | 36 |
| DAE + Isolation Forest | 0,832 | 36 |
| Kiekvieno kanalo klaida normuota atskirai | 0,825–0,834 | 35–36 |
| Vien pasvirimo kampas (be tinklo) | 0,799 | 36 |

Pastaba: du langų ilgiai kartu yra artimi komandos 9a bandymui (L = 6 tik sesijų pradžioms). Čia L = 5 vertina visas eilutes.
Langų ilgiai 5–10 ir 20 jau tirti (EXPERIMENTS.md 2 ir 5.3 skyriai); ilgesni langai (12–20) su denoising modeliu išbandyti žemiau (3 skyrius).

Nė vienas pagerėjimas nėra patikimas: geriausio (nepersidengiantys langai) skirtumo nuo komandos DAE pusėje B 95 % intervalas
buvo [-0,015; 0,024] ir prie q95 randama 33 anomalijos vietoj 36. Testas turi tik apie 3 sesijas su žymomis patikros pusėje.

## 3. Ilgesni langai su triukšmu (`ilgesni_langai.py`, `ilgesni_langai.csv`)

DAE σ = 0,5, 6 IMU, tie patys hiperparametrai kaip komandos (h 16, latent 8, validacijos sesijos), 3 paleidimai.
Ilgesnis langas nepasiekia sesijos pradžių, todėl visi ilgiai lyginami tose pačiose 1 140 eilučių (iš 1 210 CORE), 38 % teigiamų.

| L | AUROC | Pusė A | Pusė B | AUPRC | Žymos, kurias pasiekia bent viena eilutė |
|---|---|---|---|---|---|
| 9 | 0,853 | 0,836 | 0,874 | 0,784 | 36 |
| 12 | 0,838 | 0,827 | 0,857 | 0,744 | 36 |
| 15 | 0,831 | 0,822 | 0,842 | 0,713 | 34 |
| 20 | 0,836 | 0,837 | 0,834 | 0,699 | 32 |

Ilgesni langai negerina: AUROC mažesnis, AUPRC krinta nuo 0,784 iki 0,699, pasiekiama mažiau žymų.
Skirtumo nuo L = 9 95 % intervalai (sesijų bootstrap) dažniausiai apima 0: pvz. L = 12 pusėje B [-0,049; 0,015], visose bendrose
eilutėse [-0,040; 0,001]. Kryptis nuosekliai neigiama, bet statistiškai neįrodyta (testo sesijų mažai). Hiperparametrai nederinti pagal L.

## 4. Kodėl nepersidengiančių langų AUROC didesnis (`nonoverlap_why.py`, `nonoverlap_why.csv`)

Tas pats DAE, trys paleidimai kiekvienam būdui (nepersidengiantiems langams dar trys pradžios poslinkiai 0, 4, 8).

| Mokymas | Mokymo žingsnių | AUROC |
|---|---|---|
| Persidengiantys langai, iki 60 epochų (komandos) | ~6 140 | 0,843 |
| Persidengiantys langai, 7 epochos | ~1 160 | 0,849 |
| Nepersidengiantys langai, 60 epochų | ~1 120 | 0,851 |
| Nepersidengiantys langai, iki 600 epochų | ~2 150 | 0,845 |

AUROC kinta kartu su mokymo trukme, o ne su langų persidengimu. Skirtumai nedideli, sklaida tarp paleidimų 0,003–0,006.
Skriptas į šį aplanką perkeltas vėliau ir čia dar nepaleistas iš naujo (tik patikrinta, kad kompiliuojasi).
