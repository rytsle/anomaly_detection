// Final overview deck (Lithuanian, 20 slides) with the user's palette
// (#251f1b #f6f6f6 #4e4d4c #ffffff #f9c25c #f28d5a #eb5757 #b85f73 #bc7488 #bf889d). Writes final.pptx/.pdf.
// Build (from anywhere):
//   uv run --no-project --with pandas --with matplotlib python slides/make_final_figs.py
//   NODE_PATH=<dir with pptxgenjs and image-size> PPTX_SKILL_DIR=<pptx skill dir> node slides/build_final_deck.js --pdf
// Theme follows build_progress_deck.js. Every number on the slides is the one in report/ataskaita.pdf
// (report/data.py and report/content.py); the plots in final_figs/ are drawn from the same CSVs by make_final_figs.py.
// fig_anomaly.png (redrawn) and fig_timeline.png (recoloured) come from make_final_figs.py as well.
// Layouts vary on purpose (plot + one line, one big number, two columns, notes placed on the plot), so the
// slides do not all share one card grid. Colour: mauve B85F73 = what worked, red EB5757 = what did not, the rest neutral.
const path = require("path");
const pptxgen = require("pptxgenjs");
const { imageSize } = require("image-size");
const { applyTheme } = require(process.env.PPTX_SKILL_DIR + "/scripts/apply_theme.js");

const HERE = __dirname;
const FIG = (f) => path.join(HERE, "final_figs", f);
const OLD = (f) => path.join(HERE, "final_figs", f);
const OUT = path.join(HERE, "final.pptx");

const THEME = {
  name: "Anomalijos",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "251F1B", lt1: "FFFFFF", dk2: "4E4D4C", lt2: "F6F6F6",
    accent1: "B85F73",   // mauve: our final result / what worked
    accent2: "EB5757",   // red: anomalies / what failed
    accent3: "BF889D",   // light mauve: subtitles on the dark slide, divider lines
    accent4: "4E4D4C",   // grey: captions, page numbers, arrows
    accent5: "F9C25C", accent6: "F28D5A",
    hlink: "B85F73", folHlink: "4E4D4C",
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
const TEAL = C.accent1, ORANGE = C.accent2, GREY = C.accent4;
// the same page number on every layout except the title slide (a fresh object each time: pptxgenjs mutates options)
const pageNo = () => ({ x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 12, color: C.accent4, align: "right" });

pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: LEFT, y: 1.9, w: 11.0, h: 1.7, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: LEFT, y: 0.35, w: WIDTH, h: 0.85, fontSize: 30, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: pageNo(),
});
// last slide: one question, set large in the middle of a white slide
pres.defineSlideMaster({
  title: "STATEMENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: LEFT, y: 2.0, w: WIDTH, h: 1.6, fontSize: 38, bold: true, color: C.text1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
  ],
  slideNumber: pageNo(),
});

// ---------------------------------------------------------------- helpers
// a number and its unit (or "L = 9", "FP 10") never split across lines
const nb = (t) => t.replace(/(\d) (%|min|s\b|m\/s²|MLP|modelių|langų|paleidimų|žymos|žymas|žymų|eilučių|eilutė|sesijų|sesijoje|kartus|stulpelių|stulpeliai|IMU|epochų|parametrai)/g, "$1 $2")
  .replace(/(^|[\s(])([Lσ]) = (\d)/g, "$1$2 = $3").replace(/\b(FP|TP|F1|q95) (\d)/g, "$1 $2")
  .replace(/(sesijos|sesijose|sesijoje) (\d)/g, "$1 $2").replace(/(\d) ir (\d)/g, "$1 ir $2");
const fix = (text) => (typeof text === "string" ? nb(text) : text.map((r) => ({ ...r, text: nb(r.text) })));
const txt = (s, text, o) => s.addText(fix(text), { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 16, ...o });
// a run of text inside a paragraph array
const run = (text, o = {}) => ({ text, options: o });
const bullets = (items, o = {}) => items.map((t, i) => ({ text: t, options: { bullet: { indent: 18 }, breakLine: i < items.length - 1, paraSpaceAfter: 10, ...o } }));
// picture placed by width (or by height with byH), the other side from the file's own aspect ratio
const img = (s, file, x, y, w, alt, name, byH = false) => {
  const d = imageSize(file);
  let h = (w * d.height) / d.width;
  if (byH) { h = w; w = (h * d.width) / d.height; }
  s.addImage({ path: file, x, y, w, h, altText: alt, objectName: name });
  return { x, y, w, h, bottom: y + h, right: x + w };
};
const content = (section, title) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
};
const caption = (s, text, x, y, w, h = 0.35, o = {}) => txt(s, text, { x, y, w, h, fontSize: 13, color: GREY, objectName: "Paaiškinimas", ...o });

// ================================================================= 1. title
pres.addSection({ title: "Užduotis ir duomenys" });
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Užduotis ir duomenys" });
  txt(s, "ECMI 2026 studentų konkursas · P170B132 Neuroninių tinklų metodai, projektas", { x: LEFT, y: 0.6, w: WIDTH, h: 0.4, fontSize: 16, color: C.accent3, objectName: "Antraštės eilutė" });
  s.addText("Tyčinio dėžės purtymo ir apvertimo aptikimas NB-IoT sekiklio IMU duomenyse", { placeholder: "title" });
  txt(s, [run("Geriausiai veikė triukšmą šalinantis GRU autoenkoderis: eilučių AUROC "), run("0,843", { bold: true, color: TEAL }), run(", bazinio modelio 0,817.")],
    { x: LEFT, y: 3.85, w: WIDTH, h: 0.5, fontSize: 20, color: C.background1, objectName: "Pagrindinis rezultatas" });
  txt(s, [
    run("Rytis Šlefendoras, Klaudija Petrauskaitė, Paulina Sabanskytė · MGDMI-3 gr.", { breakLine: true, color: C.background1 }),
    run("Tikrino doc. Paulius Palevičius · Kauno technologijos universitetas, Kaunas 2026", { color: C.accent3 }),
  ], { x: LEFT, y: 6.0, w: WIDTH, h: 0.8, fontSize: 16, paraSpaceAfter: 4, objectName: "Autoriai" });
  s.addNotes("Mūsų projektas yra ECMI 2026 studentų konkurso užduotis. Iš prie dėžės pritvirtinto NB-IoT sekiklio inercinio jutiklio duomenų reikia aptikti tyčinį dėžės purtymą ir apvertimą. Trumpai rezultatas: geriausiai veikė triukšmą šalinantis GRU autoenkoderis, eilučių AUROC 0,843. Toliau eisime tokia tvarka: duomenys, straipsnio atkartojimas, kodėl pakeitėme metriką, kas modelį pagerino, kas ne, ir kas liko neaišku.");
}

// ================================================================= 2. task and data
{
  const s = content("Užduotis ir duomenys", "Ką reikia rasti");
  txt(s, [
    run("Prie dėžės pritvirtintas NB-IoT sekiklis maždaug kas 10 s siunčia vieną eilutę: 3 ašių pagreičio ir magnetinio lauko RMS (matuojama kas 15 ms) ir GPS.", { breakLine: true }),
    run("Mokymui turime 12 678 eilutes be žymų: automobilis Novi Sade, 2021 m. sausis ir kovas.", { breakLine: true }),
    run("Teste yra 1571 eilutė ir "), run("39 anomalijų žymos", { bold: true, color: ORANGE }), run(" (straipsnyje minimi 42 įvykiai). Kiekviena žyma yra vienas laiko momentas, kai dėžė buvo purtoma arba apversta."),
  ], { x: LEFT, y: 1.55, w: 4.9, h: 4.6, fontSize: 17, paraSpaceAfter: 16, objectName: "Užduoties tekstas" });
  const p = img(s, OLD("fig_anomaly.png"), 6.0, 1.4, 6.73, "Testo atkarpa 2021-01-21: pagreičio ir magnetinio lauko RMS pagal ašis, vertikalios linijos žymi anomalijas", "Anomalijų pavyzdys");
  caption(s, "Testo atkarpa 2021-01-21. Žymos (raudonos linijos) sutampa su gravitacijos ašies pasikeitimu: dėžė apverčiama ant kito šono.", 6.0, p.bottom + 0.1, 6.73, 0.6);
  caption(s, "Duomenys: Savic ir kt. (2021), IEEE Access; Lukic, Savic (2021), Zenodo", LEFT, 6.65, 5.0, 0.3, { fontSize: 12 });
  s.addNotes("Kiekviena eilutė yra maždaug 10 sekundžių intervalas: trijų ašių pagreičio ir magnetinio lauko RMS ir GPS. Mokymo faile žymų nėra, todėl modelis mokosi tik normalaus elgesio. Teste 39 žymos, kiekviena yra vienas laiko momentas. Paveiksle matyti, kad žyma dažnai sutampa su momentu, kai gravitacija persikelia į kitą ašį, t. y. dėžė apverčiama.");
}

// ================================================================= 3. EDA
{
  const s = content("Užduotis ir duomenys", "Teste dėžė dažniau pasukta ant kito šono");
  img(s, FIG("fig_eda.png"), LEFT, 1.3, WIDTH, "Pagreičio modulio histograma, magnetinio lauko modulis pagal sesiją ir gravitacijos ašies dalis mokymo ir testo duomenyse", "EDA grafikai");
  txt(s, "Failai netvarkingi: 3 laiko žymų formatai, kovo įrašų laikas suapvalintas iki minutės, mokymo failas nesurūšiuotas. 932 mokymo ir 191 testo eilutė turi neteisingą GPS, nors jų IMU reikšmės normalios. Sesijas (84 ir 21) skiriame pagal pauzę, ilgesnę nei 5 min, arba laiką atgal.",
    { x: LEFT, y: 5.2, w: 7.3, h: 1.6, fontSize: 16, color: C.text2, objectName: "Duomenų pastabos" });
  txt(s, "Modeliui lieka 6 IMU stulpeliai, standartizuoti pagal mokymą. GPS judėjimo neaprašo.",
    { x: 8.5, y: 5.2, w: RIGHT - 8.5, h: 1.2, fontSize: 17, objectName: "Modelio įvestis" });
  s.addNotes("Testo duomenyse gravitacija dažniau krenta ne į z ašį, t. y. dėžė dažniau pasukta, o magnetinio lauko lygis priklauso nuo sesijos, ne nuo įvykių. Tyrimo metu radome tris laiko žymų formatus ir eilutes su neteisingu GPS, kurių IMU dalis normali. Sesijas skiriame pagal pauzes: mokyme 84, teste 21. Modeliai naudoja tik 6 IMU stulpelius.");
}

// ================================================================= 4. method
pres.addSection({ title: "Atkartojimas ir vertinimas" });
{
  const s = content("Atkartojimas ir vertinimas", "Modelis mato tik normalų judėjimą");
  const boxes = [
    ["Įvesties langas", "L × 6 reikšmių", C.background2, C.text1],
    ["Koduotojas", "GRU, 16 neuronų", C.text2, C.background1],
    ["Latentinis vektorius", "8 reikšmės", TEAL, C.background1],
    ["Dekoduotojas", "GRU, 16 neuronų", C.text2, C.background1],
    ["Atkurtas langas", "L × 6 reikšmių", C.background2, C.text1],
  ];
  const bw = 2.0, gap = (WIDTH - 5 * bw) / 4, by = 1.7, bh = 1.5;
  boxes.forEach(([h, sub, fill, col], i) => {
    const x = LEFT + i * (bw + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: by, w: bw, h: bh, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: `Schema ${i + 1}` });
    txt(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } }, { text: sub, options: { fontSize: 15 } }],
      { x: x + 0.1, y: by, w: bw - 0.2, h: bh, align: "center", valign: "middle", color: col, objectName: `Schema ${i + 1} tekstas` });
    if (i < 4) s.addShape(pres.shapes.LINE, { x: x + bw + 0.08, y: by + bh / 2, w: gap - 0.16, h: 0, line: { color: GREY, width: 2, endArrowType: "triangle" }, objectName: `Rodyklė ${i + 1}` });
  });
  // the score: input compared with its reconstruction
  const x0 = LEFT + bw / 2, x1 = LEFT + 4 * (bw + gap) + bw / 2, ly = by + bh + 0.42;
  s.addShape(pres.shapes.LINE, { x: x0, y: by + bh, w: 0, h: 0.42, line: { color: ORANGE, width: 1.75 }, objectName: "Balo linija 1" });
  s.addShape(pres.shapes.LINE, { x: x1, y: by + bh, w: 0, h: 0.42, line: { color: ORANGE, width: 1.75 }, objectName: "Balo linija 2" });
  s.addShape(pres.shapes.LINE, { x: x0, y: ly, w: x1 - x0, h: 0, line: { color: ORANGE, width: 1.75 }, objectName: "Balo linija 3" });
  txt(s, "anomalijos balas: vidutinė kvadratinė atkūrimo klaida (MSE)", { x: 3.37, y: ly - 0.2, w: 6.6, h: 0.4, fontSize: 16, bold: true, color: ORANGE, align: "center", valign: "middle", fill: { color: C.background1 }, objectName: "Balo užrašas" });
  txt(s, "Įprastą judėjimą modelis atkuria gerai, o purtymą ir apvertimą prasčiau, todėl jų klaida didesnė. Aliarmas skelbiamas, kai klaida viršija 95 % kvantilį (q95) mokymo arba validacijos klaidų.",
    { x: LEFT, y: 4.45, w: 10.2, h: 1.2, fontSize: 20, objectName: "Idėja" });
  caption(s, "PyTorch, Adam, mokymosi greitis 0,001, paketas 64, iki 60 epochų, stabdoma po 10 epochų be pagerėjimo. 3166 parametrai.", LEFT, 6.35, WIDTH, 0.4, { fontSize: 14 });
  s.addNotes("Autoenkoderis suspaudžia L eilučių langą į aštuonias reikšmes ir bando jį atkurti. Kadangi mokomas tik normaliais duomenimis, neįprastą judėjimą jis atkuria blogiau. Atkūrimo klaida yra anomalijos balas, o slenkstis yra 95 procentų kvantilis. Modelis mažas: 3166 parametrai.");
}

// ================================================================= 5. reproduction
{
  const s = content("Atkartojimas ir vertinimas", "Straipsnio rezultatas atkartotas");
  const p = img(s, FIG("fig_repro.png"), LEFT, 1.3, 5.25, "Įvykių F1: mūsų modeliai ir straipsnio rezultatai", "Atkartojimo grafikas", true);
  caption(s, "3 paleidimų vidurkis: sujungtas AE su 11 stulp. ir GRU-AE su L = 10; kiti vienas paleidimas.", LEFT, p.bottom + 0.05, p.w, 0.35, { fontSize: 12 });
  const x = 8.6, w = RIGHT - x;
  txt(s, "0,700", { x, y: 1.45, w, h: 0.95, fontFace: "Cambria", fontSize: 54, bold: true, color: TEAL, valign: "middle", objectName: "F1 skaičius" });
  txt(s, "įvykių F1 mūsų visiškai sujungto autoenkoderio su 11 stulpelių (straipsnyje 0,693).", { x, y: 2.5, w, h: 0.85, fontSize: 17, objectName: "F1 tekstas" });
  txt(s, "GRU-AE su 6 IMU ir L = 10 gavo 0,818 (TP 36, FP 13), o geriausias straipsnio modelis be GPS koordinačių 0,821.", { x, y: 3.65, w, h: 1.1, fontSize: 16, objectName: "GRU tekstas" });
  txt(s, "Sąlygos skiriasi: 39 žymos vietoj 42 įvykių, 3 paleidimų vidurkis vietoj 20 modelių, todėl sutapimas patvirtina tik vertinimo kodą. Straipsnio tekste slenkstis yra didžiausia mokymo klaida, autorių kode q95; su didžiausia klaida F1 krenta iki 0,631.",
    { x, y: 5.0, w, h: 1.8, fontSize: 14, color: GREY, objectName: "Sąlygos" });
  s.addNotes("Pirmiausia patikrinome vertinimo kodą: straipsnio visiškai sujungtas autoenkoderis su tais pačiais 11 stulpelių gavo 0,700, straipsnyje 0,693. GRU autoenkoderis su 10 eilučių langu pasiekė 0,818, beveik kaip geriausias straipsnio modelis be GPS koordinačių. LSTM davė tą patį F1, o tie patys 11 stulpelių GRU modelio rezultatą pablogino. Sąlygos ne visai tos pačios, todėl tai patvirtina tik vertinimo kodą.");
}

// ================================================================= 6. why event F1 does not work
{
  const s = content("Atkartojimas ir vertinimas", "Įvykių F1 modelių nesurikiuoja");
  txt(s, "0,947", { x: LEFT, y: 1.3, w: 3.7, h: 1.6, fontFace: "Cambria", fontSize: 88, bold: true, color: ORANGE, valign: "middle", objectName: "Didelis skaičius" });
  txt(s, [
    run("Tiek įvykių F1 gauna detektorius, kuris aliarmą skelbia visiems langams. Mūsų GRU autoenkoderis gauna 0,818.", { breakLine: true, fontSize: 19 }),
    run("Visa aliarmų serija be žymos skaičiuojama kaip vienas FP, o 47 % testo langų (L = 10) yra ±1 min nuo žymos.", { fontSize: 15, color: GREY }),
  ], { x: 4.6, y: 1.45, w: RIGHT - 4.6, h: 1.4, paraSpaceAfter: 8, valign: "middle", objectName: "Paaiškinimas" });
  const p = img(s, OLD("fig_timeline.png"), LEFT + 0.25, 3.2, WIDTH - 0.5, "GRU autoenkoderio klaida testo languose laiko tvarka su slenksčiu q95; raudoni taškai viršija slenkstį", "Klaidos laiko eilutė");
  txt(s, "su slenksčiu q95 aliarmą sukelia 48 % testo langų", { x: 6.7, y: 2.9, w: 5.8, h: 0.3, fontSize: 13, color: ORANGE, align: "right", objectName: "Grafiko užrašas" });
  s.addNotes("Straipsnio metrikoje visa aliarmų serija be žymos skaičiuojama kaip vienas klaidingas aliarmas. Be to, beveik pusė langų yra minutės atstumu nuo žymos. Todėl detektorius, kuris aliarmą skelbia visada, gauna 0,947, daugiau nei bet kuris modelis. Apačioje matyti, kad su q95 slenksčiu aliarmą sukelia beveik pusė testo langų. Tokia metrika modelių nesurikiuoja.");
}

// ================================================================= 7. new evaluation
{
  const s = content("Atkartojimas ir vertinimas", "Todėl toliau lyginame eilučių AUROC");
  txt(s, "Visi variantai vertinami tose pačiose 1210 testo eilučių. Kiekviena eilutė gauna ją užbaigiančio lango balą ir yra teigiama, jei yra ±1 min nuo žymos (38 % eilučių). AUROC nepriklauso nuo slenksčio.",
    { x: LEFT, y: 1.35, w: 11.4, h: 1.0, fontSize: 18, objectName: "Metrikos aprašas" });
  const p = img(s, FIG("fig_eval.png"), LEFT, 2.35, WIDTH, "Testo sesijos: eilučių skaičius, pusė A ar B ir žymų skaičius", "Pusių grafikas");
  caption(s, "Sesijos su žymomis ir be jų skirstomos pakaitomis: sprendimai pagal pusę A, pusė B patikrai. Kiekvienas modelis mokytas 3 kartus, rodome vidurkį ir standartinį nuokrypį (SD), papildomai AUPRC.", LEFT, p.bottom + 0.2, WIDTH, 0.65, { fontSize: 14 });
  s.addNotes("Nuo čia pagrindinė metrika yra eilučių AUROC. Visi variantai vertinami tose pačiose 1210 eilučių, todėl skirtingi langai ir paruošimai palyginami. Testo sesijos padalytos į dvi puses: renkamės pagal pusę A, o pusė B lieka patikrai. Kiekvienas modelis mokytas tris kartus.");
}

// ================================================================= 8. attention
pres.addSection({ title: "GRU autoenkoderio tobulinimas" });
{
  const s = content("GRU autoenkoderio tobulinimas", "Ar dėmesys padeda?");
  const p = img(s, FIG("fig_attention.png"), LEFT + 0.3, 1.25, WIDTH - 0.6, "Dėmesio variantų lango AUROC su standartiniu nuokrypiu ir AUPRC", "Dėmesio grafikas");
  txt(s, [run("Ne. ", { bold: true }), run("Visi šeši variantai telpa į bazinio modelio sklaidą: lango AUROC 0,846–0,850, bazinio 0,848.")],
    { x: LEFT, y: p.bottom + 0.15, w: WIDTH, h: 0.4, fontSize: 19, objectName: "Atsakymas" });
  caption(s, "Lango AUROC su eilučių AUROC nelyginamas. E aplenkia latentinį vektorių: mokymo MSE 0,0037 (bazinio 0,0226), tikėtina, kad atkuria ir anomalijas; AUPRC 0,026 mažesnis.", LEFT, p.bottom + 0.62, WIDTH, 0.6);
  s.addNotes("Visi šeši dėmesio variantai, nuo savidėmesio iki transformerio koduotojo, telpa į bazinio modelio sklaidą tarp paleidimų. Čia lango AUROC: langas teigiamas, jei žyma yra minutės atstumu nuo jo intervalo, todėl jo su eilučių AUROC nelyginame. Vienintelis išsiskiriantis yra E: dekoduotojas tiesiogiai mato koduotojo būsenas, todėl išmoksta atkurti beveik viską, ir anomalijas taip pat. Išvada: architektūra nėra kliūtis, todėl ieškojome kitur.");
}

// ================================================================= 9. pipeline
{
  const s = content("GRU autoenkoderio tobulinimas", "Slenkstį imame iš sesijų, kurių modelis nematė");
  const p = img(s, FIG("fig_pipeline.png"), LEFT, 2.0, 9.1, "Paruošimo žingsniai: eilučių AUROC ir aliarmą sukėlusių langų dalis su TP ir FP", "Paruošimo grafikas");
  const x = 10.0, w = RIGHT - x;
  txt(s, [run("Aliarmą sukelia "), run("32 %", { bold: true, color: TEAL }), run(" langų, o ne 42 %, kai slenkstis imamas iš validacijos sesijų.")], { x, y: 2.1, w, h: 1.9, fontSize: 19, objectName: "Aliarmų tekstas" });
  txt(s, "Validacijai atidėta kas šešta mokymo sesija (14): iš jų imamas ir ankstyvasis stabdymas. FP sumažėjo nuo 17,3 iki 11,3.", { x, y: 4.2, w, h: 1.3, fontSize: 14, color: GREY, objectName: "Validacijos tekstas" });
  caption(s, "Kiti paruošimo pakeitimai AUROC beveik nekeitė (0,817–0,823).", LEFT, p.bottom + 0.25, 9.1, 0.35, { fontSize: 15 });
  s.addNotes("Pirmiausia sutvarkėme duomenų paruošimą. Eilutės su neteisingu GPS paliekamos, nes jų IMU dalis normali, o langai nebejungia dviejų sesijų. Šie pakeitimai AUROC beveik nekeitė. Svarbiausia, kad slenkstis imamas iš validacijos sesijų, kurių modelis nematė: tada aliarmą sukelia trečdalis, o ne beveik pusė langų. Apačioje du kiti žingsniai, apie juos kitose skaidrėse.");
}

// ================================================================= 10. features and window length
{
  const s = content("GRU autoenkoderio tobulinimas", "Papildomi požymiai ir lango ilgis nepadėjo");
  const p = img(s, FIG("fig_features.png"), LEFT, 1.3, WIDTH, "Požymių rinkinių AUROC pusėse A ir B; lango ilgio AUROC ir pasiekiamų žymų skaičius", "Požymių grafikas");
  txt(s, "Su |a| ir |B| AUROC pusėje A pakilo nuo 0,805 iki 0,811, bet pusėje B nukrito nuo 0,848 iki 0,827. L = 6–10 davė 0,813–0,819, L = 5 tik 0,805. Pasirinktas L = 9: pasiekia 36 žymas, L = 5 visas 39.",
    { x: LEFT, y: p.bottom + 0.2, w: WIDTH, h: 0.8, fontSize: 16, color: C.text2, objectName: "Paaiškinimas" });
  s.addNotes("Bandėme orientacijai nejautrius modulius, pasisukimo kampą ir pokyčius tarp eilučių. Nė vienas nepadėjo. |a| ir |B| pusėje A atrodė geriau, bet pusėje B aiškiai blogiau, todėl antra pusė ir reikalinga. Trumpesnis langas pasiekia daugiau žymų, bet jas prasčiau rikiuoja.");
}

// ================================================================= 11. denoising
{
  const s = content("GRU autoenkoderio tobulinimas", "Gauso triukšmas");
  const p = img(s, FIG("fig_sigma.png"), LEFT, 1.3, 5.4, "Eilučių AUROC pagal triukšmo standartinį nuokrypį su sklaidos juosta ir pusėmis A, B", "Triukšmo grafikas", true);
  const x = p.right + 0.5, w = RIGHT - x;
  txt(s, "0,843 ± 0,006", { x, y: 1.45, w, h: 0.8, fontFace: "Cambria", fontSize: 40, bold: true, color: TEAL, valign: "middle", objectName: "DAE skaičius" });
  txt(s, "DAE σ = 0,5, 6 IMU, L = 9 (pusėje B 0,868). Tas pats modelis be triukšmo gavo 0,827.", { x, y: 2.35, w, h: 0.85, fontSize: 17, objectName: "DAE tekstas" });
  txt(s, "Prie įvesties pridedamas Gauso triukšmas, o atkurti reikia švarų langą. Nuo σ = 0,5 AUROC nebekyla, sklaida mažėja nuo 0,008 iki 0,002.", { x, y: 3.5, w, h: 1.2, fontSize: 16, objectName: "Kaip veikia" });
  txt(s, "Šį modelį pasirinkome jau matę pusę B. Pagal pusę A būtų rinktas DAE su |a|, |B| (0,828, o šio modelio 0,824), bet skirtumas mažesnis už sklaidą, todėl rekomenduojame paprastesnį.", { x, y: 5.15, w, h: 1.4, fontSize: 14, color: GREY, objectName: "Pastaba" });
  s.addNotes("Triukšmą šalinantis autoenkoderis yra vienintelis aiškus laimėjimas. Mokant prie įvesties pridedamas triukšmas, o atkurti reikia švarų langą, todėl modelis nebeišmoksta tiesiog kopijuoti. Grafike pavyzdys su |a| ir |B|: nauda auga iki sigma 0,5 ir toliau nebekyla. Dvikryptis DAE gavo 0,838, t. y. nepadėjo. Sąžiningai: paprastesnį 6 stulpelių modelį pasirinkome jau matę pusės B rezultatą.");
}

// ================================================================= 12. false alarms
pres.addSection({ title: "Klaidingi aliarmai ir atviri klausimai" });
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Klaidingi aliarmai");
  const p = img(s, FIG("fig_alarms.png"), LEFT, 1.3, 5.25, "Aptiktų žymų ir klaidingų aliarmų skaičius kiekvienai aliarmo taisyklei", "Aliarmų grafikas", true);
  const x = p.right + 0.45, w = RIGHT - x;
  txt(s, "Modelis tas pats, keičiasi tik taisyklė, kaip klaida tampa aliarmu. Su neapdorota MSE (a) FP 12.", { x, y: 1.45, w, h: 0.85, fontSize: 16, objectName: "Įvadas" });
  const cw = (w - 0.3) / 2;
  [["3 modelių vidurkis + b", "TP 36", "FP 10", TEAL], ["griežčiau: 3 modelių vidurkis + f", "TP 32", "FP 6", C.text1]].forEach(([h, tp, fp, col], i) => {
    const cx = x + i * (cw + 0.3);
    txt(s, h, { x: cx, y: 2.5, w: cw, h: 0.55, fontSize: 13, color: GREY, objectName: `Darbo taškas ${i + 1} antraštė` });
    txt(s, [run(tp, { breakLine: true }), run(fp)], { x: cx, y: 3.1, w: cw, h: 1.15, fontFace: "Cambria", fontSize: 28, bold: true, color: col, objectName: `Darbo taškas ${i + 1} skaičiai` });
  });
  s.addShape(pres.shapes.LINE, { x: x + cw + 0.15, y: 2.55, w: 0, h: 1.65, line: { color: C.accent3, width: 0.75 }, objectName: "Skirtukas" });
  txt(s, [run("Santykis su sesijos lygiu (c) ir GBM prognozė (g) ", {}), run("nepadėjo", { color: ORANGE, bold: true }), run(": anomalijos eina serijomis tose pačiose sesijose, todėl ankstesnis sesijos lygis paslepia kitą anomaliją.")],
    { x, y: 4.5, w, h: 1.2, fontSize: 15, objectName: "Nesėkmė" });
  caption(s, "Slenkstis q95 validacijos balų. Mediana glodina balą: AUROC nuo 0,843 iki 0,827. Taisyklės d–f sugalvotos pamačius, kad c nepasiteisino.", x, 5.85, w, 0.9);
  s.addNotes("Modelis tas pats, keičiasi tik tai, kaip klaida tampa aliarmu. Trijų paskutinių langų mediana ir trijų modelių vidurkis numuša pavienius šuolius ir FP sumažėja nuo 12 iki 10, neprarandant žymų. Griežtesnė taisyklė palieka 6 FP, bet praranda keturias žymas. Adaptyvus slenkstis ir GBM prognozė nepasiteisino, nes anomalijos teste eina viena po kitos.");
}

// ================================================================= 13. other scores
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Kiti balai rikiuoja ne geriau už MSE");
  const p = img(s, FIG("fig_scores.png"), LEFT, 1.3, 5.4, "Eilučių AUROC kitiems anomalijos balams ir detektoriams be neuroninio tinklo", "Balų grafikas", true);
  // note placed in the empty lower right corner of the plot, next to the latent-vector rows
  txt(s, "latentinio vektoriaus detektoriai šiam tikslui netinka", { x: p.x + 0.66 * p.w, y: p.y + 0.735 * p.h, w: 0.31 * p.w, h: 0.7, fontSize: 13, italic: true, color: ORANGE, objectName: "Užrašas ant grafiko" });
  const x = p.right + 0.6, w = RIGHT - x;
  txt(s, "Isolation Forest su lango statistiniais rodikliais, be jokio neuroninio tinklo, gauna 0,812, beveik kaip bazinis GRU-AE (0,817).", { x, y: 1.9, w, h: 1.9, fontSize: 20, objectName: "Isolation Forest" });
  txt(s, "Mahalanobio atstumas (0,833) ir EWMA (0,837) rikiuoja kiek prasčiau nei paprasta MSE.", { x, y: 4.2, w, h: 1.0, fontSize: 15, color: GREY, objectName: "Mahalanobis" });
  s.addNotes("Tuos pačius apmokytus modelius vertinome kitais balais. Mahalanobio atstumas ir glodinta klaida rikiuoja šiek tiek prasčiau nei paprasta MSE; EWMA, kaip ir mediana, FP sumažina iki 10,7. Latentinio vektoriaus detektoriai silpni: Isolation Forest 0,747, vienos klasės SVM 0,685, ECOD 0,642. Svarbu palyginimui: Isolation Forest su paprastais lango statistiniais rodikliais beveik prilygsta baziniam GRU autoenkoderiui, aiškiai jį lenkia tik triukšmą šalinantis variantas.");
}

// ================================================================= 14. session starts
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Trys žymos sesijų pradžioje");
  txt(s, [
    run("3 žymos yra pirmose 6–8 sesijos eilutėse, todėl 9 eilučių langas sesijos viduje jų nepasiekia.", { breakLine: true, fontSize: 17 }),
    run("Bandėme antrą DAE su L = 6 tik toms eilutėms, kurios dar neturi 9 eilučių lango. Daugiau žymų pasiekiama, bet TP nepadaugėja.", { breakLine: true, fontSize: 17 }),
    run("Priežastis: normalių validacijos sesijų pradžiose slenkstį viršija apie ketvirtadalis eilučių.", { fontSize: 17, color: ORANGE }),
  ], { x: LEFT, y: 1.6, w: 4.6, h: 4.8, paraSpaceAfter: 16, objectName: "Pradžių tekstas" });
  img(s, FIG("fig_starts.png"), 5.6, 1.4, RIGHT - 5.6, "Pasiekiamų žymų, TP ir FP skaičius su papildomu L = 6 modeliu sesijų pradžiose", "Pradžių grafikas");
  s.addNotes("Trys žymos yra pačioje sesijos pradžioje, todėl jų nepasiekia joks 9 eilučių langas. Pridėjome trumpesnio lango modelį tik toms eilutėms. Visas 39 žymas pasiekti galima, bet normalių sesijų pradžios irgi atrodo neįprastai, nes dėžė ką tik paimta. Su bendru slenksčiu prarandame kitas žymas, su atskiru nieko naujo nerandame.");
}

// ================================================================= 15. sessions 11 and 12
{
  const s = content("Klaidingi aliarmai ir atviri klausimai", "Dėžė judėjo, bet žymų nėra");
  const p = img(s, FIG("fig_sessions_1112.png"), 0, 1.25, 13.33, "Pagreičio modulis testo sesijose 11, 12 ir 18 bei eilučių su |a| > 10,5 skaičius kiekvienoje testo sesijoje", "Sesijų grafikas");
  txt(s, "Iš 10 likusių klaidingų aliarmų (3 modelių vidurkis + b) 5 yra sesijoje 11, 3 sesijoje 12. Klaida čia viršija slenkstį 49 ir 22 eilutėse, kaip sesijose su žymomis.",
    { x: LEFT, y: p.bottom + 0.1, w: 11.4, h: 0.6, fontSize: 16, color: C.text2, objectName: "Paaiškinimas" });
  s.addNotes("Kairėje ir viduryje dvi testo sesijos be žymų, dešinėje sesija su aštuoniomis žymomis. Sesijose 11 ir 12 pagreičio modulis kelis kartus pakyla virš 10,5, ko kitos sesijos be žymų beveik neturi. Modelis į jas reaguoja taip pat, kaip į pažymėtas anomalijas. Prie šių sesijų grįšime pabaigoje.");
}

// ================================================================= 16. synthetic anomalies
pres.addSection({ title: "Sintetinės anomalijos" });
{
  const s = content("Sintetinės anomalijos", "Sintetinės anomalijos atpažįstamos, tikros ne");
  const x = LEFT, w = 5.0;
  txt(s, "0,965–0,993", { x, y: 1.4, w, h: 0.7, fontFace: "Cambria", fontSize: 36, bold: true, color: TEAL, valign: "middle", objectName: "Sintetinis AUROC" });
  txt(s, "AUROC naujiems įterptiems įvykiams validacijos sesijose", { x, y: 2.15, w, h: 0.4, fontSize: 15, objectName: "Sintetinis tekstas" });
  txt(s, "0,615–0,748", { x, y: 2.85, w, h: 0.7, fontFace: "Cambria", fontSize: 36, bold: true, color: ORANGE, valign: "middle", objectName: "Tikras AUROC" });
  txt(s, "eilučių AUROC su tikromis žymomis (DAE 0,843)", { x, y: 3.6, w, h: 0.4, fontSize: 15, objectName: "Tikras tekstas" });
  txt(s, "Į normalų mokymo langą įterpiamas apvertimas (30 %, 3D rotacija 45–180°), purtymas (30 %, 1–3 eilutės, 1–5 m/s²) arba abu (40 %), o klasifikatorius mokosi įterptus langus atskirti. Tikrose žymose vyrauja pasisukimai: ties 34 iš 36 pasiekiamų žymų dėžė pasisuka daugiau nei 20°. Vien purtymo įterpimas: MLP 0,550.",
    { x, y: 4.45, w, h: 2.3, fontSize: 15, color: GREY, objectName: "Mokymo aprašas" });
  img(s, FIG("fig_synth.png"), 5.95, 1.45, RIGHT - 5.95, "Sintetinis AUROC ir eilučių AUROC su tikromis žymomis kiekvienam klasifikatoriui", "Sintetinių grafikas");
  s.addNotes("Kitas kelias: į normalius langus fiziškai įterpiame dirbtinius apvertimus ir purtymus ir mokome klasifikatorių juos atskirti. Sintetinius įvykius naujose sesijose visi klasifikatoriai atpažįsta beveik be klaidų, bet su tikromis žymomis gauna tik 0,615–0,748, mažiau nei DAE. Tikrose žymose vyrauja pasisukimai, o vien purtymas beveik nieko neduoda.");
}

// ================================================================= 17. injection variants
{
  const s = content("Sintetinės anomalijos", "Įterpimo pakeitimai daugiausia sumažino sklaidą");
  const p = img(s, FIG("fig_variants.png"), LEFT, 1.8, 9.3, "MLP AUROC pokytis pusėje A kiekvienam įterpimo pakeitimui ir kiekvieno paleidimo AUROC su baziniu įterpimu ir pakeitimų deriniu", "Pakeitimų grafikas");
  const x = p.right + 0.35, w = RIGHT - x;
  txt(s, "Pakeitimai atrinkti pagal pusę A ir sujungti. Sklaida tarp paleidimų sumažėjo nuo 0,067 iki 0,012.", { x, y: 1.95, w, h: 1.8, fontSize: 16, objectName: "Sklaida" });
  txt(s, "Vidurkis pakilo nuo 0,748 iki 0,787, bet tai lėmė vienas nepavykęs bazinis paleidimas (0,672).", { x, y: 3.95, w, h: 1.6, fontSize: 14, color: GREY, objectName: "Vidurkis" });
  txt(s, [run("3 MLP vidurkis: "), run("0,799", { bold: true }), run(" (pusėje B 0,816).")], { x: LEFT, y: p.bottom + 0.4, w: 9.3, h: 0.5, fontSize: 20, objectName: "MLP vidurkis" });
  s.addNotes("Ištyrėme dešimt įterpimo pakeitimų. Pagal pusę A atrinkome penkis ir sujungėme. Derinys daugiausia sumažino priklausomybę nuo pradinės reikšmės. Vidurkio prieaugis atrodo didelis, bet jį lėmė vienas nepavykęs bazinis paleidimas; kiti du baziniai paleidimai beveik tokie pat kaip derinys.");
}

// ================================================================= 18. overall comparison
pres.addSection({ title: "Palyginimas ir išvados" });
{
  const s = content("Palyginimas ir išvados", "Visi metodai vienoje skalėje");
  const p = img(s, FIG("fig_overall.png"), LEFT, 1.3, WIDTH, "Pagrindinių metodų eilučių AUROC tose pačiose 1210 testo eilučių", "Palyginimo grafikas");
  // note placed in the empty lower right part of the plot
  txt(s, [run("DAE (0,843) ", { bold: true, color: TEAL }), run("lenkia Isolation Forest su lango rodikliais (0,812) ir 3 MLP vidurkį iš sintetinių anomalijų (0,799).")],
    { x: p.x + 0.725 * p.w, y: p.y + 0.575 * p.h, w: 0.25 * p.w, h: 1.0, fontSize: 14, fill: { color: "F6F6F6" }, objectName: "Užrašas ant grafiko" });
  caption(s, "GRU autoenkoderių ir Isolation Forest standartinis nuokrypis tarp paleidimų 0,002–0,007, todėl apie 0,01 skirtumai yra ties patikimumo riba.", LEFT, p.bottom + 0.2, WIDTH, 0.4, { fontSize: 15 });
  s.addNotes("Visi metodai toje pačioje skalėje ir tose pačiose eilutėse. Geriausias yra triukšmą šalinantis GRU autoenkoderis. Mediana ir vidurkis kiek sumažina AUROC, bet mažina klaidingus aliarmus. Klasikinis Isolation Forest yra stiprus palyginimo taškas. Klasifikatoriai iš sintetinių anomalijų atsilieka.");
}

// ================================================================= 19. conclusions
{
  const s = content("Palyginimas ir išvados", "Kas padėjo ir kas ne");
  txt(s, "Straipsnis atkartotas (F1 0,700, straipsnyje 0,693), bet jo įvykių F1 modelių nesurikiuoja: aliarmas visiems langams gauna 0,947. Todėl lyginome eilučių AUROC.",
    { x: LEFT, y: 1.35, w: 11.6, h: 0.85, fontSize: 18, objectName: "Įžanga" });
  const cw = 5.6, cx2 = LEFT + cw + 0.9, cy = 2.65;
  txt(s, "Padėjo", { x: LEFT, y: cy, w: cw, h: 0.5, fontSize: 24, bold: true, fontFace: "Cambria", color: TEAL, objectName: "Padėjo antraštė" });
  txt(s, bullets([
    "Gauso triukšmas mokymo metu: AUROC nuo 0,827 iki 0,843 (bazinis 0,817).",
    "Slenkstis iš validacijos sesijų: aliarmą sukelia 32 %, o ne 42 % langų.",
    "3 modelių vidurkis ir 3 langų mediana: FP nuo 12 iki 10, TP lieka 36.",
  ]), { x: LEFT, y: cy + 0.65, w: cw, h: 2.9, fontSize: 17, objectName: "Padėjo sąrašas" });
  s.addShape(pres.shapes.LINE, { x: LEFT + cw + 0.45, y: cy + 0.1, w: 0, h: 2.9, line: { color: C.accent3, width: 0.75 }, objectName: "Skirtukas" });
  txt(s, "Nepadėjo", { x: cx2, y: cy, w: cw, h: 0.5, fontSize: 24, bold: true, fontFace: "Cambria", color: ORANGE, objectName: "Nepadėjo antraštė" });
  txt(s, bullets([
    "Šeši dėmesio variantai ir dvikryptis koduotojas: skirtumai mažesni už sklaidą.",
    "Sintetinės anomalijos: 3 MLP vidurkis 0,799.",
  ]), { x: cx2, y: cy + 0.65, w: cw, h: 2.0, fontSize: 17, objectName: "Nepadėjo sąrašas" });
  caption(s, "39 žymos ir vienas testo failas, todėl apie 0,01 skirtumai yra ties patikimumo riba.", LEFT, 6.45, WIDTH, 0.35, { fontSize: 14 });
  s.addNotes("Apibendrinant. Atkartojome straipsnį, bet jo metrika modelių nesurikiuoja, todėl perėjome prie AUROC. Architektūros keitimas nepadėjo, padėjo mokymo pakeitimai: slenkstis iš validacijos ir triukšmas. Paprastas glodinimas sumažina klaidingus aliarmus. Sintetinės anomalijos šiems duomenims neperkeliamos. Dvi sąžiningumo pastabos: 6 stulpelių DAE pasirinktas jau žinant pusės B rezultatą, o aliarmų taisyklės d–f sugalvotos pamačius, kad c nepasiteisino.");
}

// ================================================================= 20. the open question
{
  const s = pres.addSlide({ masterName: "STATEMENT", sectionTitle: "Palyginimas ir išvados" });
  s.addText("Ar sesijose 11 ir 12 buvo nepažymėti įvykiai?", { placeholder: "title" });
  txt(s, "Ten yra 8 iš 10 likusių klaidingų aliarmų, ir dėžė ten aiškiai judėjo. Iš duomenų to nustatyti negalime, todėl klausiame duomenų autorių. Jei taip, dauguma likusių aliarmų nėra klaidingi.",
    { x: LEFT, y: 3.95, w: 11.2, h: 1.3, fontSize: 20, color: C.text2, objectName: "Klausimo paaiškinimas" });
  caption(s, "Rekomenduojamas modelis: DAE σ = 0,5, 6 IMU, L = 9, su 3 modelių vidurkiu ir 3 langų mediana (TP 36, FP 10).", LEFT, 6.3, WIDTH, 0.4, { fontSize: 15 });
  s.addNotes("Baigiame vienu klausimu, į kurį patys atsakyti negalime. Aštuoni iš dešimties likusių klaidingų aliarmų yra dviejose testo sesijose, kuriose dėžė aiškiai judėjo, bet žymų nėra. Jei ten buvo nepažymėti purtymai, mūsų modelis juos rado. Tai klausimas duomenų autoriams. Ačiū, laukiame klausimų.");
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
  save presentation "final.pptx" in POSIX file "${pdf}" as save as PDF
  close presentation "final.pptx" saving no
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
