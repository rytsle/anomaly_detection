"""Report text (Lithuanian) and tables. Inline markup: *italic*, [@key] or [@a; @b] citations.

Numbers from the CSVs are pulled through data.py; numbers that exist only in notebook outputs or in
deep_dive/*_output.txt are typed in and listed in report/README.md with their source.

Terms used throughout: žyma = labelled anomaly; aliarmas / aliarmą sukėlęs langas = what a detector flags;
koduotojas / dekoduotojas = encoder / decoder; įterpimas = synthetic-anomaly injection.
Citations go at the end of the sentence (KTU memo: no "Autorius (metai) teigia" constructions).
"""

import data as D
from data import f3, n1, pct, pm

AN = D.paper_repro()
AT = D.attention()
IM = D.improved()
UN = D.unconventional()
UD = D.unconventional_display()
VS = D.variant_study()

REC = "DAE σ=0.5 imu6 L=9"  # recommended model
BASE = "GRU imu6 | paper prep (repro)"
VAL = "GRU imu6 | + validation sessions"
SESS = "GRU imu6 | + windows inside sessions"
IF_STATS = "score no network: window stats → Isolation Forest"
NORM = "GRU imu6+norm | session+val"
MLP_RAW = "MLP, raw window (54 numbers)"
MLP_IMG = "MLP, window as images (GASF + recurrence)"
GBM = "Gradient boosting, physical window features"
ROCKET = "ROCKET (random convolutions) + ridge"
LOGREG = "LogReg, physical window features"


def a(name, col="auroc"):
    return IM.loc[name, col]


def tpfp(row):
    return f"{n1(row.tp)} / {n1(row.fp)}"


# ---------------------------------------------------------------- references (KTU, alphabetical)
# (sort key, authors in bold, year, title + "In: ", source in italics, rest)
SEEN = "(žiūrėta 2026-12-13)"
REFS = {
    "bahdanau": ("Bahdanau", "Bahdanau, D.; Cho, K.; Bengio, Y.", "2015",
                 "Neural machine translation by jointly learning to align and translate. In: ",
                 "3rd International Conference on Learning Representations (ICLR 2015)",
                 f". Prieiga internete: https://arxiv.org/abs/1409.0473 {SEEN}."),
    "chandola": ("Chandola", "Chandola, V.; Banerjee, A.; Kumar, V.", "2009", "Anomaly detection: a survey. ",
                 "ACM Computing Surveys",
                 f" 41 (3), 1–58. DOI: https://doi.org/10.1145/1541880.1541882 {SEEN}."),
    "cho": ("Cho", "Cho, K.; van Merriënboer, B.; Gulcehre, C.; Bahdanau, D.; Bougares, F.; Schwenk, H.; Bengio, Y.",
            "2014", "Learning phrase representations using RNN encoder-decoder for statistical machine translation. In: ",
            "Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP)",
            f", 1724–1734. Association for Computational Linguistics. DOI: https://doi.org/10.3115/v1/D14-1179 {SEEN}."),
    "dempster": ("Dempster", "Dempster, A.; Petitjean, F.; Webb, G. I.", "2020",
                 "ROCKET: exceptionally fast and accurate time series classification using random convolutional kernels. ",
                 "Data Mining and Knowledge Discovery",
                 f" 34 (5), 1454–1495. DOI: https://doi.org/10.1007/s10618-020-00701-z {SEEN}."),
    "eckmann": ("Eckmann", "Eckmann, J.-P.; Oliffson Kamphorst, S.; Ruelle, D.", "1987",
                "Recurrence plots of dynamical systems. ", "Europhysics Letters",
                f" 4 (9), 973–977. DOI: https://doi.org/10.1209/0295-5075/4/9/004 {SEEN}."),
    "hendrycks": ("Hendrycks", "Hendrycks, D.; Mazeika, M.; Dietterich, T.", "2019",
                  "Deep anomaly detection with outlier exposure. In: ",
                  "7th International Conference on Learning Representations (ICLR 2019)",
                  f". Prieiga internete: https://arxiv.org/abs/1812.04606 {SEEN}."),
    "hochreiter": ("Hochreiter", "Hochreiter, S.; Schmidhuber, J.", "1997", "Long short-term memory. ",
                   "Neural Computation", f" 9 (8), 1735–1780. DOI: https://doi.org/10.1162/neco.1997.9.8.1735 {SEEN}."),
    "kim": ("Kim", "Kim, S.; Choi, K.; Choi, H.-S.; Lee, B.; Yoon, S.", "2022",
            "Towards a rigorous evaluation of time-series anomaly detection. In: ",
            "Proceedings of the AAAI Conference on Artificial Intelligence",
            f" 36 (7), 7194–7201. AAAI Press. DOI: https://doi.org/10.1609/aaai.v36i7.20680 {SEEN}."),
    "kingma": ("Kingma", "Kingma, D. P.; Ba, J.", "2015", "Adam: a method for stochastic optimization. In: ",
               "3rd International Conference on Learning Representations (ICLR 2015)",
               f". Prieiga internete: https://arxiv.org/abs/1412.6980 {SEEN}."),
    "cutpaste": ("Li C", "Li, C.-L.; Sohn, K.; Yoon, J.; Pfister, T.", "2021",
                 "CutPaste: self-supervised learning for anomaly detection and localization. In: ",
                 "2021 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)",
                 f", 9659–9669. IEEE. DOI: https://doi.org/10.1109/CVPR46437.2021.00954 {SEEN}."),
    "liz": ("Li Z", "Li, Z.; Zhao, Y.; Hu, X.; Botta, N.; Ionescu, C.; Chen, G. H.", "2023",
            "ECOD: unsupervised outlier detection using empirical cumulative distribution functions. ",
            "IEEE Transactions on Knowledge and Data Engineering",
            f" 35 (12), 12181–12193. DOI: https://doi.org/10.1109/TKDE.2022.3159580 {SEEN}."),
    "liu": ("Liu", "Liu, F. T.; Ting, K. M.; Zhou, Z.-H.", "2008", "Isolation forest. In: ",
            "2008 Eighth IEEE International Conference on Data Mining",
            f", 413–422. IEEE. DOI: https://doi.org/10.1109/ICDM.2008.17 {SEEN}."),
    "lukic": ("Lukic", "Lukic, M.; Savic, M.", "2021",
              "Deep learning anomaly detection for cellular IoT with applications in smart logistics: duomenų rinkinys, "
              "versija 1.0. ", "Zenodo", f". DOI: https://doi.org/10.5281/zenodo.4686782 {SEEN}."),
    "malhotra": ("Malhotra", "Malhotra, P.; Ramakrishnan, A.; Anand, G.; Vig, L.; Agarwal, P.; Shroff, G.", "2016",
                 "LSTM-based encoder-decoder for multi-sensor anomaly detection. In: ",
                 "ICML 2016 Anomaly Detection Workshop",
                 f". Prieiga internete: https://arxiv.org/abs/1607.00148 {SEEN}."),
    "pang": ("Pang", "Pang, G.; Shen, C.; Cao, L.; van den Hengel, A.", "2021", "Deep learning for anomaly detection: a review. ",
             "ACM Computing Surveys", f" 54 (2), 1–38. DOI: https://doi.org/10.1145/3439950 {SEEN}."),
    "savic": ("Savic", "Savic, M.; Lukic, M.; Danilovic, D.; Bodroski, Z.; Bajovic, D.; Mezei, I.; Vukobratovic, D.; "
              "Skrbic, S.; Jakovetic, D.", "2021",
              "Deep learning anomaly detection for cellular IoT with applications in smart logistics. ", "IEEE Access",
              f" 9, 59406–59419. DOI: https://doi.org/10.1109/ACCESS.2021.3072916 {SEEN}."),
    "scholkopf": ("Scholkopf", "Schölkopf, B.; Platt, J. C.; Shawe-Taylor, J.; Smola, A. J.; Williamson, R. C.", "2001",
                  "Estimating the support of a high-dimensional distribution. ", "Neural Computation",
                  f" 13 (7), 1443–1471. DOI: https://doi.org/10.1162/089976601750264965 {SEEN}."),
    "vaswani": ("Vaswani", "Vaswani, A.; Shazeer, N.; Parmar, N.; Uszkoreit, J.; Jones, L.; Gomez, A. N.; Kaiser, Ł.; "
                "Polosukhin, I.", "2017", "Attention is all you need. In: ",
                "Advances in Neural Information Processing Systems 30 (NIPS 2017)",
                f". Curran Associates. Prieiga internete: https://arxiv.org/abs/1706.03762 {SEEN}."),
    "vincent": ("Vincent", "Vincent, P.; Larochelle, H.; Bengio, Y.; Manzagol, P.-A.", "2008",
                "Extracting and composing robust features with denoising autoencoders. In: ",
                "Proceedings of the 25th International Conference on Machine Learning (ICML 2008)",
                f", 1096–1103. ACM. DOI: https://doi.org/10.1145/1390156.1390294 {SEEN}."),
    "wang": ("Wang", "Wang, Z.; Oates, T.", "2015", "Imaging time-series to improve classification and imputation. In: ",
             "Proceedings of the Twenty-Fourth International Joint Conference on Artificial Intelligence (IJCAI 2015)",
             f", 3939–3944. IJCAI. Prieiga internete: https://www.ijcai.org/Abstract/15/553 {SEEN}."),
}
ORDER = sorted(REFS, key=lambda k: REFS[k][0])
NUM = {k: i + 1 for i, k in enumerate(ORDER)}

# ---------------------------------------------------------------- tables
T1 = dict(
    caption="Straipsnio įvykių metrika, slenkstis lygus mokymo klaidų q95. Visiškai sujungtas AE turi vieną "
            "paslėptą sluoksnį. Visiškai sujungtam AE su 11 stulpelių ir GRU-AE su L = 10 pateiktas trijų paleidimų "
            "vidurkis, kitose eilutėse vieno paleidimo rezultatas",
    header=["Modelis", "Stulpeliai", "L", "F1", "TP", "FP"],
    widths=[3500, 1200, 900, 1500, 900, 900],
    align="lcrrrr",
    rows=[
        ["Visiškai sujungtas AE", "11", "1", f3(AN.loc["dense-1HL paper11", "f1"]),
         n1(AN.loc["dense-1HL paper11", "tp"]), n1(AN.loc["dense-1HL paper11", "fp"])],
        ["Visiškai sujungtas AE", "6 IMU", "1", f3(AN.loc["dense-1HL imu6", "f1"]),
         n1(AN.loc["dense-1HL imu6", "tp"]), n1(AN.loc["dense-1HL imu6", "fp"])],
    ] + [
        [m, cols, L, f3(AN.loc[k, "f1"]), n1(AN.loc[k, "tp"]), n1(AN.loc[k, "fp"])]
        for m, cols, L, k in [
            ("GRU-AE", "6 IMU", "5", "GRU-AE imu6 L=5"),
            ("GRU-AE", "6 IMU", "10", "GRU-AE imu6 L=10"),
            ("GRU-AE", "6 IMU", "20", "GRU-AE imu6 L=20"),
            ("LSTM-AE", "6 IMU", "10", "LSTM-AE imu6 L=10"),
            ("GRU-AE", "11", "10", "GRU-AE paper11 L=10"),
        ]
    ] + [
        ["Straipsnis [@savic], ADM-EDGE-1", "11", "1", "0,693", "–", "–"],
        ["Straipsnis [@savic], geriausias ADM-FOG", "11 / 13", "17 / 18", "0,821 / 0,836", "–", "–"],
    ],
)

ATT_NAMES = [
    ("Bazinis GRU-AE", "Baseline"),
    ("A: savidėmesys (4 galvos)", "A: self-attention (MHA)"),
    ("B: adityvusis telkimas", "B: additive pooling"),
    ("C: paskutinės būsenos užklausa", "C: last-state query + concat"),
    ("D: dėmesys jutikliams", "D: feature (sensor) attention"),
    ("E: dekoduotojo kryžminis dėmesys", "E: decoder cross-attention"),
    ("F: transformerio koduotojas", "F: transformer encoder"),
]
T2 = dict(
    caption="Dėmesio variantai: L = 10, 6 IMU, slenkstis lygus mokymo klaidų q95, trijų paleidimų vidurkis. "
            "Lango AUROC pateiktas su standartiniu nuokrypiu",
    header=["Variantas", "Parametrai", "Lango AUROC", "AUPRC", "F1"],
    widths=[3900, 1300, 1900, 1000, 900],
    align="lrrrr",
    rows=[[lt, f"{AT.loc[k, 'params']:.0f}", pm(AT.loc[k, "auroc"], AT.loc[k, "auroc_sd"]),
           f3(AT.loc[k, "auprc"]), f3(AT.loc[k, "f1"])] for lt, k in ATT_NAMES],
)

T3_ROWS = [
    ("Bazinis GRU-AE, L = 10", BASE),
    ("+ eilutės su neteisingu GPS", "GRU imu6 | keep no-GPS rows"),
    ("+ langai tik sesijos viduje", SESS),
    ("+ validacijos sesijos", VAL),
    ("+ požymiai |a|, |B|", NORM),
    ("GRU-AE, 6 IMU, L = 9", "GRU imu6 L=9"),
    ("DAE σ = 0,5, L = 9, su |a|, |B|", "DAE σ=0.5 imu6+norm L=9"),
    ("DAE σ = 0,5, L = 9", REC),
    ("Isolation Forest, lango rodikliai", IF_STATS),
]
T3 = dict(
    caption="Duomenų paruošimas, požymiai ir triukšmas: eilučių AUROC tose pačiose 1210 eilučių, trijų paleidimų "
            "vidurkis, AUROC su standartiniu nuokrypiu. Visi modeliai naudoja 6 IMU stulpelius, du iš jų dar |a| ir "
            "|B|. Bazinis modelis naudoja straipsnio duomenų paruošimą. Rekomenduojamas modelis yra DAE σ = 0,5, "
            "L = 9. Slenkstis lygus mokymo (pirmos trys eilutės) arba validacijos klaidų q95",
    header=["Variantas", "AUROC", "A", "B", "AUPRC", "TP / FP", "Aliarmų dalis, %"],
    widths=[3250, 1400, 750, 750, 1000, 1150, 1000],
    align="lrrrrrr",
    rows=[[lt, pm(a(k), IM.loc[k, "auroc_sd"]), f3(a(k, "auroc_A")), f3(a(k, "auroc_B")), f3(a(k, "auprc")),
           tpfp(IM.loc[k]), pct(a(k, "flagged_pct"))] for lt, k in T3_ROWS],
)

T4_ROWS = [
    ("a) neapdorota MSE", "post a) raw error"),
    ("b) paskutinių 3 langų mediana", "post b) median of last 3"),
    ("c) santykis su sesijos lygiu", "post c1) ratio to session's past level"),
    ("d) c be aliarmą sukėlusių langų", "post c2) gated ratio (alarms excluded from the past level)"),
    ("e) a ir d kartu", "post c3) raw AND gated ratio"),
    ("f) b ir d kartu", "post c4) median of last 3 AND gated ratio"),
    ("g) GBM normalios klaidos prognozė", "post d) ML threshold (GBM on past context)"),
    ("3 modelių vidurkis + b", "post ens b) median of last 3"),
    ("3 modelių vidurkis + f", "post ens c4) median of last 3 AND gated ratio"),
    ("EWMA, α = 0,5", "score EWMA of MSE, α=0.5"),
]
T4 = dict(
    caption="Aliarmų taisyklės ir kiti balai rekomenduojamam DAE (σ = 0,5, 6 IMU, L = 9). Slenkstis lygus "
            "validacijos balų q95. Trijų paleidimų vidurkis, išskyrus eilutes su trijų modelių vidurkiu (vienas balas)",
    header=["Taisyklė arba balas", "TP", "FP", "F1", "AUROC"],
    widths=[4700, 900, 900, 1000, 1000],
    align="lrrrr",
    rows=[[lt, n1(IM.loc[k, "tp"]), n1(IM.loc[k, "fp"]), f3(IM.loc[k, "f1"]), f3(a(k))] for lt, k in T4_ROWS],
)


def _t5(lt, clf, variant):
    """Means as printed by unconventional.ipynb (from unrounded scores); sd from the per-seed CSV rows."""
    d = UD[(clf, variant)]
    name = {"base": clf, "combined": f"{clf} | combined"}.get(variant)
    auroc = pm(d["auroc"], UN.loc[name].auroc_sd) if name else f3(d["auroc"])
    return [lt, f3(d["syn"]) if "syn" in d else "–", auroc, f3(d["A"]), f3(d["B"]),
            f"{n1(d['tp'])} / {n1(d['fp'])}"]


T5 = dict(
    caption="Klasifikatoriai, mokyti atskirti sintetines anomalijas: sintetinis AUROC (nauji įvykiai validacijos "
            "sesijose) ir eilučių AUROC su tikromis žymomis. Trijų paleidimų vidurkis ± standartinis nuokrypis, "
            "paskutinėje eilutėje vienas trijų modelių vidurkio balas",
    header=["Klasifikatorius", "Sint. AUROC", "AUROC", "A", "B", "TP / FP"],
    widths=[3500, 1150, 1450, 800, 800, 1300],
    align="lrrrrr",
    rows=[["Bazinis įterpimas", None]]
    + [_t5(lt, k, "base") for lt, k in [
        ("MLP, neapdorotas langas", MLP_RAW), ("MLP, langas kaip vaizdai", MLP_IMG), ("ROCKET + ridge", ROCKET),
        ("Gradientinis stiprinimas", GBM), ("Logistinė regresija", LOGREG)]]
    + [["Pakeitimų derinys", None]]
    + [_t5(lt, k, "combined") for lt, k in [
        ("MLP, neapdorotas langas", MLP_RAW), ("MLP, langas kaip vaizdai", MLP_IMG),
        ("Gradientinis stiprinimas", GBM)]]
    + [_t5("MLP, 3 modelių vidurkis", MLP_RAW, "ensemble")],
)

# ---------------------------------------------------------------- numbers used in the prose
rec, base, val, sess, norm = IM.loc[REC], IM.loc[BASE], IM.loc[VAL], IM.loc[SESS], IM.loc[NORM]
plain9 = IM.loc["GRU imu6 L=9"]
bidae = IM.loc["BiDAE σ=0.5 imu6 L=9"]
bigru = IM.loc["BiGRU imu6 L=9"]
sig = {s: IM.loc[f"DAE σ={s} imu6+norm L=9"] for s in ("0.5", "1.0")}
sig0 = IM.loc["GRU imu6+norm | L=9"]
med = IM.loc["post b) median of last 3"]
ratio, gated = IM.loc["post c1) ratio to session's past level"], IM.loc[
    "post c2) gated ratio (alarms excluded from the past level)"]
ens_b = IM.loc["post ens b) median of last 3"]
ens_c4 = IM.loc["post ens c4) median of last 3 AND gated ratio"]
iforest = IM.loc[IF_STATS]
mlp_base, mlp_comb, mlp_ens = (UD[(MLP_RAW, v)] for v in ("base", "combined", "ensemble"))
mlp_base_sd, mlp_comb_sd = UN.loc[MLP_RAW].auroc_sd, UN.loc[f"{MLP_RAW} | combined"].auroc_sd
mlp_base_seeds = D.pd.read_csv(D.ROOT / "experiments_unconventional.csv").query("name == @MLP_RAW").auroc
best_single = VS.xs(MLP_RAW, level="classifier").drop(["base", "combined"]).auroc.max()
best_any = VS.auroc.max()  # best 3-seed mean of any classifier in any injection variant
win = {L: IM.loc[f"GRU imu6+norm | L={L}"] for L in range(5, 10)}
win[10] = norm
w610 = [win[L].auroc for L in range(6, 11)]
syn_base = [UD[(k, "base")]["syn"] for k in (MLP_RAW, MLP_IMG, ROCKET, GBM, LOGREG)]
real_base = [UD[(k, "base")]["auroc"] for k in (MLP_RAW, MLP_IMG, ROCKET, GBM, LOGREG)]
att_sd_max = AT.auroc_sd.max()
att_mse = D.pd.read_csv(D.ROOT / "experiments_attention_v3.csv").groupby("name").train_loss.mean()
shake_only = VS.loc[("only shake", MLP_RAW), "auroc"]
t3_sd = [IM.loc[k, "auroc_sd"] for _, k in T3_ROWS]


def f4(x: float) -> str:
    return f"{x:.4f}".replace(".", ",")


# ---------------------------------------------------------------- the report
BODY = [
    ("h0", "Įvadas"),
    ("p", "Šiame darbe sprendžiama ECMI 2026 studentų konkurso užduotis: iš prie dėžės pritvirtinto NB-IoT sekiklio "
          "inercinio jutiklio (IMU) duomenų aptikti tyčinį dėžės purtymą ir apvertimą. Duomenys paimti iš darbo, "
          "kuriame tokioms anomalijoms aptikti naudoti autoenkoderiai [@savic], ir yra paskelbti viešai [@lukic]."),
    ("p", "Pagrindinė problema – žymų trūkumas. Mokymo duomenyse žymų nėra, testo duomenyse pažymėtos tik 39 "
          "anomalijos, todėl modelis mokomas tik iš normalaus elgesio. Be to, straipsnio įvykių F1 metrika ilgą "
          "aliarmų seriją laiko vienu klaidingu aliarmu (3.2 poskyris), todėl pagal ją modelius palyginti sunku."),
    ("p", "Darbo tikslas – ištirti neuroninių tinklų metodus tyčiniam dėžės purtymui ir apvertimui aptikti NB-IoT "
          "sekiklio IMU duomenyse ir palyginti juos slenksčiui nejautria metrika. Darbo uždaviniai:"),
    ("list", [
        "Apžvelgti anomalijų aptikimo laiko eilutėse metodus ir jų vertinimo problemas.",
        "Ištirti duomenis ir atkartoti straipsnio [@savic] rezultatus.",
        "Ištirti GRU autoenkoderį ir jo variantus: dėmesio mechanizmus, duomenų paruošimą, požymius ir triukšmą "
        "mokymo metu.",
        "Išbandyti klaidingų aliarmų mažinimo būdus ir klasifikatorius, mokomus atskirti sintetines anomalijas.",
        "Palyginti metodus ta pačia metrika ir suformuluoti išvadas.",
    ]),

    ("h1", "Literatūros apžvalga"),
    ("p", "Anomalija apibrėžiama kaip duomenų dalis, kuri neatitinka numatyto normalaus elgesio [@chandola]. Kai "
          "žymėtų anomalijų nėra, modelis išmoksta normalų elgesį. Nuo jo nutolę stebėjimai laikomi anomalijomis. "
          "Giliojo mokymosi metodai skirstomi į tris grupes: tinklas išskiria požymius klasikiniam detektoriui, "
          "mokosi normalių duomenų reprezentacijos arba tiesiogiai mokosi anomalijos balo [@pang]."),
    ("p", "Autoenkoderis priklauso antrajai grupei. Jis suspaudžia įvestį į mažą latentinį vektorių ir ją atkuria, "
          "o atkūrimo klaida tampa anomalijos balu. Daugiamačiams jutiklių signalams taip naudotas LSTM [@hochreiter] "
          "koduotojas ir dekoduotojas [@malhotra]. GRU blokas yra paprastesnė LSTM alternatyva [@cho]. Triukšmą "
          "šalinantis autoenkoderis (DAE) mokomas atkurti švarią įvestį iš sugadintos [@vincent]. Atkartojamame "
          "straipsnyje visiškai sujungti autoenkoderiai vertino pavienes eilutes (ADM-EDGE) ir *L* eilučių langus "
          "(ADM-FOG), slenkstis buvo didžiausia mokymo klaida. Geriausias ADM-FOG modelis pasiekė F1 0,821 be GPS "
          "koordinačių (*L* = 17) ir 0,836 su jomis (*L* = 18) [@savic]."),
    ("p", "Su dėmesio mechanizmu modelis pats parenka svarbias sekos vietas. Adityvusis dėmesys pasiūlytas koduotojo "
          "ir dekoduotojo modeliams [@bahdanau]. Transformeris remiasi vien savidėmesiu (angl. *self-attention*) "
          "[@vaswani]. Iš klasikinių detektorių Isolation Forest anomaliją atskiria mažesniu atsitiktinių skaidymų "
          "skaičiumi [@liu]. Vienos klasės SVM apgaubia normalių duomenų sritį [@scholkopf], ECOD remiasi "
          "empirinėmis pasiskirstymo funkcijomis [@liz]."),
    ("p", "Detektorių galima mokyti ir su dirbtinėmis anomalijomis. Pagalbinis išskirčių rinkinys mokymo metu (angl. "
          "*outlier exposure*) pagerina giliųjų detektorių darbą [@hendrycks]. CutPaste metode klasifikatorius "
          "mokomas atskirti normalius vaizdus nuo dirbtinai sugadintų [@cutpaste]. Laiko eilutės langą toks "
          "klasifikatorius gali vertinti tiesiogiai, per ROCKET atsitiktinių konvoliucijų požymius [@dempster] arba "
          "paverstą vaizdu: Gramo kampinės sumos lauku (GASF) [@wang] ar rekurencijos diagrama [@eckmann]."),
    ("p", "Vertinant laiko eilučių detektorius dažnai taikomas taškų koregavimas (angl. *point adjustment*): visas "
          "įvykis laikomas aptiktu, jei pataikyta į bet kurį jo tašką. Tada net atsitiktiniai balai gauna aukštą F1 "
          "[@kim]. Straipsnio metrika taip pat skaičiuoja įvykius, ne pavienius langus, todėl šiame darbe "
          "pagrindinė metrika yra slenksčiui nejautrus plotas po ROC kreive (AUROC)."),

    ("h1", "Duomenys"),
    ("p", "Duomenis surinko ir Zenodo saugykloje paskelbė straipsnio autoriai [@lukic; @savic]. NB-IoT įrenginys "
          "buvo pritvirtintas prie dėžės automobilyje, važinėjusiame po Novi Sadą. Maždaug kas 10 s įrašoma eilutė "
          "su GPS duomenimis ir akselerometro bei magnetometro trijų ašių RMS reikšmėmis, apskaičiuotomis iš kas "
          "15 ms imamų matavimų. Duomenys įrašyti 2021 m. sausį ir kovą. Mokymo faile yra 12 678 eilutės be žymų, "
          "testo faile 1571 eilutė ir 39 anomalijų žymos. Straipsnyje minimi 42 įvykiai."),
    ("fig", "fig_anomaly.png", 10.5,
     "Testo duomenų atkarpa (2021-01-21): pagreičio ir magnetinio lauko RMS pagal ašis. Vertikalios linijos žymi "
     "anomalijas"),
    ("p", "Tiriamoji analizė parodė, kad laikas pateiktas trimis formatais, kovo įrašų laikas suapvalintas iki "
          "minutės, mokymo failas nesurūšiuotas pagal laiką. Neteisingus GPS duomenis (nulines koordinates arba "
          "neigiamą aukštį) turi 932 mokymo ir 191 testo eilutė, nors jų IMU reikšmės normalios. Dalis žymų sutampa "
          "su gravitacijos ašies pasikeitimu, t. y. dėžė apverčiama ant kito šono (1 pav.). Pauzė, ilgesnė nei "
          "5 min, arba laiko šuolis atgal pradeda naują sesiją. Taip gaunamos 84 mokymo ir 21 testo sesija. "
          "Modeliai naudoja 6 IMU stulpelius, standartizuotus pagal mokymo duomenis, nes GPS stulpeliai dėžės "
          "judėjimo neaprašo."),

    ("h1", "Metodai"),
    ("h2", "Duomenų paruošimas"),
    ("p", "Modelio įvestis yra *L* iš eilės einančių eilučių langas (*L* × 6 reikšmių). Straipsnio paruošimas "
          "atkartotas pagal autorių kodą: eilutės su neteisingu GPS išmetamos, langas negali apimti daugiau nei "
          "valandos. Patobulintame paruošime šios eilutės paliekamos ir langas turi tilpti vienoje sesijoje. Kas "
          "šešta mokymo sesija (iš viso 14) atidedama validacijai, kuri naudojama ankstyvajam stabdymui ir "
          "slenksčiui."),
    ("h2", "Vertinimas"),
    ("p", "Straipsnio įvykių metrikoje TP yra žymos, kurių ±1 min aplinkoje yra aliarmą sukėlęs langas. FP yra "
          "aliarmą sukėlusių langų serija be žymos, o visa serija skaičiuojama kaip vienas FP. Dėl to su 10 eilučių "
          "langais detektorius, kuris aliarmą skelbia visiems langams, gauna F1 0,947."),
    ("p", "Pagrindinė metrika yra eilučių AUROC. Kiekviena testo eilutė gauna lango, kuris joje baigiasi, balą. "
          "Eilutė teigiama, jei ji yra ±1 min nuo žymos. Visi variantai vertinami tose pačiose 1210 eilučių (38 % "
          "teigiamų), papildomai skaičiuojamas AUPRC. Testo sesijos pakaitomis padalytos į pusę A (647 eilutės) ir "
          "pusę B (563 eilutės). Sprendimai priimami pagal pusę A, pusė B paliekama patikrai. Du sprendimai vis dėlto "
          "priimti matant visą testą: paprastesnis DAE pasirinktas jau žinant pusės B rezultatą (4.3 poskyris), "
          "aliarmų taisyklės d–f sugalvotos pamačius, kad taisyklė c nepasiteisino. Dauguma modelių mokyti su "
          "trimis atsitiktinių skaičių pradinėmis reikšmėmis, pateikiamas vidurkis ir standartinis nuokrypis. "
          "Dėmesio tyrime naudotas lango AUROC (langas teigiamas, jei ±1 min nuo jo yra žyma), kuris su eilučių AUROC "
          "tiesiogiai nelyginamas."),
    ("h2", "GRU autoenkoderis ir jo variantai"),
    ("p", "Koduotojas yra GRU sluoksnis su 16 neuronų. Jo paskutinė būsena tiesiniu sluoksniu suspaudžiama į 8 "
          "reikšmių latentinį vektorių. Dekoduotojas šį vektorių tiesiniu sluoksniu išplečia iki 16 reikšmių, "
          "pakartoja *L* kartų, praleidžia per GRU sluoksnį ir dar vienu tiesiniu sluoksniu atkuria 6 reikšmes "
          f"kiekviename žingsnyje. Iš viso modelis turi {AN.loc['GRU-AE imu6 L=10', 'params']:.0f} parametrus. "
          "Nuostoliai ir anomalijos balas yra lango vidutinė kvadratinė atkūrimo klaida (MSE). Autoenkoderiai "
          "realizuoti PyTorch biblioteka ir mokomi Adam metodu [@kingma] su mokymosi greičiu 0,001. GRU modeliams "
          "paketo dydis 64, epochų iki 60. Straipsnio visiškai sujungtas autoenkoderis mokytas kaip autorių kode: "
          "paketo dydis 16, iki 100 epochų. Mokymas stabdomas po 10 epochų be pagerėjimo. Slenkstis lygus mokymo "
          "arba validacijos klaidų 95 % kvantiliui (q95)."),
    ("p", "Tirti variantai: LSTM blokas [@hochreiter], šeši dėmesio variantai (2 lentelė) su adityviuoju dėmesiu "
          "[@bahdanau] ir transformerio koduotoju [@vaswani], dvikryptis koduotojas, papildomi požymiai ir DAE "
          "[@vincent]. Papildomi požymiai yra pagreičio ir magnetinio lauko moduliai |a| ir |B|, pasisukimo kampas ir "
          "pokyčiai tarp eilučių. Mokant DAE prie įvesties pridedamas Gauso triukšmas su standartiniu nuokrypiu σ, o "
          "atkurti reikia švarų langą."),
    ("h2", "Klaidos pavertimas aliarmu ir kiti balai"),
    ("p", "Išbandytos septynios aliarmo taisyklės (4 lentelė): a) neapdorota MSE, b) paskutinių trijų langų klaidų "
          "mediana, c) klaidos santykis su ankstesnių 30 sesijos langų mediana, d) tas pats santykis, kai aliarmą "
          "sukėlę langai į medianą neįtraukiami, e) a ir d kartu, f) b ir d kartu, g) gradientinio stiprinimo (GBM) kvantilinė "
          "regresija, kuri iš ankstesnio konteksto prognozuoja normalią klaidą. Taip pat imtas trijų modelių su "
          "skirtingomis pradinėmis reikšmėmis balų vidurkis. Visos taisyklės naudoja tik dabartinį ir ankstesnius "
          "sesijos langus. Vietoj MSE bandyti Mahalanobio atstumas, eksponentiškai glodinta MSE (EWMA) ir latentinio "
          "vektoriaus vertinimas Isolation Forest [@liu], vienos klasės SVM [@scholkopf] ir ECOD [@liz] metodais. "
          "Palyginimui be neuroninio tinklo naudotas Isolation Forest su lango statistiniais rodikliais."),
    ("h2", "Mokymas iš sintetinių anomalijų"),
    ("p", "Į normalius mokymo langus įterpiami dirbtiniai įvykiai ir klasifikatorius mokomas juos atskirti. "
          "Atsitiktinėje lango eilutėje *k* įterpiamas apvertimas, purtymas arba abu (atitinkamai 30, 30 ir 40 % "
          "atvejų). Apverčiant nuo eilutės *k* pagreičio ir magnetinio lauko vektoriai pasukami atsitiktine 3D "
          "rotacija 45–180° kampu. Purtant 1–3 eilutėse pridedama 1–5 m/s² vibracija, magnetinio lauko kryptis "
          "svyruoja iki 30°. Parametrai parinkti ne pagal testo žymas. Anomalijos balas yra tikimybė, kad į langą "
          "įterptas įvykis."),
    ("p", "Neuroniniai tinklai yra du scikit-learn daugiasluoksniai perceptronai (MLP) su ankstyvuoju stabdymu. "
          "Pirmasis gauna 54 lango reikšmes (paslėptuose sluoksniuose 64 ir 32 neuronai). Antrasis gauna langą, "
          "paverstą GASF [@wang] ir rekurencijos [@eckmann] vaizdais (128 ir 32 neuronai). Palyginimui naudoti "
          "ROCKET [@dempster], gradientinis stiprinimas ir logistinė regresija su 37 fizikiniais lango požymiais. "
          "Ištirta 10 įterpimo pakeitimų. Iš alternatyvų (įvykio tipas, pasisukimo kampas) pasirinkta geriausia "
          "pagal pusę A, o iš kitų pakeitimų atrinkti tie, kurie pusėje A padidino MLP AUROC daugiau nei 0,02. "
          "Atrinkti pakeitimai sujungti į derinį ir tik tada patikrinti pusėje B."),

    ("h1", "Rezultatai"),
    ("h2", "Straipsnio atkartojimas ir bazinis modelis"),
    ("p", "Visiškai sujungtas autoenkoderis su straipsnio 11 stulpelių (6 IMU, GPS aukštis, greitis, palydovų "
          f"skaičius ir du matavimų skaičiai) gavo F1 {f3(AN.loc['dense-1HL paper11', 'f1'])}, straipsnyje "
          "nurodyta 0,693 (1 lentelė), taigi metrika skaičiuojama taip pat kaip straipsnyje. GRU autoenkoderis su "
          f"6 IMU stulpeliais ir *L* = 10 pasiekė F1 {f3(AN.loc['GRU-AE imu6 L=10', 'f1'])}, panašiai kaip "
          "geriausias straipsnio modelis be GPS koordinačių (0,821). Sąlygos skiriasi: 39 žymos vietoj 42 įvykių, "
          "trijų paleidimų vidurkis vietoj 20 modelių vidurkio. LSTM (vienas paleidimas) gavo tokį pat F1. GRU "
          f"modelio rezultatą tie patys 11 stulpelių pablogino ({f3(AN.loc['GRU-AE paper11 L=10', 'f1'])})."),
    ("table", T1),
    ("p", "Straipsnio tekste slenkstis yra didžiausia mokymo klaida, bet autorių kode q95. Kai slenkstis lygus "
          f"didžiausiai mokymo klaidai, GRU modelio F1 nukrenta iki {f3(D.max_threshold_f1())}. Taikant q95, aliarmą "
          f"sukelia {pct(base.flagged_pct)} % testo langų, o ±1 min nuo žymos yra 47 % langų."),
    ("h2", "Dėmesio variantai"),
    ("table", T2),
    ("p", "Pagal lango AUROC nė vienas dėmesio variantas nuo bazinio modelio nesiskiria daugiau nei sklaida tarp "
          f"paleidimų (2 lentelė). Geriausias D variantas gavo {f3(AT.loc['D: feature (sensor) attention', 'auroc'])}, bazinis "
          f"{f3(AT.loc['Baseline', 'auroc'])}. Variantų standartiniai nuokrypiai siekia iki {f3(att_sd_max)}. "
          "Dekoduotojo kryžminis dėmesys (E) leidžia dekoduotojui naudoti koduotojo būsenas tiesiogiai, be "
          f"latentinio vektoriaus. Jo mokymo MSE yra {f4(att_mse['E: decoder cross-attention'])} (bazinio "
          f"{f4(att_mse['Baseline'])}), todėl tikėtina, kad jis gerai atkuria ir anomalijas. Jo AUPRC yra "
          f"{f3(AT.loc['Baseline', 'auprc'] - AT.loc['E: decoder cross-attention', 'auprc'])} mažesnis, nors AUROC "
          "beveik nepakito."),
    ("h2", "Duomenų paruošimas, požymiai ir triukšmas"),
    ("p", f"Duomenų paruošimo pakeitimai AUROC beveik nekeitė (nuo {f3(base.auroc)} iki {f3(val.auroc)}, "
          "3 lentelė). Validacijos sesijos, pagal kurias nustatomas ankstyvasis stabdymas ir slenkstis, sumažino "
          "aliarmą sukėlusių langų dalį nuo "
          f"{pct(sess.flagged_pct)} % iki {pct(val.flagged_pct)} %, FP nuo {n1(sess.fp)} iki {n1(val.fp)}. "
          f"Papildomi požymiai nepadėjo. Su |a| ir |B| AUROC pusėje A pakilo nuo {f3(val.auroc_A)} iki "
          f"{f3(norm.auroc_A)}, bet pusėje B nukrito nuo {f3(val.auroc_B)} iki {f3(norm.auroc_B)}. Modelio su |a| ir "
          f"|B| AUROC buvo {f3(min(w610))}–{f3(max(w610))}, kai *L* = 6–10, ir tik {f3(win[5].auroc)}, kai *L* = 5. "
          f"Pasirinktas *L* = 9, nors juo pasiekiamos {win[9].coverage:.0f} žymos, o su *L* = 5–6 visos "
          f"{win[6].coverage:.0f}."),
    ("table", T3),
    ("p", "Labiausiai AUROC padidino Gauso triukšmas mokymo metu. Modelio su |a|, |B| ir *L* = 9 AUROC didėjo nuo "
          f"{f3(sig0.auroc)} be triukšmo iki {f3(sig['0.5'].auroc)} su σ = 0,5 ir toliau nebekilo (σ = 1,0: "
          f"{f3(sig['1.0'].auroc)}). Sklaida tarp paleidimų sumažėjo nuo {f3(sig0.auroc_sd)} iki "
          f"{f3(sig['0.5'].auroc_sd)}. Su 6 IMU stulpeliais DAE pasiekė {pm(rec.auroc, rec.auroc_sd)} (pusėje B "
          f"{f3(rec.auroc_B)}), tas pats modelis be triukšmo {f3(plain9.auroc)}. Dvikryptis koduotojas nepadėjo: "
          f"dvikryptis DAE gavo {pm(bidae.auroc, bidae.auroc_sd)}, be triukšmo dvikryptis modelis "
          f"{f3(bigru.auroc)}, vienkryptis {f3(plain9.auroc)}. Pagal pusę A būtų rinktas DAE su |a| ir |B|, tačiau skirtumas "
          "mažesnis už sklaidą, todėl rekomenduojamas paprastesnis 6 stulpelių modelis. Isolation Forest su lango "
          f"statistiniais rodikliais ({f3(iforest.auroc)}) beveik prilygsta baziniam GRU autoenkoderiui "
          f"({f3(base.auroc)})."),
    ("h2", "Klaidingų aliarmų mažinimas"),
    ("p", f"Trijų langų mediana (b) sumažina FP nuo {n1(rec.fp)} iki {n1(med.fp)} neprarandant žymų, trijų modelių "
          f"vidurkis su mediana iki {n1(ens_b.fp)} (4 lentelė). Trijų modelių vidurkis su taisykle f palieka "
          f"{n1(ens_c4.fp)} FP, bet aptinka tik {n1(ens_c4.tp)} žymas. Kadangi mediana glodina balą, AUROC krenta nuo "
          f"{f3(rec.auroc)} iki {f3(med.auroc)}. Santykis su sesijos lygiu (c) ir GBM prognozė (g) nepadėjo. Teste "
          "anomalijos eina serijomis tose pačiose sesijose, todėl ankstesnis sesijos lygis jau apima ankstesnę "
          "anomaliją ir paslepia kitą. Kai aliarmą sukėlę langai į sesijos lygį neįtraukiami (d), F1 pakyla nuo "
          f"{f3(ratio.f1)} iki {f3(gated.f1)}. Mahalanobio atstumo "
          f"({f3(a('score Mahalanobis, per row (6), averaged over window'))}) ir EWMA "
          f"({f3(a('score EWMA of MSE, α=0.5'))}) AUROC šiek tiek mažesnis nei MSE. Latentinio vektoriaus "
          f"detektoriai netinka: Isolation Forest {f3(a('score latent → Isolation Forest'))}, vienos klasės SVM "
          f"{f3(a('score latent → One-Class SVM'))}, ECOD {f3(a('score latent → ECOD'))}."),
    ("table", T4),
    ("p", f"Iš likusių {n1(ens_b.fp)} klaidingų aliarmų tik vienas turi žymą ±3 min aplinkoje. Penki yra testo "
          "sesijoje 11 (2021-03-20, 18:12–18:32), trys sesijoje 12 (2021-03-21, 10:57–11:09). Šiose sesijose žymų "
          "nėra, bet |a| siekia 11,6 ir 11,0 m/s², o klaida viršija slenkstį 49 ir 22 eilutėse, kaip ir sesijose su "
          "žymomis. Ar tai nepažymėti įvykiai, iš duomenų nustatyti negalima. Atskira problema – trys žymos "
          "pirmosiose 6–8 sesijos eilutėse: 9 eilučių langas jų nepasiekia. Papildomas *L* = 6 modelis sesijų "
          "pradžioms nepadėjo, nes normalių validacijos sesijų pradžiose slenkstį viršija apie ketvirtadalis "
          "eilučių."),
    ("h2", "Sintetinės anomalijos"),
    ("table", T5),
    ("p", "Klasifikatoriai sintetinius įvykius naujose validacijos sesijose atpažįsta beveik be klaidų (AUROC "
          f"{f3(min(syn_base))}–{f3(max(syn_base))}), bet su tikromis žymomis gauna tik "
          f"{f3(min(real_base))}–{f3(max(real_base))} (5 lentelė). Tikrose žymose vyrauja pasisukimai: ties 34 iš "
          "36 pasiekiamų žymų dėžė bent viename lange ±1 min aplink žymą pasisuka daugiau nei 20°. Vien purtymo "
          f"įterpimas MLP AUROC nuleido iki {f3(shake_only)}. Pagal pusę A atrinkti penki įterpimo pakeitimai."),
    ("p", "Derinys daugiausia sumažino jautrumą pradinei reikšmei: MLP AUROC sklaida tarp paleidimų sumažėjo nuo "
          f"{f3(mlp_base_sd)} iki {f3(mlp_comb_sd)}. Vidurkis pakilo nuo {f3(mlp_base['auroc'])} iki "
          f"{f3(mlp_comb['auroc'])}, bet tai lėmė vienas nepavykęs bazinis paleidimas ({f3(min(mlp_base_seeds))}). "
          f"Kiti du baziniai paleidimai gavo {' ir '.join(f3(x) for x in sorted(mlp_base_seeds, reverse=True)[:2])}, "
          f"o pavieniai pakeitimai pasiekė iki {f3(best_single)}. Trijų MLP vidurkis pasiekė "
          f"{f3(mlp_ens['auroc'])} (pusėje B {f3(mlp_ens['B'])})."),
    ("p", f"Šis būdas atsilieka nuo DAE ({f3(rec.auroc)}) ir Isolation Forest ({f3(iforest.auroc)}), žr. 2 pav. "
          "Dalis jo klaidingų aliarmų gali būti tikri apvertimai. Iš klaidingai aliarmą sukėlusių langų 58 % yra "
          "tokie, kuriuose dėžė pasisuka daugiau nei 20°. Tarp visų testo langų, esančių toliau nei 1 min nuo žymos, "
          "tokių tik 14 %."),
    ("fig", "fig_auroc.png", 15.0,
     "Pagrindinių metodų eilučių AUROC tose pačiose 1210 testo eilučių. Taškas yra trijų paleidimų vidurkis, "
     "juosta rodo standartinį nuokrypį; taškai be juostos yra trijų modelių vidurkio balas"),

    ("h0", "Išvados"),
    ("list", [
        "Vertinimo kodas atkartoja straipsnio metriką: visiškai sujungtas autoenkoderis gauna F1 "
        f"{f3(AN.loc['dense-1HL paper11', 'f1'])} (straipsnyje 0,693), GRU autoenkoderis su 10 eilučių langu "
        f"{f3(AN.loc['GRU-AE imu6 L=10', 'f1'])} (geriausias straipsnio modelis be GPS koordinačių 0,821).",
        "Straipsnio įvykių F1 modeliams palyginti netinka: su 10 eilučių langais detektorius, kuris aliarmą skelbia "
        "visiems langams, gauna 0,947.",
        "Pagal AUROC dėmesio variantai ir dvikryptis koduotojas nuo atitinkamų bazinių modelių skiriasi mažiau nei "
        f"sklaida tarp paleidimų. Daugiau padėjo validacijos sesijos (aliarmą sukėlusių langų nuo {pct(sess.flagged_pct)} "
        f"% iki {pct(val.flagged_pct)} %) ir Gauso triukšmas (AUROC nuo {f3(plain9.auroc)} iki {f3(rec.auroc)}, "
        f"bazinio modelio {f3(base.auroc)}).",
        f"Trijų modelių vidurkis su trijų langų mediana sumažina FP nuo {n1(rec.fp)} iki {n1(ens_b.fp)}, aptiktų "
        f"žymų lieka {n1(ens_b.tp)}. Su griežtesne taisykle lieka {n1(ens_c4.fp)} FP, bet aptinkamos "
        f"{n1(ens_c4.tp)} žymos.",
        f"Klasifikatoriai, mokyti iš sintetinių anomalijų, su tikromis žymomis pasiekė AUROC {f3(mlp_ens['auroc'])} "
        f"(trijų MLP vidurkis) ir atsilieka nuo DAE ({f3(rec.auroc)}) bei Isolation Forest ({f3(iforest.auroc)}).",
        f"Iš {n1(ens_b.fp)} likusių klaidingų aliarmų 8 yra dviejose testo sesijose be žymų, kuriose dėžė aiškiai "
        f"judėjo. Standartinis nuokrypis tarp paleidimų 3 lentelėje yra {f3(min(t3_sd))}–{f3(max(t3_sd))}, todėl "
        "maždaug 0,01 skirtumai yra ties patikimumo riba.",
    ]),
    ("h0", "Literatūra"),
    ("refs",),
]

# summary figure: (label, family, mean, sd or None)
FIG2 = [
    ("DAE σ = 0,5, 6 IMU, L = 9", "ae", rec.auroc, rec.auroc_sd),
    ("DAE + 3 modelių vidurkis + mediana", "ae", ens_b.auroc, None),
    ("GRU-AE + validacijos sesijos, L = 10", "ae", val.auroc, val.auroc_sd),
    ("Bazinis GRU-AE (straipsnio paruošimas)", "ae", base.auroc, base.auroc_sd),
    ("Isolation Forest, lango rodikliai", "classic", iforest.auroc, iforest.auroc_sd),
    ("MLP, sint. derinys, 3 modelių vidurkis", "syn", mlp_ens["auroc"], None),
    ("MLP, sint. derinys", "syn", mlp_comb["auroc"], mlp_comb_sd),
    ("Latentinis vektorius + Isolation Forest", "ae", a("score latent → Isolation Forest"),
     IM.loc["score latent → Isolation Forest", "auroc_sd"]),
    ("Gradientinis stiprinimas, sint. derinys", "syn", UD[(GBM, "combined")]["auroc"],
     UN.loc[f"{GBM} | combined"].auroc_sd),
    ("MLP, sint. bazinis įterpimas", "syn", mlp_base["auroc"], mlp_base_sd),
    ("ROCKET, sint. bazinis įterpimas", "syn", UD[(ROCKET, "base")]["auroc"], UN.loc[ROCKET].auroc_sd),
    ("MLP vaizdai, sint. derinys", "syn", UD[(MLP_IMG, "combined")]["auroc"],
     UN.loc[f"{MLP_IMG} | combined"].auroc_sd),
]
