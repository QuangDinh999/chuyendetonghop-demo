import hashlib
import json
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

REF = Path(r"F:\Dowload\PROJECT_PROPOSAL.docx")
OUT = Path(r"F:\IT-HelpDeskManagement\.docx-work\project-proposal\template_inventory.json")


def length_in(value):
    return None if value is None else round(value.inches, 4)


def font_name(run):
    rpr = run._element.rPr
    if rpr is not None and rpr.rFonts is not None:
        return rpr.rFonts.get(qn("w:ascii")) or rpr.rFonts.get(qn("w:hAnsi"))
    return run.font.name


def para_record(p, idx, part):
    pf = p.paragraph_format
    return {
        "part": part,
        "index": idx,
        "style": p.style.name if p.style else None,
        "text": p.text,
        "alignment": str(p.alignment),
        "space_before_pt": None if pf.space_before is None else round(pf.space_before.pt, 2),
        "space_after_pt": None if pf.space_after is None else round(pf.space_after.pt, 2),
        "line_spacing": str(pf.line_spacing),
        "left_indent_in": length_in(pf.left_indent),
        "first_line_indent_in": length_in(pf.first_line_indent),
        "keep_with_next": pf.keep_with_next,
        "page_break_before": pf.page_break_before,
        "runs": [
            {
                "text": r.text,
                "font": font_name(r),
                "size_pt": None if r.font.size is None else round(r.font.size.pt, 2),
                "bold": r.bold,
                "italic": r.italic,
                "underline": str(r.underline),
                "color": None if r.font.color is None or r.font.color.rgb is None else str(r.font.color.rgb),
            }
            for r in p.runs
        ],
    }


doc = Document(REF)
sections = []
for i, s in enumerate(doc.sections, 1):
    sections.append({
        "index": i,
        "page_width_in": length_in(s.page_width),
        "page_height_in": length_in(s.page_height),
        "top_margin_in": length_in(s.top_margin),
        "bottom_margin_in": length_in(s.bottom_margin),
        "left_margin_in": length_in(s.left_margin),
        "right_margin_in": length_in(s.right_margin),
        "header_distance_in": length_in(s.header_distance),
        "footer_distance_in": length_in(s.footer_distance),
        "start_type": str(s.start_type),
        "different_first_page": s.different_first_page_header_footer,
    })

paragraphs = [para_record(p, i, "document") for i, p in enumerate(doc.paragraphs)]
tables = []
for ti, table in enumerate(doc.tables):
    tbl = {
        "index": ti,
        "style": table.style.name if table.style else None,
        "rows": len(table.rows),
        "cols": len(table.columns),
        "cells": [],
    }
    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            tbl["cells"].append({
                "row": ri,
                "col": ci,
                "text": cell.text,
                "paragraphs": [para_record(p, pi, f"table[{ti}].cell[{ri},{ci}]") for pi, p in enumerate(cell.paragraphs)],
            })
    tables.append(tbl)

headers = []
footers = []
for si, s in enumerate(doc.sections):
    headers.extend(para_record(p, i, f"header[{si}]") for i, p in enumerate(s.header.paragraphs))
    footers.extend(para_record(p, i, f"footer[{si}]") for i, p in enumerate(s.footer.paragraphs))

styles = []
for st in doc.styles:
    if st.type == 1:
        f = st.font
        pf = st.paragraph_format
        styles.append({
            "name": st.name,
            "font": f.name,
            "size_pt": None if f.size is None else round(f.size.pt, 2),
            "bold": f.bold,
            "italic": f.italic,
            "color": None if f.color is None or f.color.rgb is None else str(f.color.rgb),
            "alignment": str(pf.alignment),
            "space_before_pt": None if pf.space_before is None else round(pf.space_before.pt, 2),
            "space_after_pt": None if pf.space_after is None else round(pf.space_after.pt, 2),
            "line_spacing": str(pf.line_spacing),
        })

with zipfile.ZipFile(REF) as zf:
    package = []
    for info in zf.infolist():
        data = zf.read(info.filename)
        package.append({"path": info.filename, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})

payload = {
    "reference": str(REF),
    "sha256": hashlib.sha256(REF.read_bytes()).hexdigest(),
    "sections": sections,
    "paragraphs": paragraphs,
    "tables": tables,
    "headers": headers,
    "footers": footers,
    "styles": styles,
    "package": package,
}
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"WROTE={OUT}")
print(f"PARAGRAPHS={len(paragraphs)} TABLES={len(tables)} STYLES={len(styles)} PACKAGE_PARTS={len(package)}")
