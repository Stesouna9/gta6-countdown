# Textes fixes du site (menus, pages) : toute clé de tools/i18n/en.json absente d'une des 15 autres langues est traduite
# automatiquement (14/10/2026 : plus de texte anglais qui traîne dans les pages japonaises, arabes...).
import json, sys
sys.path.insert(0, "tools")
from traduire import gtx, proteger, nettoyer, CC
import html
L = {"es":"es","pt":"pt","de":"de","it":"it","ja":"ja","zh":"zh","tw":"tw","ar":"ar","hi":"hi","ru":"ru","ko":"ko","tr":"tr","id":"idn","pl":"pl","vi":"vi"}
en = json.load(open("tools/i18n/en.json", encoding="utf-8"))
faits = []
for f, code in L.items():
    p = f"tools/i18n/{f}.json"
    d = json.load(open(p, encoding="utf-8"))
    manq = [k for k, v in en.items() if isinstance(v, str) and v.strip() and not str(d.get(k, "")).strip() and not k.startswith("_")]  # 25/12 : une clé vide compte comme absente
    if f == "tw" and CC:  # 25/12 : tw = zh converti (OpenCC) ; le zh-TW de Google laissait des vides et du simplifié
        zh = json.load(open("tools/i18n/zh.json", encoding="utf-8"))
        for k in [k for k in manq if isinstance(zh.get(k), str) and zh[k].strip()]: d[k] = CC.convert(zh[k])
        manq = [k for k in manq if not str(d.get(k, "")).strip()]
    if not manq:
        if f == "tw": json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        continue
    for i in range(0, len(manq), 60):
        ks = manq[i:i + 60]
        try: res = gtx([proteger(html.escape(en[k], quote=False)) for k in ks], code)
        except Exception as e: print("échec", f, e); break
        for k, r in zip(ks, res): d[k] = html.unescape(nettoyer(r)).strip()
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    faits.append(f"{f}:{len(manq)}")
print("i18n traduit :", " ".join(faits) if faits else "rien")
