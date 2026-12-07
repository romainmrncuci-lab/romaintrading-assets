#!/usr/bin/env python3
"""Correction de l'or (décembre 2026) sur la page d'un tableau de bord.

Usage: python3 apply_gold_fix.py page.json out.json
page.json : le document files/index.html lu avec ArtifactData (champ "text", à la racine ou dans "data").
Écrit out.json = {"text": <page corrigée>} et s'arrête sans rien écrire si un passage attendu manque.
- Régime : l'or vote Risk Off seulement s'il fait mieux que le S&P 500.
- Classes d'actifs : l'or est noté à 75 % sur sa propre tendance, 25 % sur le régime.
"""
import json, sys

src = json.load(open(sys.argv[1]))
doc = src.get('data', src)
s = doc['text']
EDITS = [
    ("const s = {rates: asc('US10Y'), dollar: asc('UUP'), oil: asc('USO'), gold: asc('GOLD'), vix: asc('VIX'), spx: asc('SPY')};",
     "const s = {rates: asc('US10Y'), dollar: asc('UUP'), oil: asc('USO'), gold: asc('GOLD'), vix: asc('VIX'), spx: asc('SPY')};\n"
     "      // L'or n'est comparé qu'aux séances où le S&P 500 cote, pour mesurer sa performance face aux actions\n"
     "      const spxBy = new Map(s.spx.map((r) => [r.date, r.v]));\n"
     "      s.gold = s.gold.filter((r) => spxBy.has(r.date));"),
    ("gold: 'Or', vix: 'VIX', spx: 'S&P 500 vs MM50'", "gold: 'Or (vs S&P 500)', vix: 'VIX', spx: 'S&P 500 vs MM50'"),
    ("          else if (signal === 'cycdef') vote = r1(clamp(ratio, 1));",
     "          else if (signal === 'cycdef') vote = r1(clamp(ratio, 1));\n"
     "          else if (signal === 'gold') {\n"
     "            // Or : vote Risk Off seulement s'il fait mieux que les actions (vraie fuite vers la sécurité)\n"
     "            const g = rows.map((r) => r.v / spxBy.get(r.date));\n"
     "            const rel = g.length > h ? g[g.length - 1] / g[g.length - 1 - h] - 1 : null;\n"
     "            vote = rel == null || !t ? 0 : r1(clamp(-rel / t, 1));\n"
     "          }"),
    ("          out.push({signal, horizon: h, name: names[signal], last, change, change_bp",
     "          let vs_spx = null;\n"
     "          if (signal === 'gold' && rows.length > h) { const g = rows.map((r) => r.v / spxBy.get(r.date)); vs_spx = g[g.length - 1] / g[g.length - 1 - h] - 1; }\n"
     "          out.push({signal, horizon: h, name: names[signal], last, change, vs_spx, change_bp"),
    ("      if (r.signal === 'rates' || r.signal === 'dollar' || r.signal === 'gold' || r.signal === 'vix') c3.className",
     "      if (r.signal === 'gold' && r.vs_spx != null) { c3.className = 'lx-num ' + (r.vs_spx > 0 ? 'lx-down' : r.vs_spx < 0 ? 'lx-up' : 'lx-flat'); c3.textContent = fmtChange(r) + ' · vs S&P ' + (r.vs_spx > 0 ? '+' : '') + d3.format('.1f')(r.vs_spx * 100).replace('.', ',') + ' %'; }\n"
     "      if (r.signal === 'rates' || r.signal === 'dollar' || r.signal === 'vix') c3.className"),
    ("            tilt = 0.5 * tilt + 0.5 * own;",
     "            const wOwn = cls === 'gold' ? 0.75 : 0.5; // l'or suit surtout sa propre tendance\n"
     "            tilt = (1 - wOwn) * tilt + wOwn * own;"),
]
OPTIONAL = [
    ("<dt>Or</dt><dd>Valeur refuge : une hausse significative vote Risk Off, une baisse Risk On.</dd>",
     "<dt>Or (vs S&amp;P 500)</dt><dd>L'or ne vote Risk Off que s'il fait mieux que les actions : c'est la vraie fuite vers la sécurité. Quand l'or et les actions montent ensemble (dépréciation des monnaies, achats des banques centrales, liquidité), il reste neutre ; quand l'or fait moins bien que le S&amp;P 500, il vote Risk On. Le tableau montre sa variation et son écart avec le S&amp;P 500.</dd>"),
    ("Pour les obligations, le dollar, les matières premières et l'or, la moitié du statut vient du régime et l'autre moitié de la tendance mesurée (taux, dollar, pétrole, or).",
     "Pour les obligations, le dollar et les matières premières, la moitié du statut vient du régime et l'autre moitié de la tendance mesurée (taux, dollar, pétrole). Pour l'or, 75 % vient de sa propre tendance et 25 % du régime, car il ne se comporte plus comme une simple valeur refuge."),
]
if "const spxBy = new Map" in s:
    sys.exit("déjà corrigée : rien à faire")
for old, new in EDITS:
    n = s.count(old)
    if n != 1:
        sys.exit(f"passage introuvable ou en double ({n}) : {old[:70]}")
    s = s.replace(old, new)
for old, new in OPTIONAL:
    if s.count(old) == 1:
        s = s.replace(old, new)
    else:
        print("texte de méthode non trouvé (ignoré) :", old[:60])
json.dump({"text": s}, open(sys.argv[2], "w"), ensure_ascii=False)
print("ok,", len(s), "caractères")
