#!/usr/bin/env python3
"""Bake the base64 texture set into the single-file build."""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src", "city.src.html")
OUT = os.path.join(ROOT, "index.html")
TEX = os.path.join(ROOT, "tex.json")

html = open(SRC, encoding="utf-8").read()
tex = open(TEX, encoding="utf-8").read()

pat = re.compile(r'(<script id="texdata" type="application/json">)(.*?)(</script>)', re.S)
if not pat.search(html):
    sys.exit("texdata block not found")

html = pat.sub(lambda m: m.group(1) + tex + m.group(3), html, count=1)
open(OUT, "w", encoding="utf-8").write(html)

# syntax check the module body
m = re.search(r'<script type="module">(.*?)</script>', html, re.S)
js = os.path.join(ROOT, ".check.mjs")
open(js, "w", encoding="utf-8").write(m.group(1))
r = subprocess.run(["node", "--check", js], capture_output=True, text=True)
os.remove(js)
print("module syntax:", "OK" if r.returncode == 0 else "FAIL")
if r.returncode:
    print(r.stderr[:3000])
    sys.exit(1)
print("wrote %s  %.2f MB" % (OUT, os.path.getsize(OUT) / 1e6))
