#!/usr/bin/env python3
"""Construit les données des frises généalogiques (site statique) à partir des lots.

Bibliothèque standard uniquement. Aucune donnée scientifique n'est créée ici :
les jalons, dates, auteurs, références et liens viennent des lots fournis par
l'équipe scientifique ; les « recettes » ne font que choisir une cible, ses
branches (familles) et une règle de sélection explicite.

  python build.py --recipes DIR --v2 LOT.zip --discoveries LOT.zip --out DIR
                  [--mode preview|publish] [--decision FILE] [--fixtures FILE]

- preview : objets public_candidate ou public ; fixtures fictives permises.
- publish : uniquement les généalogies listées dans une décision APPROVED, objets
  `public` seulement dans les lots, jamais de fixtures.
Sortie : genealogies.json (généalogies + jalons) et manifest.json (empreintes).
"""
import argparse
import datetime
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ALLOWED = {"preview": {"public_candidate", "public"}, "publish": {"public"}}
# Classe de preuve affichée pour chaque prédicat (les 8 du projet).
EVIDENCE = {"DEPENDS_ON": "dependance", "INFLUENCES": "influence", "PRECEDES": "anteriorite",
            "GENERALIZES": "rapprochement", "SUPPORTS": "rapprochement", "ANALOGOUS_TO": "rapprochement",
            "EQUIVALENT_TO": "rapprochement", "CONTRADICTS": "contradiction"}
STRENGTH = {"influence": 3, "dependance": 3, "rapprochement": 2, "contradiction": 2, "anteriorite": 1}


class BuildError(Exception):
    pass


def read_lot(path):
    path = Path(path)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            files = {n.rsplit("/", 1)[-1]: z.read(n) for n in z.namelist() if not n.endswith("/")}
    else:
        files = {p.name: p.read_bytes() for p in path.iterdir() if p.is_file()}
    man = json.loads(files["manifest.json"])
    for name, sha in (man.get("sha256") or man.get("files") or {}).items():
        if isinstance(sha, dict):
            sha = sha.get("sha256")
        if name in files and sha and hashlib.sha256(files[name]).hexdigest() != sha:
            raise BuildError(f"{path.name} : empreinte non conforme pour {name}")

    def coll(name):
        d = json.loads(files[name])
        return d if isinstance(d, list) else [x for v in d.values() if isinstance(v, list) for x in v]
    return files, coll


def parse_date(rec):
    """Date de publication (ou année) -> dict public + valeur décimale pour l'échelle."""
    pub = rec.get("publication_date")
    prec = rec.get("date_precision", "year")
    if pub and prec == "day":
        d = datetime.date.fromisoformat(pub)
        out = {"year": d.year, "month": d.month, "day": d.day, "precision": "day", "kind": "publication"}
        if rec.get("received_date"):
            out["received"] = rec["received_date"]
        return out, d.year + (d.timetuple().tm_yday - 0.5) / 366
    y = rec["year"]
    return {"year": y, "precision": "year", "kind": "publication"}, y + 0.5


def original_reference(src_ids, sources):
    for sid in src_ids:
        s = sources.get(sid)
        if s and str(s.get("kind", "")).startswith("primaire") and s.get("url"):
            ref = {"title": s["title"], "url": s["url"]}
            if s.get("locator"):
                ref["locator"] = s["locator"]
            if s["kind"] != "primaire":
                ref["note"] = {"primaire_notice": "notice du texte d'origine",
                               "primaire_traduction": "traduction du texte d'origine"}.get(s["kind"], s["kind"])
            return ref
    return None


class Corpus:
    """Jalons et liens disponibles, à identifiants stables (ceux du corpus v2 quand ils existent)."""

    def __init__(self, mode):
        self.mode = mode
        self.milestones, self.decimal, self.links, self.gaps = {}, {}, {}, []

    def ok(self, rec):
        return rec.get("visibility") in ALLOWED[self.mode]

    def add_v2(self, path):
        files, coll = read_lot(path)
        sources = {s["id"]: s for s in coll("sources.json")}
        self.v2_atlases = {a["id"]: a for a in coll("atlases.json")}
        self.v2_manifest = hashlib.sha256(files["manifest.json"]).hexdigest()
        for c in coll("contributions.json"):
            if not self.ok(c):
                continue
            date, dec = parse_date(c)
            m = {"id": c["id"], "label": c["title"], "summary": c["summary"], "authors": c["authors"],
                 "date": date, "discipline": c["discipline"], "origin": "corpus v2", "status": c["visibility"]}
            ref = original_reference(c["source_ids"], sources)
            if ref:
                m["reference"] = ref
            else:
                self.gaps.append(f"{c['id']} : pas de référence originale publique")
            self.milestones[c["id"]], self.decimal[c["id"]] = m, dec
        for r in coll("relations.json"):
            if self.ok(r):
                self.add_link(r["id"], r["source"], r["target"], r["type"], r.get("justification", ""), "corpus v2")

    def add_discoveries(self, path):
        files, coll = read_lot(path)
        self.alias = {}
        for d in coll("discoveries.json"):
            if not self.ok(d):
                continue
            mapped = next((m for m in d["maps_to"] if m in self.milestones and m.startswith("C")), None)
            if mapped:                       # même travail : identifiant stable du corpus v2
                self.alias[d["id"]] = mapped
                continue
            ref = {k: v for k, v in d["reference"].items() if k in ("title", "url", "locator")}
            m = {"id": d["id"], "label": d["name"], "summary": d["summary"], "authors": d["authors"],
                 "date": {"year": d["year"], "precision": d.get("date_precision", "year"), "kind": "publication"},
                 "discipline": d["discipline"], "origin": "lot de découvertes 01", "status": d["visibility"],
                 "reference": ref}
            self.milestones[d["id"]], self.decimal[d["id"]] = m, d["year"] + 0.5
        for x in coll("links.json"):
            s, t = self.alias.get(x["source"], x["source"]), self.alias.get(x["target"], x["target"])
            if s in self.milestones and t in self.milestones:
                self.add_link(x["id"], s, t, x["type"], x["justification"], "lot de découvertes 01")

    def add_link(self, lid, s, t, typ, just, origin):
        if typ not in EVIDENCE:
            raise BuildError(f"{lid} : prédicat inconnu {typ}")
        key = (s, t, typ)
        if key not in self.links:            # même assertion dans deux lots : une seule fois
            self.links[key] = {"id": lid, "source": s, "target": t, "type": typ, "evidence": EVIDENCE[typ],
                               "justification": just, "origin": origin}


def ancestors(target, links):
    """Antécédents transitifs par filiation documentée (dépendance, influence) ou antériorité."""
    parents = {}
    for l in links:
        if l["type"] == "DEPENDS_ON":
            parents.setdefault(l["source"], set()).add(l["target"])
        elif l["type"] in ("INFLUENCES", "PRECEDES"):
            parents.setdefault(l["target"], set()).add(l["source"])
    seen, todo = set(), [target]
    while todo:
        for p in parents.get(todo.pop(), ()):
            if p not in seen and p != target:
                seen.add(p); todo.append(p)
    return seen


def build_genealogy(recipe, corpus):
    target = recipe["target"]
    if target not in corpus.milestones:
        raise BuildError(f"{recipe['id']} : cible {target} absente ou non visible")
    t_dec = corpus.decimal[target]
    rule = recipe["selection"]
    if rule["kind"] == "disciplines_before_target":
        fams = {b["discipline"] for b in recipe["branches"]}
        picked = {i for i, m in corpus.milestones.items()
                  if i != target and m["discipline"] in fams and corpus.decimal[i] < t_dec
                  and m["origin"] in rule.get("origins", [m["origin"]])}
    elif rule["kind"] == "documented_ancestors":
        picked = ancestors(target, corpus.links.values())
    else:
        raise BuildError(f"{recipe['id']} : règle inconnue {rule['kind']}")
    after = sorted(i for i in picked if corpus.decimal[i] >= t_dec)
    if after:
        raise BuildError(f"{recipe['id']} : jalons postérieurs à la cible {after}")
    branches, placed = [], set()
    specs = recipe.get("branches") or [{"id": d, "label": d, "discipline": d}
                                       for d in sorted({corpus.milestones[i]["discipline"] for i in picked})]
    for b in specs:
        ids = sorted((i for i in picked if corpus.milestones[i]["discipline"] == b["discipline"]),
                     key=lambda i: (corpus.decimal[i], i))
        placed |= set(ids)
        branches.append({"id": b["id"], "label": b["label"], "milestones": ids})
    unplaced = sorted(picked - placed)
    if unplaced:
        raise BuildError(f"{recipe['id']} : jalons sans branche {unplaced}")
    nodes = picked | {target}
    links = sorted((dict(l) for l in corpus.links.values() if l["source"] in nodes and l["target"] in nodes),
                   key=lambda l: l["id"])
    tm = corpus.milestones[target]
    g = {"id": recipe["id"], "title": recipe["title"], "target": target, "status": recipe.get("status", "candidat"),
         "target_date": tm["date"], "selection_note": rule["note"], "branches": branches, "links": links}
    for k in ("question", "discipline", "scale"):
        if recipe.get(k):
            g[k] = recipe[k]
    empty = [b["label"] for b in branches if not b["milestones"]]
    gaps = [f"{recipe['id']} : branche sans jalon qualifié : {e}" for e in empty]
    gaps += [f"{recipe['id']} : {i} sans référence originale" for i in sorted(nodes) if "reference" not in corpus.milestones[i]]
    return g, nodes, gaps


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode()


def load_decision(path):
    d = json.loads(Path(path).read_text())
    if d.get("schema") != "genealogy-publication-decision/1" or d.get("status") != "APPROVED" \
            or d.get("apply_allowed") is not True or not d.get("approved_by") or not d.get("approved_at"):
        raise BuildError("décision de publication non approuvée : rien n'est publié")
    return set(d["genealogies"])


def build(a):
    corpus = Corpus(a.mode)
    corpus.add_v2(a.v2)
    if a.discoveries:
        corpus.add_discoveries(a.discoveries)
    recipes = [json.loads(p.read_text()) for p in sorted(Path(a.recipes).glob("*.json"))]
    approved = None
    if a.mode == "publish":
        if a.fixtures:
            raise BuildError("les données fictives ne sont jamais publiées")
        if not a.decision:
            raise BuildError("mode publish : une décision approuvée est requise")
        approved = load_decision(a.decision)
        recipes = [r for r in recipes if r["id"] in approved]
    genealogies, used, gaps = [], set(), []
    for r in recipes:
        g, nodes, gg = build_genealogy(r, corpus)
        genealogies.append(g); used |= nodes; gaps += gg
    milestones = {i: corpus.milestones[i] for i in sorted(used)}
    if a.fixtures:
        fx = json.loads(Path(a.fixtures).read_text())
        if fx.get("fictive") is not True:
            raise BuildError("le fichier de données fictives doit porter fictive: true")
        for m in fx["milestones"]:
            if not m["id"].startswith("FX"):
                raise BuildError("identifiants fictifs : préfixe FX obligatoire")
            milestones[m["id"]] = dict(m, status="fictif", origin="données fictives de test")
        for g in fx["genealogies"]:
            genealogies.append(dict(g, status="fictif"))
    for g in genealogies:                         # jalon qui est lui-même la cible d'une généalogie
        for m in [g["target"]] + [i for b in g["branches"] for i in b["milestones"]]:
            if m not in milestones:
                raise BuildError(f"{g['id']} : jalon {m} absent")
    data = {"genealogies": sorted(genealogies, key=lambda g: g["id"]), "milestones": milestones}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    body = canonical(data)
    (out / "genealogies.json").write_bytes(body)
    manifest = {"schema": "genealogies/1", "mode": a.mode, "v2_manifest_sha256": corpus.v2_manifest,
                "counts": {"genealogies": len(genealogies), "milestones": len(milestones)},
                "sha256": {"genealogies.json": hashlib.sha256(body).hexdigest()},
                "fixtures": bool(a.fixtures)}
    (out / "manifest.json").write_bytes(canonical(manifest))
    return manifest, gaps


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--recipes", required=True)
    p.add_argument("--v2", required=True)
    p.add_argument("--discoveries")
    p.add_argument("--fixtures")
    p.add_argument("--mode", choices=["preview", "publish"], default="preview")
    p.add_argument("--decision")
    p.add_argument("--out", required=True)
    p.add_argument("--gaps", help="fichier où écrire les lacunes de données (hors site)")
    a = p.parse_args(argv)
    try:
        manifest, gaps = build(a)
    except (BuildError, KeyError, ValueError) as e:
        print(f"refus : {e}", file=sys.stderr)
        return 2
    if a.gaps:
        Path(a.gaps).write_text("\n".join(gaps) + "\n")
    print(json.dumps({"manifest": manifest["counts"], "mode": manifest["mode"], "lacunes": len(gaps)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
