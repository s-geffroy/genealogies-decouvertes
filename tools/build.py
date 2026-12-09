#!/usr/bin/env python3
"""Construit les données des frises généalogiques (site statique) à partir des lots.

Bibliothèque standard uniquement. Aucune donnée scientifique n'est créée ici :
les jalons, dates, auteurs, références et liens viennent des lots fournis par
l'équipe scientifique ; les « recettes » ne font que choisir une cible, ses
branches (familles) et une règle de sélection explicite.

  python build.py --recipes DIR --v2 LOT.zip --discoveries LOT01.zip [--discoveries LOT02.zip ...]
                  --out DIR [--mode preview|publish] [--decision FILE] [--fixtures FILE]
                  [--wikipedia FILE|LOT.zip ...] [--dates FILE ...]

Les lots de découvertes sont lus dans l'ordre (lot additif après sa base) et les
liens sont résolus sur leur union.

- preview : objets public_candidate ou public ; fixtures fictives permises.
- publish : uniquement les généalogies listées dans une décision APPROVED, objets
  `public` seulement dans les lots, jamais de fixtures.
Sortie : genealogies.json (généalogies + jalons) et manifest.json (empreintes).
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ALLOWED = {"preview": {"public_candidate", "public"}, "publish": {"public"}}
# Classe de preuve affichée pour chaque prédicat (les 8 du projet).
EVIDENCE = {"DEPENDS_ON": "dependance", "INFLUENCES": "influence", "PRECEDES": "anteriorite",
            "GENERALIZES": "rapprochement", "SUPPORTS": "rapprochement", "ANALOGOUS_TO": "rapprochement",
            "EQUIVALENT_TO": "rapprochement", "CONTRADICTS": "contradiction"}
STRENGTH = {"influence": 3, "dependance": 3, "rapprochement": 2, "contradiction": 2, "anteriorite": 1}


KINDS = {"decouverte", "invention", "service"}        # nature de la cible d'une frise
PRECISION = {"approximate": "approx", "approx": "approx", "year": "year", "day": "day", "month": "month"}
WIKI = re.compile(r"^https://(fr|en)\.wikipedia\.org/wiki/[^\s?#]+$")


class BuildError(Exception):
    pass


def read_lot(path):
    path = Path(path)
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if not n.endswith("/")]
            files = {n.rsplit("/", 1)[-1]: z.read(n) for n in names}
            if len(files) != len(names):
                raise BuildError(f"{path.name} : deux fichiers de même nom dans l'archive")
    else:
        files = {p.name: p.read_bytes() for p in path.iterdir() if p.is_file()}
    if "manifest.json" not in files:
        raise BuildError(f"{path.name} : manifest.json manquant")
    man = json.loads(files["manifest.json"])
    shas = {}
    for name, sha in (man.get("sha256") or man.get("files") or {}).items():
        shas[name] = sha.get("sha256") if isinstance(sha, dict) else sha
    for name, sha in shas.items():           # chaque fichier du manifeste : présent et conforme
        if name not in files:
            raise BuildError(f"{path.name} : {name} listé au manifeste mais absent")
        if not sha or hashlib.sha256(files[name]).hexdigest() != sha:
            raise BuildError(f"{path.name} : empreinte non conforme pour {name}")

    def coll(name):
        if name not in shas:                 # un fichier lu doit être couvert par le manifeste
            raise BuildError(f"{path.name} : {name} absent du manifeste")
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

    def __init__(self, mode, promoted=()):
        self.mode = mode
        self.promoted = set(promoted)       # objets nommés par une décision de publication approuvée
        self.milestones, self.decimal, self.links, self.gaps, self.alias = {}, {}, {}, [], {}

    def ok(self, rec):
        if self.mode == "publish" and rec.get("id") in self.promoted and rec.get("visibility") == "public_candidate":
            return True                     # promu par l'utilisateur, objet par objet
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
        origin = Path(path).stem
        for d in coll("discoveries.json"):
            mapped = next((m for m in d["maps_to"] if m in self.milestones and m.startswith("C")), None)
            if mapped:                       # même travail : identifiant stable du corpus v2, visible ou non
                self.alias[d["id"]] = mapped     # selon son propre statut, quel que soit celui de la fiche
                continue
            if d.get("visibility") == "public":
                raise BuildError(f"{origin} : {d['id']} marqué public ; un lot ne rend rien public, la décision le fait")
            if not self.ok(d):
                continue
            ref = {k: v for k, v in d["reference"].items() if k in ("title", "url", "locator")}
            m = {"id": d["id"], "label": d["name"], "summary": d["summary"], "authors": d["authors"],
                 "date": {"year": d["year"], "precision": PRECISION[d.get("date_precision", "year")], "kind": "publication"},
                 "discipline": d["discipline"], "origin": origin, "status": d["visibility"],
                 "reference": ref}
            if d.get("short"):                   # nom court affiché, quand le dernier mot du nom ne convient pas
                m["short"] = d["short"]
            self.milestones[d["id"]], self.decimal[d["id"]] = m, d["year"] + 0.5
        for x in coll("links.json"):
            s, t = self.alias.get(x["source"], x["source"]), self.alias.get(x["target"], x["target"])
            if self.mode == "publish" and x["id"] not in self.promoted:
                continue                    # lien de lot : publié seulement s'il est nommé dans la décision
            if s in self.milestones and t in self.milestones:
                self.add_link(x["id"], s, t, x["type"], x["justification"], origin)
            else:
                self.gaps.append(f"{x['id']} : extrémité non visible ou inconnue ({x['source']} -> {x['target']})")

    def resolve(self, i):
        return self.alias.get(i, i)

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
    elif rule["kind"] == "explicit":           # familles et jalons choisis par l'équipe scientifique
        picked, seen = set(), set()
        for b in recipe["branches"]:
            b["members"] = [corpus.resolve(i) for i in b["milestones"]]
            for i in b["members"]:
                if i not in corpus.milestones:
                    raise BuildError(f"{recipe['id']} : jalon {i} absent ou non visible")
                if i in seen or i == target:
                    raise BuildError(f"{recipe['id']} : jalon {i} en double ou égal à la cible")
                seen.add(i)
            picked |= set(b["members"])
    else:
        raise BuildError(f"{recipe['id']} : règle inconnue {rule['kind']}")
    def year_only(i):
        return corpus.milestones[i]["date"].get("precision") in ("year", "approx")
    # même année que la cible, dates connues à l'année seulement : l'ordre n'est pas établi, admis et signalé
    same_year = sorted(i for i in picked if corpus.decimal[i] == t_dec and year_only(i) and year_only(target))
    after = sorted(i for i in picked if corpus.decimal[i] >= t_dec and i not in same_year)
    if after:
        raise BuildError(f"{recipe['id']} : jalons postérieurs à la cible {after}")
    branches, placed = [], set()
    specs = recipe.get("branches") or [{"id": d, "label": d, "discipline": d}
                                       for d in sorted({corpus.milestones[i]["discipline"] for i in picked})]
    for b in specs:
        pool = b["members"] if "members" in b else [i for i in picked if corpus.milestones[i]["discipline"] == b["discipline"]]
        ids = sorted(pool, key=lambda i: (corpus.decimal[i], i))
        placed |= set(ids)
        branches.append({"id": b["id"], "label": b["label"], "milestones": ids})
    unplaced = sorted(picked - placed)
    if unplaced:
        raise BuildError(f"{recipe['id']} : jalons sans branche {unplaced}")
    assoc = [corpus.resolve(i) for i in recipe.get("associated", [])]
    for i in assoc:
        if i not in corpus.milestones or i in picked:
            raise BuildError(f"{recipe['id']} : contribution associée {i} absente ou déjà dans une famille")
    nodes = picked | {target} | set(assoc)
    links = sorted((dict(l) for l in corpus.links.values() if l["source"] in nodes and l["target"] in nodes),
                   key=lambda l: l["id"])
    tm = corpus.milestones[target]
    g = {"id": recipe["id"], "title": recipe["title"], "target": target, "status": recipe.get("status", "candidat"),
         "target_date": tm["date"], "selection_note": rule["note"], "branches": branches, "links": links}
    if assoc:
        g["associated"] = assoc
    for k in ("question", "discipline", "scale", "kind"):
        if recipe.get(k):
            g[k] = recipe[k]
    if g.get("kind", "decouverte") not in KINDS:
        raise BuildError(f"{recipe['id']} : type inconnu {g['kind']!r}")
    empty = [b["label"] for b in branches if not b["milestones"]]
    gaps = [f"{recipe['id']} : branche sans jalon qualifié : {e}" for e in empty]
    gaps += [f"{recipe['id']} : {i} de la même année que la cible (ordre non établi)" for i in same_year]
    gaps += [f"{recipe['id']} : {i} sans référence originale" for i in sorted(nodes) if "reference" not in corpus.milestones[i]]
    n = len(picked)
    if n < 5:
        gaps.append(f"{recipe['id']} : frise peu dense ({n} jalon{'s' if n > 1 else ''})")
    if recipe.get("editorial_notes"):
        gaps.append(f"{recipe['id']} : note éditoriale : {recipe['editorial_notes']}")
    return g, nodes, gaps


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode()


def load_decision(path, trial=False):
    """Décision de publication. En essai (--trial), une proposition non approuvée est lue pour
    construire un aperçu privé de la version publique, marqué comme tel dans le manifeste."""
    d = json.loads(Path(path).read_text())
    if not isinstance(d, dict) or d.get("schema") != "genealogy-publication-decision/1":
        raise BuildError("décision : schéma inattendu")
    for k in ("objects", "genealogies"):
        if not isinstance(d.get(k), list) or not all(isinstance(x, str) for x in d[k]):
            raise BuildError(f"décision : {k} doit être une liste d'identifiants")
    if d.get("wikipedia") is not None and not isinstance(d["wikipedia"], dict):
        raise BuildError("décision : wikipedia doit être un objet")
    if not trial and (d.get("status") != "APPROVED" or d.get("apply_allowed") is not True
                      or not d.get("approved_by") or not d.get("approved_at")):
        raise BuildError("décision de publication non approuvée : rien n'est publié")
    res = d.get("reserves") or {}
    if not isinstance(res, dict) or any(not isinstance(t, str) or not t.strip() for t in res.values()):
        raise BuildError("décision : réserves mal formées")
    if set(res) - set(d.get("objects", [])):
        raise BuildError(f"décision : réserve sur un objet non publié {sorted(set(res) - set(d['objects']))}")
    ver = d.get("verification") or {}      # niveau de vérification de la référence, tiré de la qualification des lots
    if not isinstance(ver, dict) or any(not isinstance(t, str) or not t.strip() for t in ver.values()):
        raise BuildError("décision : vérifications mal formées")
    if set(ver) - set(d.get("objects", [])):
        raise BuildError(f"décision : vérification sur un objet non publié {sorted(set(ver) - set(d['objects']))}")
    return d


def apply_dates(corpus, doc):
    """Précise au mois ou au jour la date d'une fiche (proposition de l'équipe scientifique).

    Les lots ne sont pas modifiés. Refus si la date actuelle n'est pas celle attendue ou si
    l'année change : une qualification précise une date, elle ne la corrige pas en silence."""
    if doc.get("schema") != "date-qualification-proposal/1":
        raise BuildError("dates : schéma inattendu")
    for u in doc["updates"]:
        i = corpus.resolve(u["id"])
        if i not in corpus.milestones:
            if corpus.mode == "publish":
                continue                    # objet non publié : sa date n'a pas à être précisée ici
            raise BuildError(f"dates : {u['id']} inconnu")
        cur = corpus.milestones[i]["date"]
        exp = u.get("expected")
        if exp and (cur["year"] != exp["year"] or cur["precision"] != PRECISION[exp["date_precision"]]):
            raise BuildError(f"dates : {u['id']} ne correspond pas à la date attendue")
        prec, pub = u["proposed"]["date_precision"], u["proposed"]["publication_date"]
        if prec == "day":
            d = datetime.date.fromisoformat(pub)
            date, dec = {"year": d.year, "month": d.month, "day": d.day}, d.year + (d.timetuple().tm_yday - 0.5) / 366
        elif prec == "month":
            y, mo = map(int, pub.split("-"))
            if not 1 <= mo <= 12:
                raise BuildError(f"dates : {u['id']} mois invalide")
            date, dec = {"year": y, "month": mo}, y + (mo - 0.5) / 12
        else:
            raise BuildError(f"dates : {u['id']} précision {prec!r} non gérée")
        if date["year"] != cur["year"]:
            raise BuildError(f"dates : {u['id']} changerait d'année ({cur['year']} -> {date['year']})")
        corpus.milestones[i] = dict(corpus.milestones[i], date=dict(cur, precision=prec, **date))
        corpus.decimal[i] = dec


def build(a):
    decision = None
    if a.mode == "publish":
        if a.fixtures:
            raise BuildError("les données fictives ne sont jamais publiées")
        if not a.decision:
            raise BuildError("mode publish : une décision approuvée est requise")
        decision = load_decision(a.decision, a.trial)
    elif a.trial:
        raise BuildError("--trial ne s'emploie qu'en mode publish")
    corpus = Corpus(a.mode, (decision or {}).get("objects", []))
    corpus.add_v2(a.v2)
    lot_dirs = lots_in(a.lots_dir) if a.lots_dir else []
    for lot in (a.discoveries or []) + [str(d) for d in lot_dirs]:
        corpus.add_discoveries(lot)
    for f in a.dates or []:
        apply_dates(corpus, json.loads(Path(f).read_text()))
    wiki = {}
    wikis = (a.wikipedia or []) + [str(d / "wikipedia.json") for d in lot_dirs if (d / "wikipedia.json").exists()]
    for w in wikis:                           # dans l'ordre : un lot ultérieur complète, null n'efface pas
        raw = read_lot(w)[0]["wikipedia.json"] if w.endswith(".zip") else Path(w).read_bytes()
        if not w.endswith(".zip") and Path(w).parent.joinpath("manifest.json").exists():
            read_lot(Path(w).parent)[1]("wikipedia.json")   # wikipedia.json d'un lot : couvert par son manifeste
        wiki |= {i: u for i, u in json.loads(raw).items() if u is not None or i not in wiki}
    wiki = {i: u for i, u in wiki.items() if u is not None}      # null : pas d'article
    for i, url in wiki.items():
        if not WIKI.match(url):
            raise BuildError(f"{i} : lien Wikipédia refusé {url!r}")
    recipes = [json.loads(p.read_text()) for p in sorted(Path(a.recipes).glob("*.json"))]
    for k in ("id", "target"):                # une frise par identifiant et par cible
        seen = [r.get(k) for r in recipes]
        dup = sorted({x for x in seen if seen.count(x) > 1})
        if dup:
            raise BuildError(f"recettes : {k} en double {dup}")
    if decision:
        missing = sorted(set(decision["genealogies"]) - {r["id"] for r in recipes})
        if missing:
            raise BuildError(f"décision : frises sans recette {missing}")
        recipes = [r for r in recipes if r["id"] in set(decision["genealogies"])]
        # n'est publié qu'un lien Wikipédia approuvé tel quel dans la décision
        wiki = {i: u for i, u in wiki.items() if (decision.get("wikipedia") or {}).get(i) == u}
    genealogies, used, gaps = [], set(), []
    for r in recipes:
        g, nodes, gg = build_genealogy(r, corpus)
        genealogies.append(g); used |= nodes; gaps += gg
    milestones = {i: corpus.milestones[i] for i in sorted(used)}
    for i, url in wiki.items():
        i = corpus.resolve(i)
        if i in milestones:
            milestones[i] = dict(milestones[i], wikipedia=url)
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
    if decision:                                  # export public : statut public, rien sur l'origine interne
        res = decision.get("reserves") or {}      # réserve de l'équipe scientifique, affichée telle quelle
        ver = decision.get("verification") or {}
        with_res = lambda o: dict(o, reserve=res[o["id"]]) if o["id"] in res else o
        with_ver = lambda o: dict(o, verification=ver[o["id"]]) if o["id"] in ver else o
        milestones = {i: with_ver(with_res({k: v for k, v in dict(m, status="public").items() if k != "origin"}))
                      for i, m in milestones.items()}
        genealogies = [dict(g, status="public", links=[with_res({k: v for k, v in l.items() if k != "origin"}) for l in g["links"]])
                       for g in genealogies]
    data = {"genealogies": sorted(genealogies, key=lambda g: g["id"]), "milestones": milestones}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    body = canonical(data)
    (out / "genealogies.json").write_bytes(body)
    manifest = {"schema": "genealogies/1", "mode": a.mode, **({} if decision else {"v2_manifest_sha256": corpus.v2_manifest}),
                "counts": {"genealogies": len(genealogies), "milestones": len(milestones)},
                "sha256": {"genealogies.json": hashlib.sha256(body).hexdigest()},
                "fixtures": bool(a.fixtures), **({"trial": True} if a.trial else {})}
    for k in ("scope_notice", "credit", "license"):            # portée, crédit et licence décidés par l'utilisateur
        if decision and decision.get(k):
            manifest[k] = decision[k]
    (out / "manifest.json").write_bytes(canonical(manifest))
    return manifest, gaps


def lots_in(root):
    """Lots d'un dossier (lotNNN_nom/), dans l'ordre numérique : un lot ultérieur complète ou remplace."""
    dirs = [d for d in Path(root).iterdir() if d.is_dir() and re.fullmatch(r"lot\d+_[a-z0-9_]+", d.name)]
    return sorted(dirs, key=lambda d: int(re.match(r"lot(\d+)", d.name).group(1)))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--recipes", required=True)
    p.add_argument("--v2", required=True)
    p.add_argument("--discoveries", action="append", help="lot de découvertes ; répéter, base d'abord")
    p.add_argument("--lots-dir", help="dossier de lots lotNNN_nom/ : chacun est lu après les --discoveries, "
                   "dans l'ordre numérique, avec son wikipedia.json s'il existe")
    p.add_argument("--wikipedia", action="append",
                   help="correspondance {jalon: URL Wikipédia} (JSON, ou lot .zip contenant wikipedia.json) ; répéter")
    p.add_argument("--dates", action="append", help="qualification de dates (date-qualification-proposal/1) ; répéter")
    p.add_argument("--fixtures")
    p.add_argument("--mode", choices=["preview", "publish"], default="preview")
    p.add_argument("--decision")
    p.add_argument("--trial", action="store_true", help="publish : aperçu privé d'une décision non approuvée")
    p.add_argument("--out", required=True)
    p.add_argument("--gaps", help="fichier où écrire les lacunes de données (hors site)")
    a = p.parse_args(argv)
    try:
        manifest, gaps = build(a)
    except (BuildError, KeyError, ValueError, TypeError, OSError, zipfile.BadZipFile) as e:
        print(f"refus : {e}", file=sys.stderr)
        return 2
    if a.gaps:
        Path(a.gaps).write_text("\n".join(gaps) + "\n")
    print(json.dumps({"manifest": manifest["counts"], "mode": manifest["mode"], "lacunes": len(gaps)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
