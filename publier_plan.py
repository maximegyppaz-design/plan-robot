#!/usr/bin/env python3
"""Transforme le compte rendu de la reunion (JSON) en plan.txt pour le robot.
Usage : python3 publier_plan.py reunion.json   (heures en heure MetaTrader)
Au moindre probleme, ecrit un plan vide : le robot ne trade pas."""
import json, re, sys, datetime as dt

R = json.load(open(sys.argv[1], encoding="utf8"))
P, sens = R.get("plan"), (R.get("decision") or {}).get("sens", "RIEN")
prix = float(R.get("prix") or 0)
v = dict(actif="BTCUSD", numero=0, sens="AUCUN", zone_bas=0, zone_haut=0, stop=0, expire="", ecrit=R["date"].replace("-", "."), fin="ok")
pb = None
if P and sens in ("ACHAT", "VENTE"):
    try:
        n, zb, zh, st = int(P["numero"]), float(P["zoneBas"]), float(P["zoneHaut"]), float(P["stop"])
        m = re.search(r"\d{4}\.\d\d\.\d\d \d\d:\d\d", P["expire"])
        ex = dt.datetime.strptime(m.group(0), "%Y.%m.%d %H:%M")
        now = dt.datetime.utcnow()
        if not 1 <= n <= 9999: pb = "numero"
        elif not 0 < zb < zh or (zh - zb) / zb > 0.03: pb = "zone"
        elif sens == "ACHAT" and st >= zb or sens == "VENTE" and st <= zh or st <= 0: pb = "stop du mauvais cote"
        elif abs(st - (zb + zh) / 2) / zb > 0.10: pb = "stop trop loin"
        elif prix <= 0 or abs((zb + zh) / 2 - prix) / prix > 0.20: pb = "zone trop loin du prix"
        elif not now < ex < now + dt.timedelta(days=8): pb = "date de fin"
        else: v.update(numero=n, sens=sens, zone_bas=f"{zb:.2f}", zone_haut=f"{zh:.2f}", stop=f"{st:.2f}", expire=m.group(0))
    except Exception as e:
        pb = f"plan illisible ({e})"
open("plan.txt", "w", newline="\n").write("".join(f"{k}={x}\n" for k, x in v.items()))
print(open("plan.txt").read())
print("REFUSE :", pb) if pb else print("OK")
sys.exit(2 if pb else 0)
