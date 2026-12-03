import re, json, sys, subprocess
pdf = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "data.json"
txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
L = re.compile(r"^(?P<e>\S.*?)\s{2,}(?P<p>\S.*?)\s+(?P<q>\d[\d.]*,\d{2})\s+(?P<u>[A-Z]{2})\s*$")
A = re.compile(r"^(AP|BL)\s+(\d+)\.(\d+)\.(\d+)\.(\d+)\.(\d+)$")
def n(s): return float(s.replace(".", "").replace(",", "."))
itens, outros, emissao = [], [], ""
m = re.search(r"Emiss[ãa]o:\s*(\d\d/\d\d/\d{4})", txt)
if m: emissao = m.group(1)
for ln in txt.splitlines():
    m = L.match(ln.strip())
    if not m or m["e"].startswith("Desc."): continue
    a = A.match(m["e"].strip())
    base = {"prod": m["p"].strip(), "qtd": n(m["q"]), "un": m["u"]}
    if a:
        t, emp, rua, pr, ni, ap = a.groups()
        itens.append({"tipo": t, "end": m["e"].strip(), "rua": int(rua), "pred": int(pr), "niv": int(ni), "apt": int(ap), **base})
    else:
        outros.append({"local": m["e"].strip(), **base})
json.dump({"emissao": emissao, "itens": itens, "outros": outros}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
tot = sum(i["qtd"] for i in itens + outros)
print(len(itens) + len(outros), "registros;", len(itens), "enderecos;", len(outros), "outros; soma", tot)
