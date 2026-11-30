// Progress deck (Lithuanian): what we tried AFTER the attention experiments (EXPERIMENTS.md entries 5-9).
// Build from slides/: NODE_PATH=<dir with pptxgenjs> PPTX_SKILL_DIR=<pptx skill dir> node build_progress_deck.js
// Numbers come from ../experiments_improved.csv and the outputs of ../improved_gru.ipynb (mean of 3 seeds);
// fig_tp_fp.png and fig_sessions_11_12.png are saved by that notebook (sections 7 and 8c).
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL_DIR + "/scripts/apply_theme.js");

const THEME = {
  name: "Anomalijos",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2933", lt1: "FFFFFF", dk2: "374151", lt2: "F3F4F6",
    accent1: "1B998B",   // teal: our results / what worked
    accent2: "E4572E",   // orange: anomalies / what failed
    accent3: "9CA3AF", accent4: "6B7280", accent5: "F2B134", accent6: "2A6F97",
    hlink: "1B998B", folHlink: "6B7280",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "ECMI 2026: GRU autoenkoderio tobulinimas";
pres.author = "[Komandos pavadinimas]";
const C = pres.SchemeColor;
const LEFT = 0.6, WIDTH = 12.13;

pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: LEFT, y: 1.15, w: WIDTH, h: 1.6, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: LEFT, y: 0.35, w: WIDTH, h: 0.85, fontSize: 30, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 12, color: C.accent4, align: "right" },
});

const txt = (slide, text, o) => slide.addText(text, { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 16, ...o });
const card = (slide, x, y, w, h, fill, name) =>
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name });
const bullets = (items, o = {}) => items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...o } }));
const stat = (s, x, y, w, big, small, col, name) => {
  card(s, x, y, w, 1.45, C.background2, `${name} kortelė`);
  txt(s, big, { x: x + 0.25, y: y + 0.12, w: w - 0.5, h: 0.6, fontFace: "Cambria", fontSize: 28, bold: true, color: col, objectName: `${name} skaičius` });
  txt(s, small, { x: x + 0.25, y: y + 0.75, w: w - 0.5, h: 0.6, fontSize: 14, objectName: `${name} tekstas` });
};
const chartStyle = (extra) => ({
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.accent4, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
  dataLabelFontSize: 11, dataLabelColor: HEX.dk1, titleFontSize: 14, titleColor: HEX.dk1,
  valGridLine: { color: "E5E7EB", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false, ...extra,
});
const table = (s, rows, o) => {
  const head = rows[0].map((h) => ({ text: h, options: { bold: true, color: C.background1, fill: { color: C.text2 } } }));
  const body = rows.slice(1).map((r, i) => r.map((c) => (typeof c === "object" ? c : { text: String(c), options: { fill: { color: i % 2 ? C.background1 : C.background2 } } })));
  s.addTable([head, ...body], { fontFace: "Calibri", fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: "D1D5DB" }, valign: "middle", margin: 0.06, ...o });
};
const hl = (t, col = C.accent1) => ({ text: t, options: { bold: true, color: col, fill: { color: C.background2 } } });

// ---------------------------------------------------------------- 1. title
{
  const s = pres.addSlide({ masterName: "TITLE_DARK" });
  txt(s, "ECMI 2026 · anomalijų aptikimas · tęsinys po dėmesio (attention) eksperimentų", { x: LEFT, y: 0.55, w: WIDTH, h: 0.4, fontSize: 16, color: C.accent3, objectName: "Kicker" });
  s.addText("Ką bandėme po kolegos darbo ir kas iš tikrųjų padėjo", { placeholder: "title" });
  const cards = [
    ["0,817 → 0,843", "eilučių AUROC: tas pats GRU-AE, mokytas su Gauso triukšmu"],
    ["FP 13 → 10", "klaidingi aliarmai, kai rastos tos pačios 36 iš 39 anomalijų"],
    ["30+", "išbandytų variantų; dauguma nepadėjo, ir tai irgi rezultatas"],
  ];
  const cw = 3.91, gap = 0.2;
  cards.forEach(([big, small], i) => {
    const x = LEFT + i * (cw + gap);
    card(s, x, 3.6, cw, 1.9, C.text2, `Titulinė kortelė ${i + 1}`);
    txt(s, big, { x: x + 0.3, y: 3.8, w: cw - 0.6, h: 0.7, fontFace: "Cambria", fontSize: 30, bold: true, color: i === 2 ? C.accent5 : C.accent1, objectName: `Titulinė kortelė ${i + 1} skaičius` });
    txt(s, small, { x: x + 0.3, y: 4.55, w: cw - 0.6, h: 0.85, fontSize: 16, color: C.background1, objectName: `Titulinė kortelė ${i + 1} tekstas` });
  });
  txt(s, "[Komandos pavadinimas] · [Vardai ir pavardės] · 2026-11-30", { x: LEFT, y: 6.75, w: WIDTH, h: 0.35, fontSize: 14, color: C.accent3, objectName: "Komanda" });
  s.addNotes("Šioje dalyje rodome tik tai, ką padarėme po kolegos dėmesio mechanizmų eksperimentų. Trumpai: duomenų paruošimas ir slenkstis tapo sąžiningesni, didžiausią pagerėjimą davė triukšmas mokymo metu, o klaidingų aliarmų pavyko šiek tiek sumažinti paprastu glodinimu. Daug idėjų nepadėjo, ir mes jas visas rodome.");
}

// ---------------------------------------------------------------- 2. starting point + how we measure
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Pradinis taškas: architektūra nėra kliūtis", { placeholder: "title" });
  stat(s, LEFT, 1.45, 3.9, "TP 36 · FP 13", "GRU-AE (langas 10, 6 IMU stulpeliai): straipsnio rezultatas atkartotas", C.accent1, "Bazinis");
  stat(s, LEFT, 3.1, 3.9, "±0,003", "6 dėmesio variantų pokytis lango AUROC (sklaida tarp seed iki 0,010)", C.accent2, "Dėmesys");
  stat(s, LEFT, 4.75, 3.9, "F1 0,947", "gautų detektorius, kuris aliarmą kelia visada: F1 beveik nejautrus", C.accent2, "Metrika");
  txt(s, "Kaip lyginame nuo šiol", { x: 5.0, y: 1.45, w: 7.7, h: 0.45, fontSize: 20, bold: true, objectName: "Metodo antraštė" });
  txt(s, bullets([
    "Pagrindinis rodiklis: eilučių AUROC. Kiekviena testo eilutė gauna lango, kuris joje baigiasi, klaidą; teigiama, jei per ±1 min. yra žyma.",
    "Visi variantai lyginami ant tų pačių 1210 testo eilučių, todėl skirtingi langai ir paruošimai palyginami.",
    "Testo sesijos padalintos pusiau: renkamės pagal pusę A, tikriname pusėje B.",
    "3 seed kiekvienai konfigūracijai: skirtumai, mažesni nei ~0,01, nieko nereiškia.",
    "Straipsnio įvykių metrika (TP / FP) lieka aliarmų skaičiui, bet ne modelių rangavimui.",
  ]), { x: 5.0, y: 2.0, w: 7.7, h: 4.3, fontSize: 16, objectName: "Metodo punktai" });
  s.addNotes("Kolega parodė, kad šeši dėmesio variantai rezultato nepakeičia: skirtumai mažesni už sklaidą tarp atsitiktinių pradžių. Todėl ieškojome kitur: duomenyse, mokymo tiksle ir tame, kaip klaida paverčiama aliarmu. Kadangi straipsnio F1 metrika beveik nejautri, modelius lyginome pagal eilučių AUROC ant tų pačių eilučių, o pasirinkimą darėme vienoje testo pusėje ir tikrinome kitoje.");
}

// ---------------------------------------------------------------- 3. data preparation
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Duomenų paruošimas: slenkstis iš atidėtų sesijų", { placeholder: "title" });
  table(s, [
    ["Žingsnis", "Eilučių AUROC", "Pažymėta langų", "TP / FP", "Pasiekiamos žymos"],
    ["Straipsnio paruošimas (bazinis)", "0,817", "48 %", "36 / 13", "36 / 39"],
    ["+ paliekamos eilutės be GPS (IMU normalus)", "0,818", "41 %", "38 / 17", "38 / 39"],
    ["+ langai tik sesijos viduje (pauzė > 5 min.)", "0,817", "42 %", "37 / 17", "36 / 39"],
    [hl("+ 14 mokymo sesijų validacijai: ankstyvas stabdymas ir q95 slenkstis"), hl("0,823"), hl("32 %"), hl("36 / 11"), hl("36 / 39")],
  ], { x: LEFT, y: 1.45, w: WIDTH, colW: [5.33, 1.7, 1.75, 1.55, 1.8], rowH: 0.5 });
  card(s, LEFT, 4.55, 5.9, 1.95, C.background2, "Radinys kortelė");
  txt(s, "Ką radome", { x: LEFT + 0.3, y: 4.7, w: 5.3, h: 0.4, fontSize: 18, bold: true, color: C.accent1, objectName: "Radinys antraštė" });
  txt(s, "Mokymo failas 5 kartus grįžta laike (84 sesijos); 138 senieji langai jungė dvi skirtingas keliones per > 5 min. pauzę.", { x: LEFT + 0.3, y: 5.15, w: 5.3, h: 1.2, fontSize: 15, objectName: "Radinys tekstas" });
  card(s, 6.83, 4.55, 5.9, 1.95, C.background2, "Išvada kortelė");
  txt(s, "Kodėl tai svarbu", { x: 7.13, y: 4.7, w: 5.3, h: 0.4, fontSize: 18, bold: true, color: C.accent1, objectName: "Išvada antraštė" });
  txt(s, "Rangavimas beveik nepasikeitė, bet slenkstis iš duomenų, kurių modelis nematė, yra sąžiningas: pažymima 32 %, o ne 48 % langų.", { x: 7.13, y: 5.15, w: 5.3, h: 1.2, fontSize: 15, objectName: "Išvada tekstas" });
  s.addNotes("Pirmiausia sutvarkėme duomenis. Eilutės be GPS fiksacijos turi normalius IMU rodmenis, todėl jų nebemetame. Langai nebejungia dviejų kelionių. Svarbiausia: 14 mokymo sesijų atidėjome validacijai. Iš jų imame ankstyvą stabdymą ir slenkstį. Anksčiau slenkstis buvo iš mokymo klaidų, kurias modelis jau buvo matęs, todėl pažymėdavo beveik pusę testo. Dabar trečdalį, o klaidingų aliarmų 11 vietoj 13.");
}

// ---------------------------------------------------------------- 4. features + window length
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Nauji požymiai ir lango ilgis nepadėjo", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Eilučių AUROC", labels: ["6 IMU (bazė)", "+ |a|, |B|", "+ pasisukimo kampas", "+ pokyčiai", "+ kampas ir pokyčiai", "+ MAG be lango vidurkio", "taisyklė be tinklo"], values: [0.823, 0.813, 0.802, 0.784, 0.784, 0.802, 0.749] }],
    chartStyle({ x: LEFT, y: 1.4, w: 6.3, h: 4.3, barDir: "bar", catAxisOrientation: "maxMin", valAxisMinVal: 0.7, valAxisMaxVal: 0.85, valAxisMajorUnit: 0.05,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", chartColors: [HEX.accent4], showTitle: true, title: "Požymiai (GRU-AE, L = 10)", objectName: "Požymių grafikas" }));
  s.addChart(pres.charts.BAR, [{ name: "Eilučių AUROC", labels: ["5", "6", "7", "8", "9", "10"], values: [0.805, 0.818, 0.817, 0.819, 0.819, 0.813] }],
    chartStyle({ x: 7.2, y: 1.4, w: 5.5, h: 4.3, barDir: "col", valAxisMinVal: 0.78, valAxisMaxVal: 0.83, valAxisMajorUnit: 0.01, catAxisTitle: "lango ilgis L (eilutės)", showCatAxisTitle: true,
      catAxisTitleFontSize: 12, catAxisTitleColor: HEX.accent4, showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", chartColors: [HEX.accent6], showTitle: true, title: "Lango ilgis (6 IMU + |a|, |B|)", objectName: "Lango grafikas" }));
  txt(s, "Joks požymis nepagerino. |a|, |B| laimėjo pusėje A, bet pralaimėjo pusėje B, taigi tai buvo atsitiktinumas. L = 6–10 skiriasi mažiau nei sklaida; L = 5 blogesnis. Pasirinkome L = 9.", { x: LEFT, y: 5.95, w: WIDTH, h: 0.8, fontSize: 16, objectName: "Požymių išvada" });
  s.addNotes("Bandėme orientacijos nepriklausomus ilgius, pasisukimo kampą tarp eilučių, pokyčius tarp eilučių ir magnetinį lauką be lango vidurkio. Visi blogino arba buvo atsitiktiniai. Pavyzdys, kodėl reikia antros testo pusės: |a| ir |B| pusėje A atrodė geriau, o pusėje B buvo aiškiai blogiau. Taisyklė be tinklo, didžiausias pasisukimas lange, gauna tik 0,75, taigi tinklas mato daugiau nei vien pasisukimą. Lango ilgis nuo 6 iki 10 nesvarbus; trumpesni langai pasiekia daugiau žymų, bet jas blogiau atskiria.");
}

// ---------------------------------------------------------------- 5. denoising AE
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Gauso triukšmas mokymo metu: vienintelis aiškus laimėjimas", { placeholder: "title" });
  const sig = ["0", "0,05", "0,1", "0,2", "0,3", "0,5", "0,7", "1,0"];
  s.addChart(pres.charts.LINE, [
    { name: "visos 1210 eilučių", labels: sig, values: [0.819, 0.821, 0.821, 0.824, 0.826, 0.831, 0.829, 0.830] },
    { name: "pusė B (tikrinimas)", labels: sig, values: [0.832, 0.832, 0.834, 0.837, 0.840, 0.849, 0.847, 0.848] },
  ], chartStyle({ x: LEFT, y: 1.4, w: 7.4, h: 4.6, chartColors: [HEX.accent1, HEX.accent6], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 8,
    valAxisMinVal: 0.81, valAxisMaxVal: 0.855, valAxisMajorUnit: 0.01, valAxisLabelFormatCode: "0.00", showLegend: true, legendPos: "b", legendFontSize: 12,
    catAxisTitle: "triukšmo σ (z įverčio vienetais), 0 = paprastas AE", showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisTitleColor: HEX.accent4,
    showTitle: true, title: "Eilučių AUROC (6 IMU + |a|, |B|, L = 9)", objectName: "Sigma grafikas" }));
  stat(s, 8.4, 1.4, 4.33, "0,817 → 0,843", "rekomenduojamas modelis: DAE σ = 0,5, 6 IMU, L = 9 (pusė B 0,868)", C.accent1, "DAE");
  stat(s, 8.4, 3.0, 4.33, "AUPRC 0,775", "bazinio 0,734; TP 36, FP 12, pažymėta 36 % langų", C.accent1, "AUPRC");
  txt(s, bullets([
    "Į įėjimą pridedamas triukšmas, o atkurti reikia švaraus lango: modelis nebeišmoksta kopijuoti bet ko.",
    "Nauda auga iki σ = 0,5, toliau plokščia; sklaida tarp seed mažėja.",
  ]), { x: 8.4, y: 4.65, w: 4.33, h: 2.0, fontSize: 15, objectName: "DAE punktai" });
  s.addNotes("Triukšmą šalinantis autoenkoderis: mokant prie įėjimo pridedame Gauso triukšmą, o tikslas lieka švarus langas. Vertinant triukšmo nėra. Paprastas autoenkoderis gali išmokti atkurti beveik viską, taip pat ir anomalijas; triukšmas verčia jį išmokti normalaus judėjimo struktūrą. AUROC kyla iki sigma 0,5 ir toliau nebekyla, tai plokščia viršūnė, ne paieškos kraštas. Su originaliais 6 stulpeliais gauname 0,843. Sąžiningai: šį 6 stulpelių variantą pasirinkome jau matę pusę B, nes pusėje A jis buvo lygus su 8 stulpelių variantu.");
}

// ---------------------------------------------------------------- 6. what else we tried on the model / score
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Kiti modeliai ir balai: nė vienas nepranoko", { placeholder: "title" });
  const names = ["DAE σ 0,5 (rekomenduojamas)", "dvikryptis DAE σ 0,5", "EWMA klaidos glodinimas", "Mahalanobis liekanoms", "GRU-AE be triukšmo, L 9", "dvikryptis GRU-AE",
    "bazinis GRU-AE", "Isolation Forest, lango statistikos (be tinklo)", "latentas → Isolation Forest", "latentas → One-Class SVM", "latentas → ECOD"];
  const vals = [0.843, 0.838, 0.837, 0.833, 0.827, 0.826, 0.817, 0.812, 0.747, 0.685, 0.642];
  s.addChart(pres.charts.BAR, [{ name: "Eilučių AUROC", labels: names, values: vals }],
    chartStyle({ x: LEFT, y: 1.35, w: 7.6, h: 5.4, barDir: "bar", catAxisOrientation: "maxMin", valAxisMinVal: 0.6, valAxisMaxVal: 0.87, valAxisMajorUnit: 0.05,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", chartColors: [HEX.accent1], barGapWidthPct: 60, objectName: "Alternatyvų grafikas" }));
  card(s, 8.5, 1.45, 4.23, 2.45, C.background2, "Be tinklo kortelė");
  txt(s, "Ar gilusis mokymas reikalingas?", { x: 8.75, y: 1.6, w: 3.8, h: 0.4, fontSize: 17, bold: true, color: C.accent2, objectName: "Be tinklo antraštė" });
  txt(s, "Isolation Forest su paprastomis lango statistikomis gauna 0,812, beveik kaip paprastas GRU-AE (0,817). Aiškiai geresnis tik triukšmą šalinantis GRU-AE.", { x: 8.75, y: 2.05, w: 3.8, h: 1.8, fontSize: 15, objectName: "Be tinklo tekstas" });
  txt(s, bullets([
    "Dvikryptis koduotojas: skirtumas mažesnis už sklaidą.",
    "Mahalanobis: mūsų anomalijos dideli įvykiai, jie matomi ir paprastoje klaidoje.",
    "Latentas: koduotojas mokytas atkurti, ne atskirti, todėl anomalijos patenka tarp normalių.",
  ]), { x: 8.5, y: 4.15, w: 4.23, h: 2.6, fontSize: 15, objectName: "Alternatyvų punktai" });
  s.addNotes("Toliau bandėme keisti architektūrą ir patį anomalijos balą, nekeisdami apmokyto modelio. Dvikryptis GRU nepadeda, kaip ir kolegos dėmesio variantai. Mahalanobis atstumas liekanoms ir EWMA glodinimas šiek tiek blogesni už paprastą vidutinę kvadratinę klaidą. Latentinio vektoriaus detektoriai silpni. Svarbiausia pristatymui: klasikinis Isolation Forest be jokio neuroninio tinklo beveik prilygsta paprastam GRU autoenkoderiui; tik triukšmą šalinantis variantas jį aiškiai lenkia, maždaug 0,03 AUROC.");
}

// ---------------------------------------------------------------- 7. false alarms: methods
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Klaidingi aliarmai: kaip klaidą paversti aliarmu", { placeholder: "title" });
  table(s, [
    ["Metodas (tas pats modelis, slenkstis q95 iš validacijos)", "TP", "FP", "F1"],
    ["a) žalia klaida", "36", "12", "0,828"],
    [hl("3 seed vidurkis + 3 paskutinių langų mediana"), hl("36"), hl("10"), hl("0,847")],
    ["c1) santykis su sesijos ankstesniu lygiu", { text: "16", options: { color: C.accent2, bold: true } }, "12,7", "0,473"],
    ["c2) tas pats, bet aliarmai neįskaičiuojami į lygį", "32,7", "13,3", "0,769"],
    [hl("c4) mediana IR c2 santykis"), hl("32,7"), hl("6,3"), hl("0,838")],
    ["d) antras ML modelis (GBM) prognozuoja normalią klaidą", { text: "27,3", options: { color: C.accent2, bold: true } }, "14,7", "0,675"],
  ], { x: LEFT, y: 1.45, w: 7.7, colW: [5.3, 0.8, 0.8, 0.8], rowH: 0.52 });
  card(s, 8.6, 1.45, 4.13, 2.5, C.background2, "Kodėl nepavyko kortelė");
  txt(s, "Kodėl adaptyvus slenkstis nepavyko", { x: 8.85, y: 1.6, w: 3.7, h: 0.7, fontSize: 17, bold: true, color: C.accent2, objectName: "Kodėl nepavyko antraštė" });
  txt(s, "Teste anomalijos eina serijomis toje pačioje sesijoje: „neseniai normalus lygis“ jau turi ankstesnę anomaliją ir paslepia kitą.", { x: 8.85, y: 2.3, w: 3.7, h: 1.6, fontSize: 15, objectName: "Kodėl nepavyko tekstas" });
  card(s, 8.6, 4.15, 4.13, 2.5, C.background2, "Du darbo taškai kortelė");
  txt(s, "Du darbo taškai", { x: 8.85, y: 4.3, w: 3.7, h: 0.4, fontSize: 17, bold: true, color: C.accent1, objectName: "Darbo taškai antraštė" });
  txt(s, bullets(["Nieko nepraleisti: mediana + vidurkis, FP 12 → 10.", "Mažiau aliarmų: c4, FP 12 → 6, bet TP 36 → ~33."]), { x: 8.85, y: 4.8, w: 3.7, h: 1.7, fontSize: 15, objectName: "Darbo taškai tekstas" });
  txt(s, "Visi metodai priežastiniai: naudoja tik dabartinį ir ankstesnius tos pačios sesijos langus. c2–c4 sugalvoti pamačius c1 nesėkmę, bet jų parametrai nustatyti iš anksto ir nederinti.", { x: LEFT, y: 5.35, w: 7.7, h: 1.2, fontSize: 14, color: C.accent4, objectName: "Sąžiningumo pastaba" });
  s.addNotes("Modelis tas pats, keičiasi tik tai, kaip jo klaida virsta aliarmu. Paprasčiausia ir veikia: trijų paskutinių langų mediana ir trijų modelių vidurkis. Pavienis šuolis nebesukelia aliarmo, o tikros anomalijos trunka ilgiau. Adaptyvus slenkstis ir antras ML modelis, kuris prognozuoja normalią klaidą pagal kontekstą, sugriovė aptikimą, nes anomalijos testo sesijose eina viena po kitos. Jei į sesijos lygį neįskaičiuojame langų, kurie jau sukėlė aliarmą, dauguma problemos dingsta. Tai sugalvota pamačius nesėkmę, todėl sakome tai atvirai.");
}

// ---------------------------------------------------------------- 8. TP vs FP curve
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Sąžiningas palyginimas: FP esant vienodam TP", { placeholder: "title" });
  s.addImage({ path: "fig_tp_fp.png", x: LEFT, y: 1.35, w: WIDTH, h: 4.04, altText: "Aptiktų anomalijų ir klaidingų aliarmų skaičius, keičiant slenkstį nuo q90 iki q99,5, kiekvienam metodui", objectName: "TP-FP grafikas" });
  txt(s, "Kiekvienas taškas yra kitas slenkstis (q90–q99,5). Metodas geresnis tik tada, kai jo kreivė yra kairiau: mažiau FP tam pačiam TP. Norint rasti visas 36 pasiekiamas anomalijas, reikia mažiausiai 12 FP su žalia klaida ir 10 su mediana bei vidurkiu.", { x: LEFT, y: 5.6, w: WIDTH, h: 1.1, fontSize: 16, objectName: "TP-FP paaiškinimas" });
  s.addNotes("Vien vieno slenksčio palyginimas apgaulingas: metodas, kuris pažymi mažiau, visada turės mažiau klaidingų aliarmų. Todėl kiekvienam metodui keitėme slenkstį ir žiūrėjome, kiek klaidingų aliarmų reikia tam pačiam rastų anomalijų skaičiui. Mediana su vidurkiu yra kairiau visame intervale, o adaptyvus slenkstis ir GBM yra dešiniau arba žemiau.");
}

// ---------------------------------------------------------------- 9. open questions: starts + tolerance
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Du atviri klausimai: abu atsakymai neigiami", { placeholder: "title" });
  const colW = 5.9;
  [[LEFT, "Sesijos pradžia: trumpesnis langas", "Žymos #3, #19, #37 yra pirmose 6–8 sesijos eilutėse: 9 eilučių langas jų nepasiekia. Atsarginis L = 6 DAE tik toms eilutėms:"],
   [6.83, "Ar klaidingi aliarmai yra tas pats įvykis?", "Kiekvieną klaidingą aliarmą (±1 min.) tikrinome dar kartą: ar per ±2, ±3, ±5 min. yra žyma? TP nekinta."]].forEach(([x, h, b], i) => {
    card(s, x, 1.4, colW, 4.85, C.background2, `Klausimas ${i + 1} kortelė`);
    txt(s, h, { x: x + 0.3, y: 1.55, w: colW - 0.6, h: 0.45, fontSize: 19, bold: true, color: C.accent6, objectName: `Klausimas ${i + 1} antraštė` });
    txt(s, b, { x: x + 0.3, y: 2.05, w: colW - 0.6, h: 0.95, fontSize: 15, objectName: `Klausimas ${i + 1} aprašas` });
  });
  table(s, [
    ["Variantas", "Pasiekia", "TP", "FP"],
    ["tik L = 9 (rekomenduojamas)", "36", "36", "12"],
    ["+ L = 6 pradžioje, bendras slenkstis", "39", { text: "34,7", options: { color: C.accent2, bold: true } }, "14,3"],
    ["+ L = 6 pradžioje, atskiras slenkstis", "39", "36", "12,7"],
  ], { x: LEFT + 0.3, y: 3.1, w: colW - 0.6, colW: [3.0, 0.9, 0.7, 0.7], rowH: 0.45, fontSize: 13 });
  txt(s, "Normalių validacijos sesijų pradžios irgi atrodo neįprastai: 25 % jų eilučių viršija q95. Arba daugėja FP, arba nerandame nieko naujo.", { x: LEFT + 0.3, y: 5.15, w: colW - 0.6, h: 1.4, fontSize: 15, color: C.accent2, objectName: "Pradžios išvada" });
  table(s, [
    ["FP be žymos per…", "±1 min.", "±3 min.", "±5 min."],
    ["žalia klaida", "12", "10,7", "9,7"],
    ["mediana + vidurkis", "10", "9", "9"],
    ["atsitiktiniai aliarmai", "191", "168", "155"],
  ], { x: 7.13, y: 3.1, w: colW - 0.6, colW: [2.3, 1.0, 1.0, 1.0], rowH: 0.45, fontSize: 13 });
  txt(s, "Tik 1–2 klaidingi aliarmai yra netoli žymos. 8 iš 10 yra dviejose testo sesijose (11 ir 12), kur žymų nėra.", { x: 7.13, y: 5.15, w: colW - 0.6, h: 1.4, fontSize: 15, color: C.accent2, objectName: "Tolerancijos išvada" });
  s.addNotes("Du klausimai, kuriuos buvome palikę. Pirma, trys žymos yra pačioje sesijos pradžioje, todėl jų nepasiekia joks 9 eilučių langas. Pridėjome 6 eilučių modelį tik toms eilutėms. Visas 39 žymas pasiekti galima, bet ir normalių sesijų pradžia atrodo neįprastai, nes dėžė tik ką paimta. Su bendru slenksčiu pradinės eilutės pakelia slenkstį ir prarandame kitas anomalijas; su atskiru slenksčiu pradžioje nepažymime nieko. Antra, tikėjomės, kad dalis klaidingų aliarmų yra tas pats įvykis, tik kiek toliau nei minutė. Patikrinus, ne: net per penkias minutes nuo žymos yra tik vienas ar du. Dauguma klaidingų aliarmų yra dviejose sesijose be jokių žymų.");
}

// ---------------------------------------------------------------- 10. sessions 11 and 12
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Testo sesijos 11 ir 12: judėjimas be žymų", { placeholder: "title" });
  s.addImage({ path: "fig_sessions_11_12.png", x: LEFT, y: 1.3, w: WIDTH, h: 4.17, altText: "Pagreičio ilgis ir modelio klaida testo sesijose 11, 12 ir 18; raudonos linijos žymi anomalijas", objectName: "Sesijų grafikas" });
  txt(s, "Sesijose 11 (kovo 20 d. 18:12–18:32) ir 12 (kovo 21 d. 10:57–11:09) |a| pakyla iki 11,6 ir 11,0 m/s², o klaida kas kelias minutes viršija slenkstį, kaip sesijoje 18 su 8 žymomis. Iš duomenų negalime pasakyti, ar tai nepažymėtos anomalijos, ar įprastas krovimas: klausimas duomenų autoriams.", { x: LEFT, y: 5.6, w: WIDTH, h: 1.2, fontSize: 15, objectName: "Sesijų paaiškinimas" });
  s.addNotes("Kairėje ir viduryje dvi sesijos be žymų, dešinėje palyginimui sesija su aštuoniomis žymomis. Viršuje pagreičio ilgis, apačioje modelio klaida. Sesijose 11 ir 12 dėžė aiškiai judinama, ir modelis reaguoja taip pat, kaip į pažymėtas anomalijas. Jei tai tikrai nepažymėti purtymai, didžioji dalis mūsų klaidingų aliarmų iš tikrųjų nėra klaidingi. To patikrinti negalime, todėl tai klausimas duomenų autoriams.");
}

// ---------------------------------------------------------------- 11. where we stand
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Kur esame dabar", { placeholder: "title" });
  table(s, [
    ["Žingsnis", "Eilučių AUROC", "TP / FP"],
    ["Straipsnio atkartojimas, GRU-AE", "0,817", "36 / 13"],
    ["+ validacijos sesijos: ankstyvas stabdymas ir slenkstis", "0,823", "36 / 11"],
    [hl("+ Gauso triukšmas σ = 0,5, L = 9"), hl("0,843"), hl("36 / 12")],
    [hl("+ 3 seed vidurkis ir 3 langų mediana"), hl("0,828"), hl("36 / 10")],
    ["arba + mediana IR c2 santykis", "0,817", "~33 / ~6"],
  ], { x: LEFT, y: 1.45, w: 7.3, colW: [4.6, 1.35, 1.35], rowH: 0.52 });
  txt(s, "AUROC su mediana mažesnis, nes glodinimas blogina eilučių rangavimą, bet mažina aliarmų skaičių.", { x: LEFT, y: 4.75, w: 7.3, h: 0.7, fontSize: 14, color: C.accent4, objectName: "Lentelės pastaba" });
  card(s, 8.2, 1.45, 4.53, 3.75, C.background2, "Nepadėjo kortelė");
  txt(s, "Išbandyta ir nepadėjo", { x: 8.45, y: 1.6, w: 4.1, h: 0.4, fontSize: 18, bold: true, color: C.accent2, objectName: "Nepadėjo antraštė" });
  txt(s, bullets(["6 dėmesio variantai (kolega)", "nauji požymiai, MAG be vidurkio", "lango ilgis 5–10, h = 32", "dvikryptis koduotojas", "Mahalanobis, EWMA, latento detektoriai",
    "adaptyvus slenkstis, GBM slenkstis", "trumpesnis langas sesijos pradžioje"], { paraSpaceAfter: 4 }), { x: 8.45, y: 2.1, w: 4.1, h: 3.0, fontSize: 15, objectName: "Nepadėjo sąrašas" });
  s.addNotes("Apibendrinant: sąžiningesnis slenkstis ir triukšmas mokymo metu pagerina rangavimą nuo 0,817 iki 0,843, o glodinimas ir kelių modelių vidurkis sumažina klaidingus aliarmus nuo 13 iki 10, nepraradus nė vienos pasiekiamos anomalijos. Dešinėje viskas, kas nepadėjo; visi rezultatai yra eksperimentų žurnale ir CSV faile.");
}

// ---------------------------------------------------------------- 12. honesty + next
{
  const s = pres.addSlide({ masterName: "TITLE_DARK" });
  s.addText("Ribos ir kas toliau", { placeholder: "title" });
  const cols = [
    ["Sąžiningumo pastabos", C.accent5, ["6 stulpelių DAE pasirinktas jau matant pusę B.", "c2–c4 sugalvoti po c1 nesėkmės (parametrai nederinti).", "±2–5 min. patikra tik diagnostika; rodiklis lieka ±1 min."]],
    ["Didžiausia riba: vertinimas", C.accent2, ["39 žymos ir vienas testo failas: ~0,01 AUROC skirtumai ant sklaidos ribos.", "3 žymos sesijų pradžioje nepasiekiamos be naujų FP.", "Sesijos 11 ir 12: nepažymėti įvykiai?"]],
    ["Toliau", C.accent1, ["Paklausti duomenų autorių apie sesijas 11 ir 12.", "Ataskaitai: rekomenduojamas modelis + mediana ir vidurkis.", "Ataskaita ir kodas: 2027-02-28."]],
  ];
  const cw = 3.91, gap = 0.2;
  cols.forEach(([h, col, items], i) => {
    const x = LEFT + i * (cw + gap);
    card(s, x, 2.6, cw, 4.1, C.text2, `Pabaiga ${i + 1} kortelė`);
    txt(s, h, { x: x + 0.3, y: 2.8, w: cw - 0.6, h: 0.5, fontSize: 19, bold: true, color: col, objectName: `Pabaiga ${i + 1} antraštė` });
    txt(s, bullets(items, { paraSpaceAfter: 8 }), { x: x + 0.3, y: 3.4, w: cw - 0.6, h: 3.2, fontSize: 15, color: C.background1, objectName: `Pabaiga ${i + 1} sąrašas` });
  });
  s.addNotes("Trys sąžiningumo pastabos, kurias norime pasakyti patys. Ir pagrindinė riba: su 39 žymomis ir vienu testo failu maži skirtumai tarp modelių statistiškai nieko nereiškia, todėl daugiau modelių derinimas mažai ką duos. Daugiau duotų atsakymas, kas vyko sesijose 11 ir 12. Ačiū, laukiame klausimų.");
}

(async () => {
  await pres.writeFile({ fileName: "progress.pptx" });
  await applyTheme("progress.pptx", THEME);
  console.log("written progress.pptx");
})();
