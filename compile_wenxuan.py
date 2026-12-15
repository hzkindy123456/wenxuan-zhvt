# -*- coding: utf-8 -*-
"""编译昭明文選 48 类（每类两遍编译）"""
import os, subprocess, time, glob

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_FILES = sorted(glob.glob(os.path.join(HERE, "wx_*.tex")))

def main():
    t0 = time.time()
    ok = 0
    fail = 0
    for tex_path in TEX_FILES:
        name = os.path.basename(tex_path).replace(".tex", "")
        pdf = os.path.join(HERE, name + ".pdf")
        if os.path.exists(pdf) and os.path.getsize(pdf) > 1000:
            print(f"- {name} 已编译，跳过", flush=True)
            ok += 1
            continue
        for p in (1, 2):
            r = subprocess.run(
                ["xelatex", "-cnf-line=pool_size=12000000",
                 "-cnf-line=buf_size=10000000",
                 "-cnf-line=save_size=10000000",
                 "-interaction=nonstopmode", "-halt-on-error",
                 "-jobname=" + name, tex_path],
                cwd=HERE, capture_output=True, text=True,
                encoding="utf-8", errors="ignore")
            if r.returncode != 0 and p == 2:
                print(f"✗ {name} 第{p}遍失败: {r.stderr[-200:]}", flush=True)
                fail += 1
                break
        else:
            print(f"✓ {name} ({(time.time()-t0)/60:.0f}分钟)", flush=True)
            ok += 1
    print(f"\n=== 编译完成: {ok} 成功, {fail} 失败 ===")

if __name__ == "__main__":
    main()
