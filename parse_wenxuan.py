# -*- coding: utf-8 -*-
"""《昭明文選》core-books 底本解析器 → 分篇 tex

底本：C:\\git\\core-books\\总集\\昭明文選.txt（繁体纯文本）
结构：萧统自序 → 37 类（賦甲~癸、詩甲~庚、七上下、詔、冊、令、策?、
     表上下、書上中下、檄、對問、設論、辭、序上下、頌、贊、箴、銘、
     誄上下、碑文上下、墓誌）
每类：作品题行「作者〈篇名〉N首并序」；子篇题行「〈篇名〉」；段落缩进行
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "昭明文選.txt")

CAT_RE = re.compile(
    r"^[　 ]*(賦|詩|骚|七|詔|冊|令|教|策|文|表|書|檄|對問|設論|辭|序|頌|贊|箴|銘|誄|哀文|碑文|墓誌|行狀|弔文|荐表|上書|彈事|箋|奏記)"
    r"([甲乙丙丁戊己庚辛壬癸上下]*)$")

WORK_RE = re.compile(r"^([^　\s〈〉][^　\s]*?)〈([^〉]+)〉")

SUB_RE = re.compile(r"^〈([^〉]+)〉$")

def clean(ln):
    ln = ln.strip()
    ln = re.sub(r"[\uE000-\uF8FF\uFFFD]", "", ln)
    ln = re.sub(r"[ \t　]{2,}", "　", ln)
    return ln.strip()

def parse():
    with open(SRC, encoding="utf-8") as f:
        lines = f.read().split("\n")
    cats = []          # [{cat, works:[{title, paras, subs}]}]
    cur_cat = None
    cur_work = None
    in_intro = True    # 萧统自序在前
    intro = []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        m = CAT_RE.match(s)
        if m:
            if cur_cat is None and cur_work is None and intro and not cats:
                pass
            if cur_work:
                cur_cat["works"].append(cur_work)
                cur_work = None
            if cur_cat:
                cats.append(cur_cat)
            cur_cat = {"cat": s, "works": []}
            in_intro = False
            continue
        if in_intro:
            intro.append(clean(ln))
            continue
        if cur_cat is None:
            continue
        wm = WORK_RE.match(s)
        if wm:
            if cur_work:
                cur_cat["works"].append(cur_work)
            cur_work = {"title": s, "paras": [], "sub": None}
            continue
        if SUB_RE.match(s) and cur_work is not None:
            cur_work["sub"] = s[1:-1]
            cur_work["paras"].append(s)
            continue
        p = clean(ln)
        if not p:
            continue
        if cur_work:
            cur_work["paras"].append(p)
        else:
            # 类首叙文（如七上前的说明）
            cur_cat.setdefault("preface", []).append(p)
    if cur_work:
        cur_cat["works"].append(cur_work)
    if cur_cat:
        cats.append(cur_cat)
    return cats, intro

BU_HDR = r"""\documentclass{zhvt-classic}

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

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}
\xeCJKDeclareCharClass{CJK}{"25A0}
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}
\xeCJKDeclareCharClass{CJK}{"2506}
\xeCJKDeclareCharClass{CJK}{"3013}
\xeCJKDeclareCharClass{CJK}{"3016,"3017}
\xeCJKDeclareCharClass{CJK}{"3005}

"""

def gen_cat_tex(cat, idx):
    """一类一卷 tex：\chapter 逐作品，子篇题作章内小节"""
    body = [BU_HDR]
    body.append(f"\\title{{昭明文選}}[{cat['cat']}][2.2]\\author{{梁·蕭統　選}}")
    for w in cat["works"]:
        # 章题：类目 + 作品题
        body.append(f"\\chapter{{昭明文選·{cat['cat']}　{w['title']}}}")
        for p in w["paras"]:
            if SUB_RE.match(p):
                # 子篇题：独立成列
                body.append(f"\\hspace*{{2em}}{p}\\\\")
            else:
                body.append(f"\\hspace*{{2em}}{p}\\\\")
    body.append("\\end{document}\n")
    fname = f"wx_{idx+1:02d}_{cat['cat']}.tex"
    with open(os.path.join(HERE, fname), "w", encoding="utf-8") as f:
        f.write("".join(body))
    return len(cat["works"])

def main():
    pilot = "--pilot" in sys.argv
    cats, intro = parse()
    print(f"萧统自序: {len(intro)} 段, {sum(len(x) for x in intro)} 字")
    print(f"类数: {len(cats)}")
    total_w = 0
    n = 0
    for i, c in enumerate(cats):
        nw = len(c["works"])
        total_w += nw
        if pilot and i > 0:
            continue
        gen_cat_tex(c, i)
        n += 1
    print(f"作品总数: {total_w}")
    print(f"生成 tex {n} 个" + ("（试点：仅第1类）" if pilot else ""))
    # 统计每类作品数
    for i, c in enumerate(cats):
        print(f"  {c['cat']}: {len(c['works'])}篇")

if __name__ == "__main__":
    main()
