import json
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

REF = Path(r"F:\Dowload\PROJECT_PROPOSAL.docx")
OUT = Path(r"F:\IT-HelpDeskManagement\.docx-work\project-proposal\template_layout_details.json")
doc = Document(REF)


def attr(el, name):
    return None if el is None else el.get(qn(name))


def para_sig(p):
    ppr = p._p.pPr
    numpr = None if ppr is None else ppr.numPr
    ind = None if ppr is None else ppr.ind
    spacing = None if ppr is None else ppr.spacing
    return {
        "style": p.style.name if p.style else None,
        "alignment": str(p.alignment),
        "num_id": None if numpr is None or numpr.numId is None else numpr.numId.val,
        "ilvl": None if numpr is None or numpr.ilvl is None else numpr.ilvl.val,
        "ind": None if ind is None else {k: attr(ind, f"w:{k}") for k in ("left", "right", "firstLine", "hanging")},
        "spacing": None if spacing is None else {k: attr(spacing, f"w:{k}") for k in ("before", "after", "line", "lineRule")},
        "keep_next": bool(ppr is not None and ppr.keepNext is not None),
        "page_break_before": bool(ppr is not None and ppr.pageBreakBefore is not None),
        "runs": [
            {
                "text": r.text,
                "font": r._r.rPr.rFonts.get(qn("w:ascii")) if r._r.rPr is not None and r._r.rPr.rFonts is not None else r.font.name,
                "size_half_points": attr(r._r.rPr.sz if r._r.rPr is not None else None, "w:val"),
                "bold": None if r.bold is None else bool(r.bold),
                "italic": None if r.italic is None else bool(r.italic),
                "color": attr(r._r.rPr.color if r._r.rPr is not None else None, "w:val"),
            }
            for r in p.runs
        ],
    }


paragraphs = []
for i, p in enumerate(doc.paragraphs):
    rec = para_sig(p)
    rec["index"] = i
    rec["text"] = p.text
    paragraphs.append(rec)

tables = []
for ti, table in enumerate(doc.tables):
    tblpr = table._tbl.tblPr
    grid = table._tbl.tblGrid
    tblw = tblpr.find(qn("w:tblW"))
    tbllayout = tblpr.find(qn("w:tblLayout"))
    rec = {
        "index": ti,
        "style": table.style.name if table.style else None,
        "width": None if tblw is None else {"type": attr(tblw, "w:type"), "value": attr(tblw, "w:w")},
        "layout": None if tbllayout is None else attr(tbllayout, "w:type"),
        "grid_twips": [attr(c, "w:w") for c in grid.gridCol_lst],
        "rows": [],
    }
    for ri, row in enumerate(table.rows):
        rowrec = {"index": ri, "cells": []}
        for ci, cell in enumerate(row.cells):
            tcpr = cell._tc.tcPr
            shd = tcpr.find(qn("w:shd"))
            mar = tcpr.find(qn("w:tcMar"))
            borders = tcpr.find(qn("w:tcBorders"))
            rowrec["cells"].append({
                "index": ci,
                "text": cell.text,
                "width": None if tcpr.tcW is None else {"type": attr(tcpr.tcW, "w:type"), "value": attr(tcpr.tcW, "w:w")},
                "fill": None if shd is None else attr(shd, "w:fill"),
                "v_align": None if tcpr.vAlign is None else attr(tcpr.vAlign, "w:val"),
                "margins": None if mar is None else {side: (None if mar.find(qn(f"w:{side}")) is None else {"value": attr(mar.find(qn(f"w:{side}")), "w:w"), "type": attr(mar.find(qn(f"w:{side}")), "w:type")}) for side in ("top", "left", "bottom", "right")},
                "borders": None if borders is None else {side: (None if borders.find(qn(f"w:{side}")) is None else {"val": attr(borders.find(qn(f"w:{side}")), "w:val"), "color": attr(borders.find(qn(f"w:{side}")), "w:color"), "size": attr(borders.find(qn(f"w:{side}")), "w:sz")}) for side in ("top", "left", "bottom", "right", "insideH", "insideV")},
                "paragraphs": [para_sig(p) for p in cell.paragraphs],
            })
        rec["rows"].append(rowrec)
    tables.append(rec)

OUT.write_text(json.dumps({"paragraphs": paragraphs, "tables": tables}, ensure_ascii=False, indent=2), encoding="utf-8")
print(OUT)
