"""Title-page edits on the KTU template (sablonas_ktu.docx).

Only text inside existing runs changes, plus <w:titlePg/> so the footer (underline and page
number) is not printed on the title page. Every other part of the .docx is copied byte for byte.
"""

import re
import zipfile

STUDENTS = ["Rytis Šlefendoras", "Klaudija Petrauskaitė", "Paulina Sabanskytė"]
GROUP = "MGDMI-3"
MODULE = "P170B132 Neuroninių tinklų metodai"
LECTURER = "doc. Paulius Palevičius"
YEAR_LAST_DIGIT = "6"  # "KAUNAS, 20" + "2" + this digit
KAUNAS_BEFORE = 646  # twips above "KAUNAS, 2026" (template: 3000); puts it at the template's height
DOC_TITLE = "Anomalijų aptikimas daiktų interneto jutiklių duomenyse"

# run properties of the "Atliko" paragraph, with the language switched to Lithuanian for the names
ATLIKO_RPR = (
    '<w:rPr><w:rFonts w:cs="Times New Roman"/><w:sz w:val="28"/><w:szCs w:val="28"/>'
    '<w:lang w:val="en-US"/></w:rPr>'
)
NAMES_RPR = ATLIKO_RPR.replace('w:val="en-US"', 'w:val="lt-LT"')


def _replace_once(xml: str, old: str, new: str) -> str:
    n = xml.count(old)
    if n != 1:
        raise ValueError(f"expected exactly one match, found {n}: {old[:80]}")
    return xml.replace(old, new)


def _paragraph(xml: str, para_id: str) -> str:
    m = re.search(rf'<w:p w14:paraId="{para_id}"[^>]*>.*?</w:p>', xml, re.S)
    if not m:
        raise ValueError(f"paragraph {para_id} not found")
    return m.group(0)


def _clone(par: str) -> str:
    """Copy of a paragraph without its Word paragraph ids (Word assigns new ones on save)."""
    return re.sub(r' w14:(paraId|textId)="[0-9A-F]+"', "", par, count=2)


def edit_document_xml(xml: str, kaunas_before: int = KAUNAS_BEFORE) -> str:
    # 1. big centered name line: one paragraph per student, cloned from the template's name paragraph
    #    (separate paragraphs keep the same first-line indent on every name)
    name_par = _paragraph(xml, "56C147DD")
    first_run_end = name_par.index("</w:r>") + len("</w:r>")
    name_par_1 = name_par[:first_run_end] + "</w:p>"  # drop the trailing-space run
    pars = [name_par_1.replace("<w:t>Jonas Jonaitis</w:t>", f"<w:t>{s}</w:t>") for s in STUDENTS]
    xml = _replace_once(xml, name_par, pars[0] + "".join(_clone(p) for p in pars[1:]))
    # 2. module
    xml = _replace_once(xml, "<w:t>P160B128 Taikomoji daugiamatė analizė</w:t>", f"<w:t>{MODULE}</w:t>")
    # 3. "Atliko: MGDMI-0  gr. stud. Jonas Jonaitis" becomes "Atliko: MGDMI-3 gr. stud." and the
    #    names follow in cloned paragraphs with the same indent
    atliko = _paragraph(xml, "636B6543")
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", atliko, re.S).group(0)
    head = re.match(r"<w:p [^>]*>", atliko).group(0)
    new_atliko = atliko.replace(
        f'{ATLIKO_RPR}<w:t>0</w:t>', f'{ATLIKO_RPR}<w:t>{GROUP.split("-")[1]}</w:t>'
    ).replace(
        f'{ATLIKO_RPR}<w:t xml:space="preserve">  </w:t>', f'{ATLIKO_RPR}<w:t xml:space="preserve"> </w:t>'
    ).replace(
        '<w:t xml:space="preserve"> stud. Jonas Jonaitis</w:t>', '<w:t xml:space="preserve"> stud.</w:t>'
    )
    if new_atliko.count(GROUP.split("-")[1]) < 1 or "Jonaitis" in new_atliko or "  " in new_atliko:
        raise ValueError("Atliko paragraph not edited as expected")
    name_pars = "".join(
        _clone(f"{head}{ppr}<w:r>{NAMES_RPR}<w:t>{s}</w:t></w:r></w:p>") for s in STUDENTS
    )
    xml = _replace_once(xml, atliko, new_atliko + name_pars)
    # 4. lecturer
    xml = _replace_once(xml, "<w:t>: doc. Vytautas Janilionis</w:t>", f"<w:t>: {LECTURER}</w:t>")
    # 5. year: the last digit sits in its own run
    xml = _replace_once(
        xml,
        '<w:r w:rsidR="00F84800"><w:rPr><w:rFonts w:cs="Times New Roman"/><w:b/><w:szCs w:val="24"/></w:rPr><w:t>3</w:t></w:r>',
        '<w:r w:rsidR="00F84800"><w:rPr><w:rFonts w:cs="Times New Roman"/><w:b/><w:szCs w:val="24"/></w:rPr>'
        f"<w:t>{YEAR_LAST_DIGIT}</w:t></w:r>",
    )
    # 6. the five extra name lines push KAUNAS down; less space above it keeps it on page 1,
    #    at the same height as in the template
    xml = _replace_once(xml, '<w:spacing w:before="3000"/>', f'<w:spacing w:before="{kaunas_before}"/>')
    # 7. no footer on the title page (titlePg goes after cols and before docGrid in sectPr)
    xml = _replace_once(
        xml, '<w:cols w:space="1296"/><w:docGrid w:linePitch="360"/>',
        '<w:cols w:space="1296"/><w:titlePg/><w:docGrid w:linePitch="360"/>',
    )
    return xml


def edit_core_xml(xml: str) -> str:
    xml = _replace_once(xml, "<dc:title>Laboratorinis</dc:title>", f"<dc:title>{DOC_TITLE}</dc:title>")
    return _replace_once(xml, "<dc:creator>Janilionis Vytautas</dc:creator>",
                         f"<dc:creator>{', '.join(STUDENTS)}</dc:creator>")


def copy_docx(src: str, dst: str, replace: dict[str, bytes]) -> None:
    """Copy a .docx entry by entry (same order and compression), swapping the parts in `replace`."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = replace.get(info.filename, zin.read(info.filename))
            zout.writestr(info, data, compress_type=info.compress_type)


def title_page_parts(template: str, kaunas_before: int = KAUNAS_BEFORE) -> dict[str, bytes]:
    with zipfile.ZipFile(template) as z:
        doc = z.read("word/document.xml").decode("utf8")
        core = z.read("docProps/core.xml").decode("utf8")
    return {
        "word/document.xml": edit_document_xml(doc, kaunas_before).encode("utf8"),
        "docProps/core.xml": edit_core_xml(core).encode("utf8"),
    }


if __name__ == "__main__":
    import sys

    template, out = sys.argv[1], sys.argv[2]
    before = int(sys.argv[3]) if len(sys.argv) > 3 else KAUNAS_BEFORE
    copy_docx(template, out, title_page_parts(template, before))
    print("written", out)
