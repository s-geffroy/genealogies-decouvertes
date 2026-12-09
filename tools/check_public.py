"""Contrôle d'un site prêt à publier (bibliothèque standard). Usage : python3 -I tools/check_public.py <dossier site>

Refuse : un fichier hors de la liste blanche, un manifeste qui n'est pas un export public approuvé
(mode publish, sans données fictives, sans --trial), une empreinte qui ne correspond pas, un objet non
public ou fictif, un champ interne, une URL non https, une chaîne réservée à l'usage interne.
Utilisé par le workflow Pages et par l'export ; code de sortie non nul au premier refus.
"""
import hashlib
import json
import sys
from pathlib import Path

ALLOWED = {"index.html", "app.js", "style.css", "data/genealogies.json", "data/manifest.json"}
INTERNAL_KEYS = {"origin", "editorial_notes", "qualification", "internal_only", "notes"}
FORBIDDEN = ("drive.google", "docs.google", "dev.internal", "gmail", "/srv/", "/etc/", "qualification_interne",
             "PROPOSED_NOT_AUTHORIZED", "share-memory")


def check(site):
    site = Path(site)
    files = {p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
    if files - ALLOWED:
        return f"fichiers hors liste blanche : {sorted(files - ALLOWED)}"
    if ALLOWED - files:
        return f"fichiers manquants : {sorted(ALLOWED - files)}"
    m = json.loads((site / "data/manifest.json").read_text())
    if m.get("mode") != "publish" or m.get("fixtures") or m.get("trial"):
        return f"export non public : mode={m.get('mode')} fixtures={m.get('fixtures')} trial={m.get('trial')}"
    body = (site / "data/genealogies.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != (m.get("sha256") or {}).get("genealogies.json"):
        return "empreinte de genealogies.json différente de celle du manifeste"
    text = body.decode("utf-8")
    for s in FORBIDDEN:
        if s.lower() in text.lower():
            return f"chaîne réservée à l'usage interne : {s!r}"
    d = json.loads(body)
    if len(d["genealogies"]) != m["counts"]["genealogies"] or len(d["milestones"]) != m["counts"]["milestones"]:
        return "comptes différents de ceux du manifeste"
    objs = [("frise", g["id"], g) for g in d["genealogies"]] + [("jalon", i, x) for i, x in d["milestones"].items()]
    for kind, i, o in objs:
        if o.get("status") != "public" or i.startswith("FX"):
            return f"{kind} {i} non public ({o.get('status')})"
        if INTERNAL_KEYS & set(o):
            return f"{kind} {i} : champ interne {sorted(INTERNAL_KEYS & set(o))}"
    for i, x in d["milestones"].items():
        for u in [(x.get("reference") or {}).get("url"), x.get("wikipedia")]:
            if u and not u.startswith("https://"):
                return f"jalon {i} : URL non https {u!r}"
    return None


if __name__ == "__main__":
    err = check(sys.argv[1] if len(sys.argv) > 1 else "site")
    if err:
        sys.exit(f"refus : {err}")
    print("site public conforme")
