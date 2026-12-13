// Final overview deck (Lithuanian): the whole project from EDA to conclusions.
// Build (from anywhere):
//   uv run --no-project --with pandas --with matplotlib python slides/make_final_figs.py
//   NODE_PATH=<dir with pptxgenjs and image-size> PPTX_SKILL_DIR=<pptx skill dir> node slides/build_final_deck.js --pdf
// Theme and layouts follow build_progress_deck.js. Every number on the slides is the one in report/ataskaita.pdf
// (report/data.py and report/content.py); the plots in final_figs/ are drawn from the same CSVs by make_final_figs.py.
// fig_anomaly.png and fig_timeline.png are the earlier Lithuanian figures in slides/, reused as they are.
const path = require("path");
const pptxgen = require("pptxgenjs");
const { imageSize } = require("image-size");
const { applyTheme } = require(process.env.PPTX_SKILL_DIR + "/scripts/apply_theme.js");

const HERE = __dirname;
const FIG = (f) => path.join(HERE, "final_figs", f);
const OLD = (f) => path.join(HERE, f);
const OUT = path.join(HERE, "final.pptx");

const THEME = {
  name: "Anomalijos",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2933", lt1: "FFFFFF", dk2: "374151", lt2: "F3F4F6",
    accent1: "1B998B",   // teal: our final result / what worked
    accent2: "E4572E",   // orange: anomalies / what failed
    accent3: "9CA3AF", accent4: "6B7280", accent5: "F2B134", accent6: "2A6F97",
    hlink: "1B998B", folHlink: "6B7280",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "ECMI 2026: anomalijų aptikimas NB-IoT sekiklio IMU duomenyse";
pres.author = "Rytis Šlefendoras, Klaudija Petrauskaitė, Paulina Sabanskytė";
pres.subject = "P170B132 Neuroninių tinklų metodai, projektas";
const C = pres.SchemeColor;
const LEFT = 0.6, WIDTH = 12.13, RIGHT = LEFT + WIDTH;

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

// ---------------------------------------------------------------- helpers
// a number and its unit (or "L = 9", "FP 10") never split across lines
const nb = (t) => t.replace(/(\d) (%|min|s\b|m\/s²|MLP|modelių|langų|paleidimų|žymos|žymas)/g, "$1\u00a0$2")
  .replace(/(^|[\s(])([Lσ]) = (\d)/g, "$1$2\u00a0=\u00a0$3").replace(/\b(FP|TP|F1) (\d)/g, "$1\u00a0$2");
const fix = (text) => (typeof text === "string" ? nb(text) : text.map((r) => ({ ...r, text: nb(r.text) })));
const txt = (s, text, o) => s.addText(fix(text), { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 16, ...o });
const card = (s, x, y, w, h, fill, name) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name });
const bullets = (items, o = {}) => items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...o } }));
// card with a big number (or a short heading) and a line or two of text
const stat = (s, x, y, w, h, big, small, col, name, o = {}) => {
  card(s, x, y, w, h, o.fill || C.background2, `${name} kortelė`);
  const bigSize = o.bigSize || 26;
  const bigH = bigSize / 72 * 1.25;
  txt(s, big, { x: x + 0.22, y: y + 0.14, w: w - 0.44, h: bigH, fontFace: o.head ? "Calibri" : "Cambria", fontSize: bigSize, bold: true, color: col, valign: "middle", objectName: `${name} skaičius` });
  txt(s, small, { x: x + 0.22, y: y + 0.18 + bigH, w: w - 0.44, h: h - bigH - 0.3, fontSize: o.size || 14, color: o.textColor || C.text1, objectName: `${name} tekstas` });
};
// picture placed by width, height from the file's own aspect ratio
const img = (s, file, x, y, w, alt, name) => {
  const d = imageSize(file);
  const h = (w * d.height) / d.width;
  s.addImage({ path: file, x, y, w, h, altText: alt, objectName: name });
  return y + h;
};
const note = (s, text, y, o = {}) => txt(s, text, { x: LEFT, y, w: WIDTH, h: 0.75, fontSize: 15, color: C.text2, objectName: "Paaiškinimas", ...o });
const content = (section, title) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
};

// ================================================================= 1. title
pres.addSection({ title: "Užduotis ir duomenys" });
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Užduotis ir duomenys" });
  txt(s, "ECMI 2026 studentų konkursas · P170B132 Neuroninių tinklų metodai · projektas", { x: LEFT, y: 0.55, w: WIDTH, h: 0.4, fontSize: 16, color: C.accent3, objectName: "Antraštės eilutė" });
  s.addText("Tyčinio dėžės purtymo ir apvertimo aptikimas NB-IoT sekiklio IMU duomenyse", { placeholder: "title" });
  const cards = [
    ["F1 0,818", "GRU autoenkoderis pasiekia straipsnio lygį (geriausias be GPS koordinačių 0,821)", C.accent1],
    ["AUROC 0,843", "triukšmą šalinantis GRU autoenkoderis; bazinis modelis 0,817", C.accent1],
    ["FP 10, TP 36", "3 modelių vidurkis ir 3 langų mediana; be jų klaidingų aliarmų 12", C.accent5],
  ];
  const cw = 3.91, gap = 0.2;
  cards.forEach(([big, small, col], i) => {
    const x = LEFT + i * (cw + gap);
    card(s, x, 3.35, cw, 1.95, C.text2, `Titulinė kortelė ${i + 1}`);
    txt(s, big, { x: x + 0.3, y: 3.55, w: cw - 0.6, h: 0.65, fontFace: "Cambria", fontSize: 30, bold: true, color: col, objectName: `Titulinė kortelė ${i + 1} skaičius` });
    txt(s, small, { x: x + 0.3, y: 4.3, w: cw - 0.6, h: 0.9, fontSize: 16, color: C.background1, objectName: `Titulinė kortelė ${i + 1} tekstas` });
  });
  txt(s, [
    { text: "Rytis Šlefendoras, Klaudija Petrauskaitė, Paulina Sabanskytė · MGDMI-3 gr.", options: { breakLine: true, color: C.background1 } },
    { text: "Tikrino doc. Paulius Palevičius · Kauno technologijos universitetas, Kaunas 2026", options: { color: C.accent3 } },
  ], { x: LEFT, y: 6.0, w: WIDTH, h: 0.8, fontSize: 16, paraSpaceAfter: 4, objectName: "Autoriai" });
  s.addNotes("Projektas: ECMI 2026 studentų konkurso užduotis. Iš prie dėžės pritvirtinto NB-IoT sekiklio inercinio jutiklio duomenų reikia aptikti tyčinį dėžės purtymą ir apvertimą. Parodysime visą kelią: duomenų tyrimą, straipsnio atkartojimą, kodėl pakeitėme metriką, kas modelį pagerino, kas ne, ir kas liko neaišku.");
}

// ================================================================= 2. task and data
{
  const s = content("Užduotis ir duomenys", "Užduotis: rasti tyčinį dėžės purtymą ir apvertimą");
  const cw = 5.0;
  stat(s, LEFT, 1.45, cw, 1.5, "~10 s", "viena eilutė: 3 ašių pagreičio ir magnetinio lauko RMS (matuojama kas 15 ms) ir GPS", C.accent6, "Eilutė");
  stat(s, LEFT, 3.2, cw, 1.5, "12 678", "mokymo eilučių be žymų: automobilis Novi Sade, 2021 m. sausis ir kovas", C.text2, "Mokymas");
  stat(s, LEFT, 4.95, cw, 1.5, "1571 ir 39", "testo eilutės ir anomalijų žymos (straipsnyje minimi 42 įvykiai)", C.accent2, "Testas");
  const bottom = img(s, OLD("fig_anomaly.png"), 6.0, 1.4, 6.73, "Testo atkarpa 2021-01-21: pagreičio ir magnetinio lauko RMS pagal ašis, vertikalios linijos žymi anomalijas", "Anomalijų pavyzdys");
  txt(s, "Testo atkarpa 2021-01-21. Žymos (oranžinės linijos) sutampa su gravitacijos ašies pasikeitimu: dėžė apverčiama ant kito šono.", { x: 6.0, y: bottom + 0.1, w: 6.73, h: 0.6, fontSize: 14, color: C.accent4, objectName: "Paveikslo paaiškinimas" });
  txt(s, "Duomenys: Savic ir kt. (2021), IEEE Access; Lukic, Savic (2021), Zenodo", { x: LEFT, y: 6.65, w: 7, h: 0.3, fontSize: 12, color: C.accent4, objectName: "Šaltinis" });
  s.addNotes("Kiekviena eilutė yra maždaug 10 sekundžių intervalas: trijų ašių pagreičio ir magnetinio lauko RMS ir GPS. Mokymo faile žymų nėra, todėl modelis mokosi tik normalaus elgesio. Teste 39 žymos, kiekviena yra vienas laiko momentas. Paveiksle matyti, kad žyma dažnai sutampa su momentu, kai gravitacija persikelia į kitą ašį, t. y. dėžė apverčiama.");
}

// ================================================================= 3. EDA
{
  const s = content("Užduotis ir duomenys", "Duomenų tyrimas: teste dėžė dažniau pasukta ant kito šono");
  img(s, FIG("fig_eda.png"), LEFT, 1.3, WIDTH, "Pagreičio modulio histograma, magnetinio lauko modulis pagal sesiją ir gravitacijos ašies dalis mokymo ir testo duomenyse", "EDA grafikai");
  const items = [
    ["3 formatai", "laiko; kovo įrašų laikas suapvalintas iki minutės, mokymo failas nesurūšiuotas"],
    ["932 ir 191", "mokymo ir testo eilutės su neteisingu GPS, nors jų IMU reikšmės normalios"],
    ["84 ir 21", "mokymo ir testo sesijos: pauzė ilgesnė nei 5 min arba laikas atgal"],
    ["6 IMU", "stulpeliai modeliui, standartizuoti pagal mokymą; GPS judėjimo neaprašo"],
  ];
  const cw = (WIDTH - 3 * 0.3) / 4;
  items.forEach(([big, small], i) => stat(s, LEFT + i * (cw + 0.3), 5.05, cw, 1.75, big, small, i === 3 ? C.accent1 : C.text2, `EDA ${i + 1}`, { bigSize: 24 }));
  s.addNotes("Testo duomenyse gravitacija dažniau krenta ne į z ašį, t. y. dėžė dažniau pasukta, o magnetinio lauko lygis priklauso nuo sesijos, ne nuo įvykių. Tyrimo metu radome tris laiko žymų formatus ir eilutes su neteisingu GPS, kurių IMU dalis normali. Sesijas skiriame pagal pauzes. Modeliai naudoja tik 6 IMU stulpelius.");
}

// ================================================================= 4. method
pres.addSection({ title: "Atkartojimas ir vertinimas" });
{
  const s = content("Atkartojimas ir vertinimas", "Metodas: GRU autoenkoderis mokosi tik normalaus judėjimo");
  const boxes = [
    ["Įvesties langas", "L × 6 reikšmių", C.background2, C.text1],
    ["Koduotojas", "GRU, 16 neuronų", C.text2, C.background1],
    ["Latentinis vektorius", "8 reikšmės", C.accent1, C.background1],
    ["Dekoduotojas", "GRU, 16 neuronų", C.text2, C.background1],
    ["Atkurtas langas", "L × 6 reikšmių", C.background2, C.text1],
  ];
  const bw = 2.0, gap = (WIDTH - 5 * bw) / 4, by = 1.6, bh = 1.5;
  boxes.forEach(([h, sub, fill, col], i) => {
    const x = LEFT + i * (bw + gap);
    card(s, x, by, bw, bh, fill, `Schema ${i + 1}`);
    txt(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } }, { text: sub, options: { fontSize: 15 } }],
      { x: x + 0.1, y: by, w: bw - 0.2, h: bh, align: "center", valign: "middle", color: col, objectName: `Schema ${i + 1} tekstas` });
    if (i < 4) s.addShape(pres.shapes.LINE, { x: x + bw + 0.08, y: by + bh / 2, w: gap - 0.16, h: 0, line: { color: C.accent4, width: 2, endArrowType: "triangle" }, objectName: `Rodyklė ${i + 1}` });
  });
  // the score: input compared with its reconstruction
  const x0 = LEFT + bw / 2, x1 = LEFT + 4 * (bw + gap) + bw / 2, ly = by + bh + 0.42;
  s.addShape(pres.shapes.LINE, { x: x0, y: by + bh, w: 0, h: 0.42, line: { color: C.accent2, width: 1.75 }, objectName: "Balo linija 1" });
  s.addShape(pres.shapes.LINE, { x: x1, y: by + bh, w: 0, h: 0.42, line: { color: C.accent2, width: 1.75 }, objectName: "Balo linija 2" });
  s.addShape(pres.shapes.LINE, { x: x0, y: ly, w: x1 - x0, h: 0, line: { color: C.accent2, width: 1.75 }, objectName: "Balo linija 3" });
  txt(s, "anomalijos balas: vidutinė kvadratinė atkūrimo klaida (MSE)", { x: 3.37, y: ly - 0.2, w: 6.6, h: 0.4, fontSize: 16, bold: true, color: C.accent2, align: "center", valign: "middle", fill: { color: C.background1 }, objectName: "Balo užrašas" });
  const cw = (WIDTH - 2 * 0.3) / 3, cy = 4.15, ch = 2.15;
  [["Idėja", "Modelis mato tik normalius mokymo langus. Įprastą judėjimą jis atkuria gerai, o purtymą ir apvertimą prasčiau, todėl jų klaida didesnė.", C.accent6],
   ["Slenkstis", "95 % kvantilis (q95) mokymo arba validacijos klaidų. Langas, kurio klaida didesnė, sukelia aliarmą.", C.accent2],
   ["Mokymas", "PyTorch, Adam, mokymosi greitis 0,001, paketas 64, iki 60 epochų, stabdoma po 10 epochų be pagerėjimo. 3166 parametrai.", C.text2]]
    .forEach(([h, b, col], i) => stat(s, LEFT + i * (cw + 0.3), cy, cw, ch, h, b, col, `Metodas ${i + 1}`, { bigSize: 20, head: true, size: 16 }));
  s.addNotes("Autoenkoderis suspaudžia L eilučių langą į aštuonias reikšmes ir bando jį atkurti. Kadangi mokomas tik normaliais duomenimis, neįprastą judėjimą jis atkuria blogiau. Atkūrimo klaida yra anomalijos balas, o slenkstis yra 95 procentų kvantilis.");
}

// ================================================================= 5. reproduction
{
  const s = content("Atkartojimas ir vertinimas", "Straipsnis atkartotas: F1 0,700 (straipsnyje 0,693)");
  const bottom = img(s, FIG("fig_repro.png"), LEFT, 1.3, 7.0, "Įvykių F1: mūsų modeliai ir straipsnio rezultatai", "Atkartojimo grafikas");
  txt(s, "3 paleidimų vidurkis: sujungtas AE su 11 stulp. ir GRU-AE su L = 10; kiti vienas paleidimas.", { x: LEFT, y: bottom + 0.05, w: 7.0, h: 0.35, fontSize: 12, color: C.accent4, objectName: "Grafiko pastaba" });
  const x = 8.0, w = RIGHT - 8.0;
  stat(s, x, 1.45, w, 1.6, "0,818", "GRU-AE, 6 IMU, L = 10 (TP 36, FP 13). Straipsnio geriausias be GPS koordinačių: 0,821.", C.accent1, "GRU");
  stat(s, x, 3.3, w, 1.6, "Sąlygos skiriasi", "39 žymos vietoj 42 įvykių, 3 paleidimų vidurkis vietoj 20 modelių. Sutapimas patvirtina tik vertinimo kodą.", C.text2, "Sąlygos", { bigSize: 20, head: true });
  stat(s, x, 5.15, w, 1.6, "Slenkstis", "Straipsnio tekste didžiausia mokymo klaida, autorių kode q95. Su didžiausia klaida F1 krenta iki 0,631.", C.accent2, "Slenkstis", { bigSize: 20, head: true });
  s.addNotes("Pirmiausia patikrinome vertinimo kodą: straipsnio visiškai sujungtas autoenkoderis su tais pačiais 11 stulpelių gavo 0,700, straipsnyje 0,693. GRU autoenkoderis su 10 eilučių langu pasiekė 0,818, beveik kaip geriausias straipsnio modelis. LSTM davė tą patį F1, o tie patys 11 stulpelių GRU modelio rezultatą pablogino.");
}

// ================================================================= 6. why event F1 does not work
{
  const s = content("Atkartojimas ir vertinimas", "Įvykių F1 netinka: aliarmas visiems langams gauna 0,947");
  const items = [
    ["0,947", "F1, kai aliarmas skelbiamas visiems langams: visa serija be žymos yra tik vienas FP", C.accent2],
    ["0,818", "F1 GRU autoenkoderio su slenksčiu q95 mokymo klaidų", C.accent1],
    ["47 %", "testo langų (L = 10) yra ±1 min nuo žymos", C.accent4],
    ["48 %", "testo langų sukelia aliarmą su slenksčiu q95 mokymo klaidų", C.accent2],
  ];
  const cw = (WIDTH - 3 * 0.3) / 4;
  items.forEach(([big, small, col], i) => stat(s, LEFT + i * (cw + 0.3), 1.4, cw, 1.6, big, small, col, `Metrika ${i + 1}`, { size: 14 }));
  img(s, OLD("fig_timeline.png"), LEFT, 3.1, WIDTH, "GRU autoenkoderio klaida testo languose laiko tvarka su slenksčiu q95; oranžiniai taškai viršija slenkstį", "Klaidos laiko eilutė");
  s.addNotes("Straipsnio metrikoje visa aliarmų serija be žymos skaičiuojama kaip vienas klaidingas aliarmas. Be to, beveik pusė langų yra minutės atstumu nuo žymos. Todėl detektorius, kuris aliarmą skelbia visada, gauna 0,947, daugiau nei bet kuris modelis. Apačioje matyti, kad su q95 slenksčiu aliarmą sukelia beveik pusė testo langų. Tokia metrika modelių nesurikiuoja.");
}

// ================================================================= 7. new evaluation
{
  const s = content("Atkartojimas ir vertinimas", "Nauja metrika: eilučių AUROC tose pačiose 1210 eilučių");
  img(s, FIG("fig_eval.png"), LEFT, 1.3, WIDTH, "Testo sesijos: eilučių skaičius, pusė A ar B ir žymų skaičius", "Pusių grafikas");
  const items = [
    ["1210 eilučių", "Kiekviena gauna ją užbaigiančio lango balą. Teigiama, jei ±1 min nuo žymos (38 % eilučių)."],
    ["Pusės A ir B", "Sesijos su žymomis ir be jų skirstomos pakaitomis. Sprendimai pagal A, pusė B patikrai."],
    ["3 paleidimai", "Vidurkis ir standartinis nuokrypis (SD). AUROC nepriklauso nuo slenksčio; papildomai AUPRC."],
  ];
  const cw = (WIDTH - 2 * 0.3) / 3;
  items.forEach(([big, small], i) => stat(s, LEFT + i * (cw + 0.3), 5.1, cw, 1.7, big, small, [C.text2, C.accent6, C.text2][i], `Vertinimas ${i + 1}`, { bigSize: 22, size: 15 }));
  s.addNotes("Nuo čia pagrindinė metrika yra eilučių AUROC. Visi variantai vertinami tose pačiose 1210 eilučių, todėl skirtingi langai ir paruošimai palyginami. Testo sesijos padalytos į dvi puses: renkamės pagal pusę A, o pusė B lieka patikrai. Kiekvienas modelis mokytas tris kartus.");
}

// ================================================================= 8. attention
pres.addSection({ title: "GRU autoenkoderio tobulinimas" });
{
  const s = content("GRU autoenkoderio tobulinimas", "Šeši dėmesio variantai: skirtumai mažesni už sklaidą");
  const bottom = img(s, FIG("fig_attention.png"), LEFT, 1.35, WIDTH, "Dėmesio variantų lango AUROC su standartiniu nuokrypiu ir AUPRC", "Dėmesio grafikas");
  note(s, "Čia lango AUROC: langas teigiamas, jei žyma ±1 min nuo jo intervalo, todėl jis nelyginamas su eilučių AUROC. E aplenkia latentinį vektorių: mokymo MSE 0,0037 (bazinio 0,0226), tikėtina, kad atkuria ir anomalijas; AUPRC 0,026 mažesnis.", bottom + 0.2, { h: 0.9 });
  s.addNotes("Visi šeši dėmesio variantai, nuo savidėmesio iki transformerio koduotojo, telpa į bazinio modelio sklaidą tarp paleidimų. Vienintelis išsiskiriantis yra E: dekoduotojas tiesiogiai mato koduotojo būsenas, todėl išmoksta atkurti beveik viską, ir anomalijas taip pat. Išvada: architektūra nėra kliūtis, todėl ieškojome kitur.");
}

// ================================================================= 9. pipeline
{
  const s = content("GRU autoenkoderio tobulinimas", "Validacijos sesijos: aliarmą sukelia 32 %, o ne 42 % langų");
  const bottom = img(s, FIG("fig_pipeline.png"), LEFT, 1.35, WIDTH, "Paruošimo žingsniai: eilučių AUROC ir aliarmą sukėlusių langų dalis su TP ir FP", "Paruošimo grafikas");
  note(s, "Paruošimo pakeitimai AUROC beveik nekeitė (0,817–0,823). Kas šešta mokymo sesija (14) atidėta validacijai: iš jos imamas ankstyvasis stabdymas ir slenkstis, FP sumažėjo nuo 17,3 iki 11,3.", bottom + 0.2);
  s.addNotes("Pirmiausia sutvarkėme duomenų paruošimą. Eilutės su neteisingu GPS paliekamos, nes jų IMU dalis normali, o langai nebejungia dviejų sesijų. Svarbiausia, kad slenkstis imamas iš validacijos sesijų, kurių modelis nematė: tada aliarmą sukelia trečdalis, o ne beveik pusė langų. Apačioje du kiti žingsniai, apie juos kitose skaidrėse.");
}

// ================================================================= 10. features and window length
{
  const s = content("GRU autoenkoderio tobulinimas", "Papildomi požymiai ir lango ilgis nepadėjo");
  const bottom = img(s, FIG("fig_features.png"), LEFT, 1.35, WIDTH, "Požymių rinkinių AUROC pusėse A ir B; lango ilgio AUROC ir pasiekiamų žymų skaičius", "Požymių grafikas");
  note(s, "Su |a| ir |B| AUROC pusėje A pakilo nuo 0,805 iki 0,811, bet pusėje B nukrito nuo 0,848 iki 0,827. L = 6–10 davė 0,813–0,819, L = 5 tik 0,805. Pasirinktas L = 9: pasiekia 36 žymas, L = 5 visas 39.", bottom + 0.2);
  s.addNotes("Bandėme orientacijai nejautrius modulius, pasisukimo kampą ir pokyčius tarp eilučių. Nė vienas nepadėjo. |a| ir |B| pusėje A atrodė geriau, bet pusėje B aiškiai blogiau, todėl antra pusė ir reikalinga. Trumpesnis langas pasiekia daugiau žymų, bet jas prasčiau rikiuoja.");
}

// ================================================================= 11. denoising
{
  const s = content("GRU autoenkoderio tobulinimas", "Gauso triukšmas mokymo metu: AUROC nuo 0,827 iki 0,843");
  img(s, FIG("fig_sigma.png"), LEFT, 1.35, 7.2, "Eilučių AUROC pagal triukšmo standartinį nuokrypį su sklaidos juosta ir pusėmis A, B", "Triukšmo grafikas");
  const x = 8.1, w = RIGHT - 8.1;
  stat(s, x, 1.45, w, 1.65, "0,843 ± 0,006", "DAE σ = 0,5, 6 IMU, L = 9 (pusė B 0,868). Tas pats modelis be triukšmo 0,827, dvikryptis DAE 0,838.", C.accent1, "DAE");
  stat(s, x, 3.3, w, 1.65, "Kaip veikia", "Prie įvesties pridedamas Gauso triukšmas, atkurti reikia švarų langą. Nuo σ = 0,5 AUROC nebekyla, sklaida mažėja nuo 0,008 iki 0,002.", C.text2, "Triukšmas", { bigSize: 20, head: true });
  stat(s, x, 5.15, w, 1.65, "Pasirinkta matant pusę B", "Pagal pusę A būtų rinktas DAE su |a|, |B| (0,828 ir 0,824). Skirtumas mažesnis už sklaidą, rekomenduojamas paprastesnis.", C.accent2, "Pastaba", { bigSize: 20, head: true });
  s.addNotes("Triukšmą šalinantis autoenkoderis yra vienintelis aiškus laimėjimas. Mokant prie įvesties pridedamas triukšmas, o atkurti reikia švarų langą, todėl modelis nebeišmoksta tiesiog kopijuoti. Grafike pavyzdys su |a| ir |B|: nauda auga iki sigma 0,5 ir toliau nebekyla. Sąžiningai: paprastesnį 6 stulpelių modelį pasirinkome jau matę pusės B rezultatą.");
}

// ================================================================= 12. false alarms
pres.addSection({ title: "Klaidingi aliarmai ir atviri klausimai" });
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Vidurkis ir mediana: FP nuo 12 iki 10, TP lieka 36");
  img(s, FIG("fig_alarms.png"), LEFT, 1.35, 8.0, "Aptiktų žymų ir klaidingų aliarmų skaičius kiekvienai aliarmo taisyklei", "Aliarmų grafikas");
  const x = 8.95, w = RIGHT - 8.95;
  stat(s, x, 1.45, w, 1.6, "Du darbo taškai", "3 modelių vidurkis + b: TP 36, FP 10. Griežčiau, su f: TP 32, FP 6.", C.accent1, "Darbo taškai", { bigSize: 20, head: true });
  stat(s, x, 3.25, w, 1.85, "Kodėl c ir g nepasiteisino", "Anomalijos eina serijomis tose pačiose sesijose: ankstesnis sesijos lygis jau apima ankstesnę anomaliją ir paslepia kitą.", C.accent2, "Nesėkmė", { bigSize: 20, head: true });
  txt(s, "Slenkstis q95 validacijos balų. Mediana glodina balą: AUROC nuo 0,843 iki 0,827. Taisyklės d–f sugalvotos pamačius, kad c nepasiteisino.", { x, y: 5.3, w, h: 1.4, fontSize: 14, color: C.accent4, objectName: "Aliarmų pastaba" });
  s.addNotes("Modelis tas pats, keičiasi tik tai, kaip klaida tampa aliarmu. Trijų paskutinių langų mediana ir trijų modelių vidurkis numuša pavienius šuolius ir FP sumažėja nuo 12 iki 10, neprarandant žymų. Griežtesnė taisyklė palieka 6 FP, bet praranda keturias žymas. Adaptyvus slenkstis ir GBM prognozė nepasiteisino, nes anomalijos teste eina viena po kitos.");
}

// ================================================================= 13. other scores
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Kiti balai rikiuoja ne geriau už MSE");
  img(s, FIG("fig_scores.png"), LEFT, 1.35, 7.6, "Eilučių AUROC kitiems anomalijos balams ir detektoriams be neuroninio tinklo", "Balų grafikas");
  const x = 8.6, w = RIGHT - 8.6;
  stat(s, x, 1.45, w, 1.65, "Mahalanobis ir EWMA", "Rikiuoja kiek prasčiau nei MSE (0,833 ir 0,837). EWMA, kaip ir mediana, FP sumažina iki 10,7.", C.text2, "Mahalanobis", { bigSize: 20, head: true });
  stat(s, x, 3.3, w, 1.65, "Latentinis vektorius", "Isolation Forest 0,747, vienos klasės SVM 0,685, ECOD 0,642: šiam tikslui netinka.", C.accent2, "Latentas", { bigSize: 20, head: true });
  stat(s, x, 5.15, w, 1.65, "Be neuroninio tinklo", "Isolation Forest su lango statistiniais rodikliais 0,812, beveik kaip bazinis GRU-AE (0,817).", C.accent4, "Klasikinis", { bigSize: 20, head: true });
  s.addNotes("Tuos pačius apmokytus modelius vertinome kitais balais. Mahalanobio atstumas ir glodinta klaida rikiuoja šiek tiek prasčiau nei paprasta MSE. Latentinio vektoriaus detektoriai silpni. Svarbu palyginimui: Isolation Forest su paprastais lango statistiniais rodikliais beveik prilygsta baziniam GRU autoenkoderiui, aiškiai jį lenkia tik triukšmą šalinantis variantas.");
}

// ================================================================= 14. session starts
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Atviras klausimas: 3 žymos sesijų pradžioje");
  img(s, FIG("fig_starts.png"), LEFT, 1.4, 7.3, "Pasiekiamų žymų, TP ir FP skaičius su papildomu L = 6 modeliu sesijų pradžiose", "Pradžių grafikas");
  const x = 8.3, w = RIGHT - 8.3;
  stat(s, x, 1.45, w, 1.6, "Problema", "3 žymos yra pirmose 6–8 sesijos eilutėse: 9 eilučių langas sesijos viduje jų nepasiekia.", C.text2, "Problema", { bigSize: 20, head: true });
  stat(s, x, 3.25, w, 1.6, "Bandymas", "Antras DAE su L = 6 tik toms eilutėms, kurios dar neturi 9 eilučių lango.", C.accent6, "Bandymas", { bigSize: 20, head: true });
  stat(s, x, 5.05, w, 1.75, "Kodėl nepadėjo", "Normalių validacijos sesijų pradžiose slenkstį viršija apie ketvirtadalis eilučių. Daugiau žymų pasiekiama, bet TP nepadaugėja.", C.accent2, "Kodėl", { bigSize: 20, head: true });
  s.addNotes("Trys žymos yra pačioje sesijos pradžioje, todėl jų nepasiekia joks 9 eilučių langas. Pridėjome trumpesnio lango modelį tik toms eilutėms. Visas 39 žymas pasiekti galima, bet normalių sesijų pradžios irgi atrodo neįprastai, nes dėžė ką tik paimta. Su bendru slenksčiu prarandame kitas žymas, su atskiru nieko naujo nerandame.");
}

// ================================================================= 15. sessions 11 and 12
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Sesijos 11 ir 12: dėžė judėjo, bet žymų nėra");
  const bottom = img(s, FIG("fig_sessions_1112.png"), LEFT, 1.3, WIDTH, "Pagreičio modulis testo sesijose 11, 12 ir 18 bei eilučių su |a| > 10,5 skaičius kiekvienoje testo sesijoje", "Sesijų grafikas");
  note(s, "Iš 10 likusių klaidingų aliarmų (3 modelių vidurkis + b) 5 yra sesijoje 11, 3 sesijoje 12. Klaida čia viršija slenkstį 49 ir 22 eilutėse, kaip sesijose su žymomis. Ar tai nepažymėti įvykiai, iš duomenų nustatyti negalima.", bottom + 0.12, { h: 0.85 });
  s.addNotes("Kairėje ir viduryje dvi testo sesijos be žymų, dešinėje sesija su aštuoniomis žymomis. Sesijose 11 ir 12 pagreičio modulis kelis kartus pakyla virš 10,5, ko kitos sesijos be žymų beveik neturi. Modelis į jas reaguoja taip pat, kaip į pažymėtas anomalijas. Jei tai nepažymėti purtymai, dauguma likusių klaidingų aliarmų nėra klaidingi. Tai klausimas duomenų autoriams.");
}

// ================================================================= 16. synthetic anomalies
pres.addSection({ title: "Sintetinės anomalijos" });
{
  const s = content("Sintetinės anomalijos", "Sintetinės anomalijos atpažįstamos, tikros ne");
  const lw = 4.25;
  card(s, LEFT, 1.45, lw, 3.25, C.background2, "Mokymas kortelė");
  txt(s, "Kaip mokoma", { x: LEFT + 0.22, y: 1.6, w: lw - 0.44, h: 0.4, fontSize: 20, bold: true, color: C.accent6, objectName: "Mokymas antraštė" });
  txt(s, bullets([
    "Į normalų mokymo langą įterpiamas apvertimas (30 %), purtymas (30 %) arba abu (40 %).",
    "Apvertimas: 3D rotacija 45–180°. Purtymas: 1–3 eilutės, 1–5 m/s².",
    "Klasifikatorius atskiria įterptus langus; balas yra įvykio tikimybė.",
  ], { paraSpaceAfter: 8 }), { x: LEFT + 0.22, y: 2.1, w: lw - 0.44, h: 2.5, fontSize: 15, objectName: "Mokymas sąrašas" });
  stat(s, LEFT, 4.95, lw, 1.85, "Kodėl neperkeliama", "Ties 34 iš 36 pasiekiamų žymų dėžė pasisuka daugiau nei 20°. Vien purtymo įterpimas: MLP 0,550.", C.accent2, "Perkėlimas", { bigSize: 20, head: true });
  img(s, FIG("fig_synth.png"), 5.1, 1.35, RIGHT - 5.1, "Sintetinis AUROC ir eilučių AUROC su tikromis žymomis kiekvienam klasifikatoriui", "Sintetinių grafikas");
  s.addNotes("Kitas kelias: į normalius langus fiziškai įterpiame dirbtinius apvertimus ir purtymus ir mokome klasifikatorių juos atskirti. Sintetinius įvykius naujose sesijose visi klasifikatoriai atpažįsta beveik be klaidų, bet su tikromis žymomis gauna tik 0,615–0,748, mažiau nei DAE. Tikrose žymose vyrauja pasisukimai, o vien purtymas beveik nieko neduoda.");
}

// ================================================================= 17. injection variants
{
  const s = content("Sintetinės anomalijos", "Įterpimo pakeitimai daugiausia sumažino sklaidą");
  const bottom = img(s, FIG("fig_variants.png"), LEFT, 1.35, WIDTH, "MLP AUROC pokytis pusėje A kiekvienam įterpimo pakeitimui ir kiekvieno paleidimo AUROC su baziniu įterpimu ir pakeitimų deriniu", "Pakeitimų grafikas");
  note(s, "Pakeitimai atrinkti pagal pusę A ir sujungti. Sklaida tarp paleidimų sumažėjo nuo 0,067 iki 0,012. Vidurkis pakilo nuo 0,748 iki 0,787, bet tai lėmė vienas nepavykęs bazinis paleidimas (0,672). 3 MLP vidurkis: 0,799 (pusėje B 0,816).", bottom + 0.15, { h: 0.9 });
  s.addNotes("Ištyrėme dešimt įterpimo pakeitimų. Pagal pusę A atrinkome penkis ir sujungėme. Derinys daugiausia sumažino priklausomybę nuo pradinės reikšmės. Vidurkio prieaugis atrodo didelis, bet jį lėmė vienas nepavykęs bazinis paleidimas; kiti du baziniai paleidimai beveik tokie pat kaip derinys.");
}

// ================================================================= 18. overall comparison
pres.addSection({ title: "Palyginimas ir išvados" });
{
  const s = content("Palyginimas ir išvados", "Bendras palyginimas: geriausias triukšmą šalinantis GRU-AE");
  const bottom = img(s, FIG("fig_overall.png"), LEFT, 1.3, WIDTH, "Pagrindinių metodų eilučių AUROC tose pačiose 1210 testo eilučių", "Palyginimo grafikas");
  note(s, "DAE (0,843) lenkia Isolation Forest su lango statistiniais rodikliais (0,812) ir trijų MLP vidurkį iš sintetinių anomalijų (0,799). Standartinis nuokrypis tarp paleidimų 0,002–0,007, todėl apie 0,01 skirtumai yra ties patikimumo riba.", bottom + 0.12, { h: 0.85 });
  s.addNotes("Visi metodai toje pačioje skalėje ir tose pačiose eilutėse. Geriausias yra triukšmą šalinantis GRU autoenkoderis. Mediana ir vidurkis kiek sumažina AUROC, bet mažina klaidingus aliarmus. Klasikinis Isolation Forest yra stiprus palyginimo taškas. Klasifikatoriai iš sintetinių anomalijų atsilieka.");
}

// ================================================================= 19. conclusions
{
  const s = content("Palyginimas ir išvados", "Išvados");
  const items = [
    ["0,700", "Vertinimo kodas atkartoja straipsnį (0,693). GRU-AE su 10 eilučių langu: F1 0,818, straipsnio geriausias be GPS koordinačių 0,821.", C.text2],
    ["0,947", "Tiek įvykių F1 gauna aliarmas visiems langams, todėl modelius lyginame eilučių AUROC.", C.accent2],
    ["0,846–0,850", "Šeši dėmesio variantai (lango AUROC, bazinis 0,848) ir dvikryptis koduotojas: skirtumai mažesni už sklaidą.", C.text2],
    ["0,843", "Gauso triukšmas pakėlė AUROC nuo 0,827 iki 0,843 (bazinis 0,817). Validacijos sesijos: aliarmų dalis nuo 42 % iki 32 %.", C.accent1],
    ["FP 10", "3 modelių vidurkis ir 3 langų mediana: FP nuo 12 iki 10, TP lieka 36. Griežtesnė taisyklė: FP 6, TP 32.", C.accent1],
    ["0,799", "Sintetinės anomalijos, 3 MLP vidurkis: mažiau nei DAE (0,843) ir Isolation Forest (0,812).", C.accent2],
  ];
  const cw = (WIDTH - 2 * 0.3) / 3, ch = 2.5;
  items.forEach(([big, small, col], i) => stat(s, LEFT + (i % 3) * (cw + 0.3), 1.45 + Math.floor(i / 3) * (ch + 0.3), cw, ch, big, small, col, `Išvada ${i + 1}`, { bigSize: 28, size: 16 }));
  s.addNotes("Šešios išvados. Atkartojome straipsnį, bet jo metrika modelių nesurikiuoja, todėl perėjome prie AUROC. Architektūros keitimas nepadėjo, padėjo mokymo pakeitimai: slenkstis iš validacijos ir triukšmas. Paprastas glodinimas sumažina klaidingus aliarmus. Sintetinės anomalijos šiems duomenims neperkeliamos.");
}

// ================================================================= 20. limits and open questions
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Palyginimas ir išvados" });
  s.addText("Ribos ir atviri klausimai", { placeholder: "title" });
  const cols = [
    ["Sąžiningumo pastabos", C.accent5, ["6 stulpelių DAE pasirinktas jau žinant pusės B rezultatą.", "Aliarmų taisyklės d–f sugalvotos pamačius, kad c nepasiteisino.", "MLP vidurkio prieaugį lėmė vienas nepavykęs bazinis paleidimas."]],
    ["Vertinimo ribos", C.accent2, ["39 žymos ir vienas testo failas.", "SD tarp paleidimų 0,002–0,007: apie 0,01 skirtumai ties patikimumo riba.", "3 žymos sesijų pradžioje nepasiekiamos be naujų FP."]],
    ["Atviri klausimai", C.accent1, ["8 iš 10 likusių klaidingų aliarmų yra sesijose 11 ir 12, kur dėžė judėjo.", "Ar tai nepažymėti įvykiai? Klausimas duomenų autoriams.", "Jei taip, dauguma likusių aliarmų nėra klaidingi."]],
  ];
  const cw = 3.91, gap = 0.2;
  cols.forEach(([h, col, items], i) => {
    const x = LEFT + i * (cw + gap);
    card(s, x, 2.35, cw, 4.4, C.text2, `Pabaiga ${i + 1} kortelė`);
    txt(s, h, { x: x + 0.3, y: 2.55, w: cw - 0.6, h: 0.5, fontSize: 20, bold: true, color: col, objectName: `Pabaiga ${i + 1} antraštė` });
    txt(s, bullets(items, { paraSpaceAfter: 10 }), { x: x + 0.3, y: 3.2, w: cw - 0.6, h: 3.4, fontSize: 16, color: C.background1, objectName: `Pabaiga ${i + 1} sąrašas` });
  });
  s.addNotes("Pabaigai ribos. Du sprendimai priimti matant visą testą, ir mes tai sakome atvirai. Su 39 žymomis ir vienu testo failu maži skirtumai tarp modelių statistiškai nieko nereiškia. Didžiausias atviras klausimas yra sesijos 11 ir 12: jei ten buvo nepažymėti įvykiai, mūsų modelis juos rado. Ačiū, laukiame klausimų.");
}

// --pdf: export final.pdf with Microsoft PowerPoint. PowerPoint is sandboxed, so the deck is copied into its
// container, exported there, and the PDF copied back; the temporary folder is removed afterwards.
function exportPdf() {
  const fs = require("fs");
  const os = require("os");
  const { execFileSync } = require("child_process");
  const tmp = path.join(os.homedir(), "Library/Containers/com.microsoft.Powerpoint/Data/final_deck_export");
  fs.mkdirSync(tmp, { recursive: true });
  const src = path.join(tmp, "final.pptx"), pdf = path.join(tmp, "final.pdf");
  fs.copyFileSync(OUT, src);
  const script = `tell application "Microsoft PowerPoint"
  open POSIX file "${src}"
  delay 2
  save active presentation in POSIX file "${pdf}" as save as PDF
  close active presentation saving no
end tell`;
  try {
    execFileSync("osascript", ["-e", script], { timeout: 180000 });
    fs.copyFileSync(pdf, path.join(HERE, "final.pdf"));
    console.log("written", path.join(HERE, "final.pdf"));
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
  if (process.argv.includes("--pdf")) exportPdf();
})();
