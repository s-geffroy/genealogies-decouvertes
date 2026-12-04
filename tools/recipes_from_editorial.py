#!/usr/bin/env python3
"""Transpose mécaniquement les recettes éditoriales d'un lot (recipes_editorial.json) en recettes du moteur.

  python recipes_from_editorial.py LOT.zip RECIPES_DIR [--map GEN-ID=fichier ...]

Aucune donnée n'est créée : cible, familles et jalons sont repris tels quels ; les
notes éditoriales vont dans un fichier interne (--notes), jamais dans les recettes.
Une recette existante est mise à jour en gardant son identifiant, son titre et sa
question (liens directs stables) ; seule la sélection change.
"""
import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

NOTE = ("Sélection éditoriale explicite de l’équipe scientifique : aperçu partiel, pas une généalogie complète. "
        "Une famille regroupe des travaux antérieurs ; elle ne prouve pas leur influence sur la découverte.")


def slug(gid):
    return gid.removeprefix("GEN-").lower()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("lot")
    p.add_argument("recipes")
    p.add_argument("--map", action="append", default=[], help="GEN-ID=nom de recette existante")
    p.add_argument("--notes", help="fichier interne (hors dépôt) où écrire les notes éditoriales")
    a = p.parse_args(argv)
    with zipfile.ZipFile(a.lot) as z:
        files = {n.rsplit("/", 1)[-1]: z.read(n) for n in z.namelist() if not n.endswith("/")}
    man = json.loads(files["manifest.json"])
    raw = files["recipes_editorial.json"]
    if hashlib.sha256(raw).hexdigest() != man.get("editorial_recipes_sha256"):
        print("refus : empreinte de recipes_editorial.json non conforme", file=sys.stderr)
        return 2
    mapping = dict(m.split("=", 1) for m in a.map)
    out = Path(a.recipes)
    notes = []
    for e in json.loads(raw):
        name = mapping.get(e["id"], slug(e["id"]))
        path = out / f"{name}.json"
        base = json.loads(path.read_text()) if path.exists() else {"id": name, "title": e["title"]}
        rec = {k: base[k] for k in ("id", "title", "question", "discipline", "associated") if k in base}
        rec.update({
            "target": e["target_id"],
            "status": "candidat",
            "source_recipe": e["id"],
            "branches": [{"id": f"f{i + 1}", "label": f["branch"], "milestones": f["jalon_ids"]}
                         for i, f in enumerate(e["families"])],
            "selection": {"kind": "explicit", "note": NOTE},
        })
        notes.append(f"{name} ({e['id']}) : {e.get('notes', '')}")
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
        print(f"{e['id']} -> {path.name}")
    if a.notes:
        Path(a.notes).write_text("\n".join(notes) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
