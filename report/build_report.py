"""Build report/ataskaita.docx and report/ataskaita.pdf from the KTU template and the experiment CSVs.

    uv run --no-project --with pandas --with matplotlib python report/build_report.py

Steps: title page (title_page.py), body from content.py written with the template's own styles
(H2, Heading1, Heading2, ListParagraph, TableGrid), the summary figure drawn from the CSVs, then
Microsoft Word (AppleScript) refreshes the table of contents, saves the .docx and exports the PDF.
The template itself is never modified.
"""

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402
from title_page import title_page_parts  # noqa: E402

ROOT = HERE.parent
TEMPLATE = ROOT / "sablonas_ktu.docx"
FIG = HERE / "figures"
OUT_DOCX = HERE / "ataskaita.docx"
OUT_PDF = HERE / "ataskaita.pdf"
WORD_DIR = Path.home() / "Library/Containers/com.microsoft.Word/Data/report_build"

EMU_PER_CM = 360000
CAPTION_SZ = 22  # 11 pt
TABLE_SZ = 20  # 10 pt
LIST_NUM = {"tasks": 201, "conclusions": 202, "refs": 203}
CAP_RPR = f'<w:sz w:val="{CAPTION_SZ}"/>'


# ---------------------------------------------------------------- figures
def parse_ts(s: str):
    """The files mix 'YYYY-MM-DD hh:mm:ss', 'DD-MM-YY hh:mm' and '20DD-03-21 hh:mm:ss' (= DD March 2021);
    same rule as improved_gru.ipynb."""
    import pandas as pd

    s = s.strip()
    if m := re.fullmatch(r"(\d\d)-(\d\d)-(\d\d) (\d{1,2}:\d\d(?::\d\d)?)", s):
        return pd.Timestamp(f"20{m[3]}-{m[2]}-{m[1]} {m[4]}")
    if m := re.fullmatch(r"20(\d\d)-03-21 (.*)", s):
        return pd.Timestamp(f"2021-03-{m[1]} {m[2]}")
    return pd.Timestamp(s)


def fig_anomaly() -> None:
    """Same view as slides/fig_anomaly.png (test data 2021-01-21 15:00-15:20 with the labels), drawn smaller
    so that the fonts stay readable at report width."""
    import pandas as pd
    from matplotlib.dates import DateFormatter

    test = pd.read_csv(ROOT / "original" / "test.csv")
    test["t"] = test.timestamp.map(parse_ts)
    anom = pd.Series([parse_ts(x) for x in open(ROOT / "original" / "anomalies.timestamps") if x.strip()])
    w = test[(test.t >= "2021-01-21 15:00") & (test.t <= "2021-01-21 15:20")]
    lab = anom[(anom >= w.t.min()) & (anom <= w.t.max())]
    with plt.rc_context({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                         "grid.color": "#E5E7EB", "grid.linewidth": 0.6}):
        fig, ax = plt.subplots(2, 1, figsize=(4.4, 2.9), sharex=True)
        cols = {"x": "#374151", "y": "#9CA3AF", "z": "#1B998B"}
        for axis, c in cols.items():
            ax[0].plot(w.t, w[f"ACC_{axis}_RMS"], color=c, lw=1.2, label=f"{axis} ašis")
            ax[1].plot(w.t, w[f"MAG_{axis}_RMS"], color=c, lw=1.2)
        for x in ax:
            for t_ in lab:
                x.axvline(t_, color="#E4572E", lw=1.1)
        ax[0].set_ylabel("pagreitis\n(m/s²)")
        ax[1].set_ylabel("magn. laukas\n(µT)")
        h_, l_ = ax[0].get_legend_handles_labels()
        fig.legend(h_, l_, ncol=3, loc="upper center", frameon=False)
        ax[1].xaxis.set_major_formatter(DateFormatter("%H:%M"))
        ax[1].set_xlabel("laikas, 2021-01-21")
        fig.tight_layout(rect=(0, 0, 1, 0.93))
        fig.savefig(FIG / "fig_anomaly.png", dpi=300)
        plt.close(fig)


def make_figures() -> None:
    FIG.mkdir(exist_ok=True)
    fig_anomaly()

    colors = {"ae": "#1b9e77", "classic": "#6b7280", "syn": "#d95f02"}
    names = {"ae": "autoenkoderiai", "classic": "be neuroninio tinklo", "syn": "sintetinės anomalijos"}
    rows = sorted(C.FIG2, key=lambda r: r[2])
    plt.rcParams.update({"font.size": 9})
    fig, ax = plt.subplots(figsize=(15.0 / 2.54, 5.8 / 2.54))
    for i, (label, fam, m, s) in enumerate(rows):
        ax.errorbar(m, i, xerr=s if s is not None else None, fmt="o", color=colors[fam], ms=5, capsize=3, lw=1.2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("eilučių AUROC")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.2f}".replace(".", ",")))
    ax.grid(axis="x", color="#e5e7eb", lw=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", ls="", color=colors[k], label=names[k]) for k in colors]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "fig_auroc.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- inline text
def cite(m: re.Match) -> str:
    keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
    return "[" + ", ".join(str(n) for n in sorted(C.NUM[k] for k in keys)) + "]"


_HY = "\x00"


def wt(text: str) -> str:
    """<w:t> content for one run. A number and its unit (%, min, s, ms, m/s²) are joined by a non-breaking
    space, and ISO dates get Word non-breaking hyphens, so neither is split across lines."""
    text = re.sub(r"(\d) (%|min|ms|s|m/s²)(?=$|[\s,.;:)])", "\\1\u00a0\\2", text)
    text = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: _HY.join(m.groups()), text)
    parts = [f'<w:t xml:space="preserve">{escape(p)}</w:t>' for p in text.split(_HY)]
    return "<w:noBreakHyphen/>".join(parts)


def runs(text: str, rpr: str = "") -> str:
    """Text with *italic* markup and [@key] citations as Word runs."""
    text = re.sub(r"\[(@[^\]]+)\]", cite, text)
    out = []
    for i, part in enumerate(re.split(r"\*", text)):
        if not part:
            continue
        r = rpr + ("<w:i/>" if i % 2 else "")
        out.append(f'<w:r>{f"<w:rPr>{r}</w:rPr>" if r else ""}{wt(part)}</w:r>')
    return "".join(out)


def par(text: str, ppr: str = "", rpr: str = "") -> str:
    return f'<w:p>{f"<w:pPr>{ppr}</w:pPr>" if ppr else ""}{runs(text, rpr)}</w:p>'


def spacer() -> str:
    return '<w:p><w:pPr><w:spacing w:line="240" w:lineRule="auto"/><w:rPr><w:sz w:val="12"/></w:rPr></w:pPr></w:p>'


# ---------------------------------------------------------------- blocks
class Counter:
    table = 0
    fig = 0
    rel = 0


def heading(kind: str, text: str) -> str:
    if kind == "h0":  # unnumbered (Įvadas, Išvados, Literatūra): the template's H2 style
        return f'<w:p><w:pPr><w:pStyle w:val="H2"/></w:pPr>{runs(text)}</w:p>'
    if kind == "h1":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>{runs(text)}</w:p>'
    # number at the same indent as the unnumbered headings, title after a tab stop wide enough for "3.1."
    return f'<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:ind w:left="1077" w:hanging="567"/></w:pPr>{runs(text)}</w:p>'


def numbered_list(items: list[str], num_id: int) -> str:
    ppr = (f'<w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'
           '<w:ind w:left="851" w:hanging="341"/>')
    return "".join(par(t, ppr) for t in items)


def cell(text: str | None, width: int, align: str, bold: bool = False, span: int = 1, shade: bool = False,
         keep: bool = True) -> str:
    jc = {"l": "left", "c": "center", "r": "right"}[align]
    tcpr = f'<w:tcW w:w="{width}" w:type="dxa"/>'
    if span > 1:
        tcpr += f'<w:gridSpan w:val="{span}"/>'
    if shade:
        tcpr += '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
    tcpr += '<w:vAlign w:val="center"/>'
    ppr = (("<w:keepNext/>" if keep else "") + '<w:spacing w:before="20" w:after="20" w:line="240" '
           f'w:lineRule="auto"/><w:ind w:firstLine="0"/><w:jc w:val="{jc}"/>')
    rpr = ("<w:b/>" if bold else "") + f'<w:sz w:val="{TABLE_SZ}"/><w:szCs w:val="{TABLE_SZ}"/>'
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{par(text or '', ppr, rpr)}</w:tc>"


def table(t: dict) -> str:
    Counter.table += 1
    cap_ppr = ('<w:keepNext/><w:keepLines/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>'
               '<w:ind w:firstLine="0"/><w:jc w:val="left"/>')
    cap = (f"<w:p><w:pPr>{cap_ppr}</w:pPr>"
           f'<w:r><w:rPr><w:b/><w:sz w:val="{CAPTION_SZ}"/></w:rPr><w:t xml:space="preserve">{Counter.table} lentelė. </w:t></w:r>'
           f'{runs(t["caption"], CAP_RPR)}</w:p>')
    widths, align = t["widths"], t["align"]
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    tblpr = ('<w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
             '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
             'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>')
    head = ('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>'
            + "".join(cell(h, w, "l" if i == 0 else "c", bold=True, shade=True)
                      for i, (h, w) in enumerate(zip(t["header"], widths))) + "</w:tr>")
    body = []
    for i, row in enumerate(t["rows"]):
        keep = i < len(t["rows"]) - 1  # the table stays on one page
        if len(row) == 2 and row[1] is None:  # group label spanning the whole row
            body.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>'
                        + cell(row[0], sum(widths), "l", bold=True, span=len(widths)) + "</w:tr>")
            continue
        body.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>'
                    + "".join(cell(v, w, al, keep=keep) for v, w, al in zip(row, widths, align)) + "</w:tr>")
    tbl = f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid>{head}{''.join(body)}</w:tbl>"
    return cap + tbl + spacer()


def figure(path: str, width_cm: float, caption: str, rels: list[tuple[str, str]]) -> str:
    from PIL import Image

    Counter.fig += 1
    Counter.rel += 1
    rid = f"rIdRep{Counter.rel}"
    target = f"media/report_{path}"
    rels.append((rid, target))
    with Image.open(FIG / path) as im:
        w_px, h_px = im.size
    cx = int(width_cm * EMU_PER_CM)
    cy = int(cx * h_px / w_px)
    pid = 100 + Counter.fig
    drawing = (
        f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{pid}" name="Paveikslas {Counter.fig}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{pid}" name="{path}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
        "</wp:inline></w:drawing>"
    )
    img = ('<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:line="240" w:lineRule="auto"/>'
           f'<w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr><w:r>{drawing}</w:r></w:p>')
    cap_ppr = ('<w:keepLines/><w:spacing w:before="60" w:after="120" w:line="240" w:lineRule="auto"/>'
               '<w:ind w:firstLine="0"/><w:jc w:val="center"/>')
    cap = (f"<w:p><w:pPr>{cap_ppr}</w:pPr>"
           f'<w:r><w:rPr><w:b/><w:sz w:val="{CAPTION_SZ}"/></w:rPr><w:t xml:space="preserve">{Counter.fig} pav. </w:t></w:r>'
           f'{runs(caption, CAP_RPR)}</w:p>')
    return img + cap


def references() -> str:
    """Alphabetical, numbered (the template's decimal list, restarted at 1), authors in bold, source in italics."""
    ppr = (f'<w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{LIST_NUM['refs']}"/></w:numPr>'
           '<w:spacing w:after="60"/><w:ind w:left="426"/><w:jc w:val="left"/><w:rPr><w:sz w:val="22"/></w:rPr>')
    out = []
    for k in C.ORDER:
        _, authors, year, title, source, tail = C.REFS[k]
        sz = '<w:sz w:val="22"/>'
        r = (f'<w:r><w:rPr><w:b/>{sz}</w:rPr>{wt(authors)}</w:r>'
             f'<w:r><w:rPr>{sz}</w:rPr>{wt(f" ({year}). {title}")}</w:r>'
             f'<w:r><w:rPr><w:i/>{sz}</w:rPr>{wt(source)}</w:r>'
             f'<w:r><w:rPr>{sz}</w:rPr>{wt(tail)}</w:r>')
        out.append(f"<w:p><w:pPr>{ppr}</w:pPr>{r}</w:p>")
    return "".join(out)


def body_xml(rels: list) -> str:
    out, lists = [], iter(["tasks", "conclusions"])
    for block in C.BODY:
        kind = block[0]
        if kind in ("h0", "h1", "h2"):
            out.append(heading(kind, block[1]))
        elif kind == "p":
            out.append(par(block[1]))
        elif kind == "list":
            out.append(numbered_list(block[1], LIST_NUM[next(lists)]))
        elif kind == "table":
            out.append(table(block[1]))
        elif kind == "fig":
            out.append(figure(block[1], block[2], block[3], rels))
        elif kind == "refs":
            out.append(references())
    return "".join(out)


# ---------------------------------------------------------------- assembly
TOC_FIELD = (
    '<w:p><w:pPr><w:pStyle w:val="TOC1"/></w:pPr>'
    '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
    '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
    '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
    '<w:r><w:t>Turinys atnaujinamas Word programoje.</w:t></w:r>'
    '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
)


def build_document_xml(doc: str, rels: list) -> str:
    # table of contents: keep the "Turinys" title paragraph, replace the cached entries with a fresh field
    m = re.search(r"(<w:sdtContent>)(<w:p .*?</w:p>)(.*?)(</w:sdtContent>)", doc, re.S)
    assert m and "Turinys" in m.group(2)
    doc = doc[: m.start(3)] + TOC_FIELD + doc[m.end(3):]
    # body: everything from the template's first body paragraph ("PROJEKTO TIKSLAS") up to sectPr
    start = doc.index('<w:p w14:paraId="103ED2B1"')
    end = doc.rindex("<w:sectPr")
    return doc[:start] + body_xml(rels) + doc[end:]


def add_numbering(xml: str) -> str:
    """Two new list instances (tasks, conclusions) of the template's decimal list, each restarting at 1."""
    nums = "".join(
        f'<w:num w:numId="{n}"><w:abstractNumId w:val="4"/><w:lvlOverride w:ilvl="0">'
        '<w:startOverride w:val="1"/></w:lvlOverride></w:num>' for n in LIST_NUM.values()
    )
    return xml.replace("</w:numbering>", nums + "</w:numbering>")


def add_rels(xml: str, rels: list) -> str:
    new = "".join(
        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        f'Target="{t}"/>' for rid, t in rels
    )
    return xml.replace("</Relationships>", new + "</Relationships>")


def write_docx(path: Path) -> None:
    parts = title_page_parts(str(TEMPLATE))
    rels: list = []
    doc = build_document_xml(parts["word/document.xml"].decode("utf8"), rels)
    with zipfile.ZipFile(TEMPLATE) as zin, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "word/document.xml":
                data = doc.encode("utf8")
            elif info.filename in parts:
                data = parts[info.filename]
            elif info.filename == "word/numbering.xml":
                data = add_numbering(data.decode("utf8")).encode("utf8")
            elif info.filename == "word/_rels/document.xml.rels":
                data = add_rels(data.decode("utf8"), rels).encode("utf8")
            zout.writestr(info, data, compress_type=info.compress_type)
        for _, target in rels:
            zout.write(FIG / target.removeprefix("media/report_"), "word/" + target)


def word_finish(src: Path) -> None:
    """Word refreshes the table of contents, saves the .docx and exports the PDF."""
    WORD_DIR.mkdir(parents=True, exist_ok=True)
    d, p = WORD_DIR / "ataskaita.docx", WORD_DIR / "ataskaita.pdf"
    shutil.copy(src, d)
    p.unlink(missing_ok=True)
    script = f'''
    tell application "Microsoft Word"
      set theDoc to open file name "{d}"
      delay 1
      update (table of contents 1 of theDoc)
      save theDoc
      save as theDoc file name "{p}" file format format PDF
      close theDoc saving no
    end tell'''
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
    shutil.copy(d, OUT_DOCX)
    shutil.copy(p, OUT_PDF)


if __name__ == "__main__":
    make_figures()
    raw = HERE / "ataskaita_raw.docx"
    write_docx(raw)
    if "--no-word" not in sys.argv:
        word_finish(raw)
        raw.unlink()
        print("written", OUT_DOCX, OUT_PDF)
    else:
        print("written", raw)
