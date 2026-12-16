# -*- coding: utf-8 -*-
"""生成昭明文选封面+总目录 tex，并合并48类PDF。"""
import os, re, fitz

HERE = os.path.dirname(os.path.abspath(__file__))

# 读取 parse_wenxuan 获取类目列表
import parse_wenxuan as P

cats, intro = P.parse()

# 生成封面+总目录 tex
CN_DIGIT = "〇一二三四五六七八九"

def cn_num(n):
    if n <= 0:
        return "〇"
    if n < 10:
        return CN_DIGIT[n]
    if n < 20:
        return "十" + (CN_DIGIT[n % 10] if n % 10 else "")
    if n < 100:
        s = CN_DIGIT[n // 10] + "十"
        return s + (CN_DIGIT[n % 10] if n % 10 else "")
    return str(n)

TOC_TEX = r"""\documentclass{zhvt-classic}

\usepackage{xcolor}
\usepackage{tikz}
\definecolor{sealbrown}{HTML}{874434}
\ExplSyntaxOn
\color_set:nnn { sealbrown } { HTML } { 874434 }
\ExplSyntaxOff

\zhvtset{
  grid color       = sealbrown,
  main font        = GenRyuMin2TW-SB,
  main font path   = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{昭明文選}[總目][2.2]\author{梁·蕭統　選}
\maker{闲叟漫記·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}
\xeCJKDeclareCharClass{CJK}{"25A0}
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}

\maketitle

\ExplSyntaxOn
\setstaticcontents * { title } {
  \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
    \vskip 14.2pt
    \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
      \hfil
      \rotatebox [ origin = c ] { 90 } { \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png } }
      \hfil
    }
  }
}
\setdynamiccontents * { chapter } {
  \color{sealbrown}\vbox{\vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
    {\hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad 目錄\hfil}}
}
\setdynamiccontents * { page~number } {
  \color{sealbrown}\vbox{\vskip 9.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
    {\hfil \fontsize{16pt}{16pt}\selectfont 目\zhnum{page}\hfil}}
}
\ExplSyntaxOff

"""

# 添加48类目条目
for i, cat in enumerate(cats):
    TOC_TEX += f"\\par \\hspace{{3.5em}}{cat['cat']}\n"

TOC_TEX += "\\end{document}\n"

with open(os.path.join(HERE, "昭明文選_總目.tex"), "w", encoding="utf-8") as f:
    f.write(TOC_TEX)

print(f"✓ 总目录 tex 已生成: {len(cats)} 类")

# 编译总目录
import subprocess
r = subprocess.run(
    ["xelatex", "-cnf-line=pool_size=12000000",
     "-cnf-line=buf_size=10000000",
     "-cnf-line=save_size=10000000",
     "-interaction=nonstopmode", "-halt-on-error",
     "-jobname=昭明文選_總目", "昭明文選_總目.tex"],
    cwd=HERE, capture_output=True, text=True,
    encoding="utf-8", errors="ignore")
if r.returncode == 0:
    print("✓ 总目录编译成功")
else:
    print(f"✗ 总目录编译失败: {r.stderr[-200:]}")

# 合并：封面+总目录 + 48类
merged = fitz.open()
# 总目录
toc_pdf = os.path.join(HERE, "昭明文選_總目.pdf")
if os.path.exists(toc_pdf):
    doc = fitz.open(toc_pdf)
    merged.insert_pdf(doc)
    doc.close()

# 48类
import glob
for f in sorted(glob.glob(os.path.join(HERE, "wx_*.pdf"))):
    doc = fitz.open(f)
    merged.insert_pdf(doc)
    doc.close()

merged.save(os.path.join(HERE, "昭明文選.pdf"))
merged.close()

total_pages = len(fitz.open(os.path.join(HERE, "昭明文選.pdf")))
print(f"✓ 合并完成: {total_pages}页")
