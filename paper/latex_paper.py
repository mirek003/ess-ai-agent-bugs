"""LaTeX back end of the paper: the same interface as build_paper.Paper, but the output is
a .tex file in the ACM `acmart` sigconf template (the MSR template), compiled with LuaLaTeX.

Text markup understood (same as the Word back end): **bold**, *italic*, `code`.
"""
import os
import re
import subprocess
from pathlib import Path

TEX_BIN = Path("C:/texlive/2025/bin/windows")

# Wide content (table*/figure*) when a table has more than this many columns.
WIDE_TABLE_COLS = 4
WIDE_FIGURES = {"pipeline.png", "rq1_forest.png", "rq2_types.png", "rq3_detection.png"}

_SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
            "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def escape(text):
    # typographic apostrophe: the Slovak babel module makes ' an active character
    return "".join(_SPECIAL.get(ch, ch) for ch in str(text)).replace("'", "’")


def inline(text):
    """Convert the small inline markup to LaTeX and escape everything else."""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", str(text)):
        if not part:
            continue
        if part.startswith("**"):
            out.append(r"\textbf{" + escape(part[2:-2]) + "}")
        elif part.startswith("*"):
            out.append(r"\emph{" + escape(part[1:-1]) + "}")
        elif part.startswith("`"):
            out.append(r"\texttt{" + escape(part[1:-1]) + "}")
        else:
            out.append(escape(part))
    s = "".join(out)
    # tidy typography: thin space in "p < 0.001" is fine as is; avoid line breaks in "[1, 2]"
    return s.replace("[", "{[}").replace("]", "{]}")


def strip_number(heading):
    return re.sub(r"^\d+(\.\d+)*\s+", "", heading)


class LatexPaper:
    def __init__(self, lang="en"):
        self.lang = lang
        self.front = {}
        self.body = []
        self.fig_no = 0
        self.tab_no = 0

    # ------------------------------------------------------------------ front matter
    def title(self, title, authors, affiliation):
        self.front.update(title=title, authors=authors, affiliation=affiliation)

    def abstract(self, label, text, kw_label, keywords):
        self.front.update(abstract=text, keywords=keywords, kw_label=kw_label)

    # ------------------------------------------------------------------ body
    def h1(self, text):
        self.body.append(r"\FloatBarrier\section{" + inline(strip_number(text)) + "}")

    def h2(self, text):
        self.body.append(r"\subsection{" + inline(strip_number(text)) + "}")

    def p(self, text):
        self.body.append(inline(text) + "\n")

    def bullets(self, items):
        self.body.append(r"\begin{itemize}" + "".join(r"\item " + inline(it) for it in items) + r"\end{itemize}")

    def box(self, text):
        self.body.append(r"\begin{answerbox}" + inline(text) + r"\end{answerbox}")

    def figure(self, path, caption, label, width=None):
        path = Path(path)
        if not path.exists():
            self.p(f"[missing figure {path.name}]")
            return
        self.fig_no += 1
        wide = path.name in WIDE_FIGURES
        env = "figure*" if wide else "figure"
        w = r"0.85\textwidth" if wide else r"\columnwidth"
        pos = "tbp" if wide else "!htbp"
        self.body.append(f"\\begin{{{env}}}[{pos}]\\centering\\includegraphics[width={w}]{{{Path(os.path.relpath(path.resolve(), Path(__file__).resolve().parent)).as_posix()}}}"
                         f"\\caption{{{inline(caption)}}}\\end{{{env}}}")

    def table(self, header, rows, caption, label, widths=None, font=None, wide=None):
        """wide=None: decided by the number of columns; True/False forces table*/table."""
        self.tab_no += 1
        wide = len(header) > WIDE_TABLE_COLS if wide is None else wide
        env = "table*" if wide else "table"
        if wide or not widths:
            spec = "l" + "r" * (len(header) - 1)
        else:  # narrow table with a long text column: wrap the first column
            total = sum(widths)
            spec = f"p{{{widths[0] / total * 0.62:.2f}\\columnwidth}}" + "r" * (len(header) - 1)
        pos = "tbp" if wide else "!htbp"
        # a many-column table forced into one column gets a smaller font and tighter columns
        size = r"\small" if wide or len(header) <= WIDE_TABLE_COLS else r"\footnotesize\setlength{\tabcolsep}{3pt}"
        lines = [f"\\begin{{{env}}}[{pos}]\\caption{{{inline(caption)}}}\\centering{size}",
                 f"\\begin{{tabular}}{{{spec}}}\\toprule",
                 " & ".join(r"\textbf{" + inline(h) + "}" for h in header) + r" \\ \midrule"]
        lines += [" & ".join(inline(v) for v in row) + r" \\" for row in rows]
        lines += [r"\bottomrule\end{tabular}", f"\\end{{{env}}}"]
        self.body.append("\n".join(lines))

    def references(self, title, refs):
        items = "\n".join(f"\\bibitem{{r{i}}} {inline(r)}" for i, r in enumerate(refs, 1))
        self.body.append(r"\begin{thebibliography}{99}" + "\n" + items + "\n" + r"\end{thebibliography}")

    # ------------------------------------------------------------------ output
    def tex(self):
        f = self.front
        sk = self.lang == "sk"
        pre = [r"\documentclass[sigconf,nonacm]{acmart}",
               r"\usepackage[slovak,main=slovak]{babel}" if sk else "",
               r"\usepackage{xcolor}",
               r"\usepackage{placeins}",  # \FloatBarrier before each section (acmart forbids [section])
               r"\settopmatter{printacmref=false,printccs=false,printfolios=true}",
               r"\setcopyright{none}",
               r"\renewcommand\footnotetextcopyrightpermission[1]{}",
               r"\newenvironment{answerbox}{\par\smallskip\noindent\begin{lrbox}{0}\begin{minipage}"
               r"{\dimexpr\columnwidth-2\fboxsep-2\fboxrule\relax}\small}{\end{minipage}\end{lrbox}"
               r"\fcolorbox{black!40}{blue!5}{\usebox{0}}\par\smallskip}",
               r"\setlength{\textfloatsep}{8pt plus 2pt minus 2pt}",
               r"\AtBeginDocument{\setlength{\bibsep}{1pt plus 1pt}}"]
        if sk:
            pre += [r"\renewcommand\figurename{Obrázok}", r"\renewcommand\tablename{Tabuľka}",
                    r"\renewcommand\refname{Literatúra}", r"\renewcommand\abstractname{Abstrakt}",
                    r"\renewcommand\keywordsname{Kľúčové slová}"]
        doc = [r"\begin{document}",
               r"\title{" + inline(f["title"]) + "}",
               r"\author{" + inline(f["authors"]) + "}",
               r"\affiliation{\institution{" + inline(f["affiliation"]) + r"}\country{Slovakia}}",
               r"\begin{abstract}" + inline(f["abstract"]) + r"\end{abstract}",
               r"\keywords{" + inline(f["keywords"]) + "}",
               r"\maketitle"]
        return "\n".join([p for p in pre if p] + doc + self.body + [r"\end{document}"]) + "\n"

    def save(self, path):
        Path(path).write_text(self.tex(), encoding="utf-8")


def compile_pdf(tex_path):
    """Two LuaLaTeX runs (cross-references); returns the number of pages."""
    tex_path = Path(tex_path)
    for _ in range(2):
        res = subprocess.run([str(TEX_BIN / "lualatex.exe"), "-interaction=nonstopmode", "-halt-on-error",
                              tex_path.name], cwd=tex_path.parent, capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
        if res.returncode != 0:
            raise RuntimeError(f"LaTeX failed for {tex_path.name}:\n" + res.stdout[-3000:])
    m = re.search(r"Output written on .*?\((\d+) pages?", res.stdout)
    for ext in (".aux", ".log", ".out"):
        tex_path.with_suffix(ext).unlink(missing_ok=True)
    return int(m.group(1)) if m else None
