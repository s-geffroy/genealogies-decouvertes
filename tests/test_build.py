"""Construction des données des frises : règles, exclusions, refus (bibliothèque standard)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

G = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(G / "tools"))
import build  # noqa: E402

V2 = "/specs/archives/atlas_handoff_20261202_v2.zip"
DEC = "/specs/archives/decouvertes_lot01_20261203.zip"


def run(*extra, fixtures=True, mode="preview", recipes=None):
    t = tempfile.mkdtemp()
    args = ["--recipes", str(recipes or G / "recipes"), "--v2", V2, "--discoveries", DEC, "--mode", mode, "--out", t,
            "--gaps", f"{t}/gaps.txt", *extra]
    if fixtures:
        args += ["--fixtures", str(G / "fixtures/demo_fictive.json")]
    code = build.main(args)
    data = json.loads((Path(t) / "genealogies.json").read_text()) if code == 0 else None
    return code, data, t


class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, cls.d, cls.t = run()
        cls.g = {g["id"]: g for g in cls.d["genealogies"]}

    def test_genealogies_et_jalons(self):
        self.assertEqual(self.code, 0)
        self.assertEqual(sorted(self.g), ["FIX-A", "FIX-B", "emc2", "gpt", "poynting"])
        e = self.g["emc2"]
        self.assertEqual(e["target"], "C03")
        self.assertEqual([b["label"] for b in e["branches"]], ["Mathématiques", "Mouvement et relativité", "Lumière",
                                                              "Électromagnétisme", "Énergie", "Masse et matière"])
        self.assertEqual({b["id"]: b["milestones"] for b in e["branches"]},
                         {"maths": [], "mouvement": ["C09", "C02"], "lumiere": ["C08"], "em": ["C04", "C05"],
                          "energie": ["C06", "C07"], "masse": ["C01"]})
        self.assertEqual(e["target_date"], {"year": 1905, "month": 11, "day": 21, "precision": "day",
                                            "kind": "publication", "received": "1905-09-27"})

    def test_rien_apres_la_cible_et_rien_d_interne(self):
        e = self.g["emc2"]
        ids = {i for b in e["branches"] for i in b["milestones"]}
        self.assertFalse(ids & {"C10", "C11", "C12", "C13", "C14", "C15"})     # familles absentes ou après 1905
        blob = (Path(self.t) / "genealogies.json").read_text()
        for bad in ("R14", "internal_only", "drive", "sha256\": \"", "access_status", "rights", "qualification", "EC-", "OPS-"):
            self.assertNotIn(bad, blob, bad)
        self.assertEqual(sorted(l["id"] for l in e["links"]), ["R01", "R02", "R03", "R04"])

    def test_identifiants_stables_partages(self):
        self.assertIn("C04", self.g["poynting"]["branches"][0]["milestones"])     # même Maxwell que dans E = mc²
        self.assertEqual(self.g["poynting"]["target"], "C05")
        self.assertNotIn("DEC004", self.d["milestones"]); self.assertNotIn("DEC005", self.d["milestones"])
        self.assertEqual(self.g["gpt"]["branches"][0]["milestones"], ["DEC017"])

    def test_une_reference_originale_par_jalon(self):
        for i, m in self.d["milestones"].items():
            if m.get("status") == "fictif":
                continue
            self.assertIn("reference", m, i)
            self.assertTrue(m["reference"]["url"].startswith("https://"), i)
        self.assertEqual(self.d["milestones"]["C06"]["reference"].get("note"), "notice du texte d'origine")

    def test_evidence_et_orientation(self):
        ev = {l["id"]: (l["source"], l["target"], l["evidence"]) for l in self.g["emc2"]["links"]}
        self.assertEqual(ev["R03"], ("C03", "C02", "dependance"))      # orientation stockée conservée
        self.assertEqual(ev["R04"], ("C01", "C03", "anteriorite"))
        self.assertEqual(ev["R01"][2], "influence")

    def test_lacunes_signalees(self):
        self.assertIn("emc2 : branche sans jalon qualifié : Mathématiques", Path(self.t, "gaps.txt").read_text())

    def test_publish_refuse_sans_decision_et_sans_fictif(self):
        self.assertEqual(run(mode="publish")[0], 2)                                  # fixtures refusées
        self.assertEqual(run(mode="publish", fixtures=False)[0], 2)                 # pas de décision
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"schema": "genealogy-publication-decision/1", "status": "PROPOSED_NOT_AUTHORIZED",
                       "apply_allowed": False, "genealogies": ["emc2"]}, f)
        self.assertEqual(run("--decision", f.name, mode="publish", fixtures=False)[0], 2)
        # décision approuvée fictive (test) : les objets restent public_candidate -> cible invisible -> refus
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"schema": "genealogy-publication-decision/1", "status": "APPROVED", "apply_allowed": True,
                       "approved_by": "TEST", "approved_at": "2026-12-03", "genealogies": ["emc2"]}, f)
        self.assertEqual(run("--decision", f.name, mode="publish", fixtures=False)[0], 2)

    def test_fictif_marque_et_prefixe(self):
        for g in ("FIX-A", "FIX-B"):
            self.assertEqual(self.g[g]["status"], "fictif")
        self.assertTrue(all(m["status"] == "fictif" for i, m in self.d["milestones"].items() if i.startswith("FX")))
        bad = json.loads((G / "fixtures/demo_fictive.json").read_text()); bad["milestones"][0]["id"] = "C99"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(bad, f)
        self.assertEqual(build.main(["--recipes", str(G / "recipes"), "--v2", V2, "--out", tempfile.mkdtemp(), "--fixtures", f.name]), 2)

    def test_recette_avec_jalon_posterieur_refusee(self):
        with tempfile.TemporaryDirectory() as r:
            Path(r, "x.json").write_text(json.dumps({"id": "x", "title": "x", "target": "C01", "branches": [
                {"id": "a", "label": "a", "discipline": "Masse et matière"}],
                "selection": {"kind": "disciplines_before_target", "note": "n"}}))
            self.assertEqual(run(recipes=r, fixtures=False)[0], 0)        # rien avant 1900 en masse : branche vide, accepté
            Path(r, "x.json").write_text(json.dumps({"id": "x", "title": "x", "target": "C99", "selection": {"kind": "documented_ancestors", "note": "n"}}))
            self.assertEqual(run(recipes=r, fixtures=False)[0], 2)


if __name__ == "__main__":
    unittest.main()
