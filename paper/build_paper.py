"""Build the paper (Word + PDF) in English and Slovak from the analysis results.

Every number in the text is read from results/*_key.json and the result CSVs,
so the paper always matches the last pipeline run.

  python paper/build_paper.py            # both languages, .docx + .pdf
  python paper/build_paper.py --no-pdf   # only .docx
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIG = RESULTS / "figures"
OUT = ROOT / "paper"
sys.path.insert(0, str(Path(__file__).resolve().parent))

ACCENT = RGBColor(0x1F, 0x4E, 0x8C)


def load_results():
    k = {"fig": FIG}
    for name in ("rq1", "rq2", "rq3"):
        p = RESULTS / f"{name}_key.json"
        k[name] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    for name in ("szz_validation", "dataset"):
        p = RESULTS / f"{name}_key.json"
        k[name] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    k["funnel"] = json.loads((ROOT / "data/processed/funnel.json").read_text(encoding="utf-8"))
    sr = pd.read_csv(ROOT / "data/processed/study_repos.csv")
    k["larger"] = sr[~sr["pilot"] & ((sr["disk_mb"] >= 500) | (sr["merged_prs"] >= 5000))]
    for name in ("rq1_descriptive", "rq1_robustness", "rq2_types", "rq3_review_intensity", "rq3_escape",
                 "rq2_types_manual", "repo_table"):
        p = RESULTS / f"{name}.csv"
        k[name] = pd.read_csv(p) if p.exists() else pd.DataFrame()
    return k


# --------------------------------------------------------------------------- docx helpers

def set_cell_bg(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_borders(cell, top=None, bottom=None):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge, val in (("top", top), ("bottom", bottom)):
        if val:
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(val))
            el.set(qn("w:color"), "404040")
            borders.append(el)
    tc_pr.append(borders)


def add_runs(par, text, size=None):
    """Very small inline markup: **bold**, *italic*."""
    import re
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = par.add_run(part[2:-2])
            r.bold = True
        elif part.startswith("*"):
            r = par.add_run(part[1:-1])
            r.italic = True
        else:
            r = par.add_run(part)
        if size:
            r.font.size = Pt(size)


class Paper:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
        st = self.doc.styles["Normal"]
        st.font.name = "Calibri"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        st.font.size = Pt(10.5)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.line_spacing = 1.08
        for lvl, size in ((1, 13), (2, 11)):
            h = self.doc.styles[f"Heading {lvl}"]
            h.font.name = "Calibri"
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.color.rgb = ACCENT
            h.paragraph_format.space_before = Pt(10 if lvl == 1 else 6)
            h.paragraph_format.space_after = Pt(3)
            h.paragraph_format.keep_with_next = True
        self.fig_no = 0
        self.tab_no = 0
        # page numbers in the footer
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
            r = p.add_run()
            if tag:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tag)
            else:
                el = OxmlElement("w:instrText")
                el.text = text
            r._r.append(el)

    def title(self, title, authors, affiliation):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(16), ACCENT
        for text, size, italic in ((authors, 11, False), (affiliation, 9.5, True)):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(text)
            r.font.size, r.italic = Pt(size), italic

    def abstract(self, label, text, kw_label, keywords):
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = p.paragraph_format.right_indent = Cm(0.8)
        p.paragraph_format.space_before = Pt(8)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(label + " ")
        r.bold = True
        r.font.size = Pt(9.5)
        add_runs(p, text, 9.5)
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = p.paragraph_format.right_indent = Cm(0.8)
        r = p.add_run(kw_label + " ")
        r.bold, r.font.size = True, Pt(9.5)
        r = p.add_run(keywords)
        r.italic, r.font.size = True, Pt(9.5)

    def h1(self, text):
        self.doc.add_heading(text, level=1)

    def h2(self, text):
        self.doc.add_heading(text, level=2)

    def p(self, text):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(par, text)
        return par

    def bullets(self, items):
        for it in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            par.paragraph_format.space_after = Pt(1)
            add_runs(par, it)

    def box(self, text):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.cell(0, 0)
        set_cell_bg(c, "EAF1FB")
        par = c.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(par, text, 10)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def figure(self, path, caption, label, width=15.5):
        if not Path(path).exists():
            self.p(f"[missing figure {Path(path).name}]")
            return
        self.fig_no += 1
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(str(path), width=Cm(width))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"{label} {self.fig_no}. ")
        r.bold, r.font.size = True, Pt(9)
        add_runs(cap, caption, 9)

    def table(self, header, rows, caption, label, widths=None, font=8.5, wide=None):
        self.tab_no += 1
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.keep_with_next = True
        r = cap.add_run(f"{label} {self.tab_no}. ")
        r.bold, r.font.size = True, Pt(9)
        add_runs(cap, caption, 9)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, h in enumerate(header):
            c = t.cell(0, j)
            c.text = ""
            run = c.paragraphs[0].add_run(h)
            run.bold, run.font.size = True, Pt(font)
            set_cell_borders(c, top=8, bottom=4)
        for i, row in enumerate(rows, 1):
            for j, v in enumerate(row):
                c = t.cell(i, j)
                c.text = ""
                par = c.paragraphs[0]
                if j > 0:
                    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                add_runs(par, str(v), font)
                if i == len(rows):
                    set_cell_borders(c, bottom=8)
        if widths:
            for j, w in enumerate(widths):
                for row in t.rows:
                    row.cells[j].width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def references(self, title, refs):
        self.h1(title)
        for i, ref in enumerate(refs, 1):
            par = self.doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.7)
            par.paragraph_format.first_line_indent = Cm(-0.7)
            par.paragraph_format.space_after = Pt(1.5)
            r = par.add_run(f"[{i}] ")
            r.font.size = Pt(8.5)
            add_runs(par, ref, 8.5)

    def save(self, path):
        self.doc.save(path)


def to_pdf(docx_paths):
    """Export with Microsoft Word (COM) so the PDF looks exactly like the .docx."""
    ps = ["$w = New-Object -ComObject Word.Application", "$w.Visible = $false"]
    for d in docx_paths:
        pdf = d.with_suffix(".pdf")
        ps += [f"$d = $w.Documents.Open('{d}')", "$d.Fields.Update() | Out-Null",
               f"$d.ExportAsFixedFormat('{pdf}', 17)", "$d.Close($false)"]
    ps.append("$w.Quit()")
    subprocess.run(["powershell", "-NoProfile", "-Command", "; ".join(ps)], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-pdf", action="store_true", help="only .docx and .tex, no compilation")
    parser.add_argument("--word-pdf", action="store_true", help="PDF from Word instead of the ACM LaTeX template")
    args = parser.parse_args()
    import content_en
    import content_sk
    from latex_paper import LatexPaper, compile_pdf
    k = load_results()
    outputs = []
    for module, name, lang in ((content_en, "ESS_paper_EN", "en"), (content_sk, "ESS_clanok_SK", "sk")):
        paper = Paper()
        module.write(paper, k)
        path = OUT / f"{name}.docx"
        paper.save(path)
        outputs.append(path)
        print(f"-> {path}")
        tex = LatexPaper(lang)
        module.write(tex, k)
        tex.save(OUT / f"{name}.tex")
        print(f"-> {OUT / f'{name}.tex'}")
        if not args.no_pdf and not args.word_pdf:
            pages = compile_pdf(OUT / f"{name}.tex")
            print(f"-> {OUT / f'{name}.pdf'} ({pages} pages, ACM sigconf)")
    if args.word_pdf:
        to_pdf(outputs)
        for p in outputs:
            print(f"-> {p.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
