"""Frises dans un vrai navigateur (Chromium headless), sur l'aperçu servi par `app`."""
import json
import os
import re
import unittest
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SITE_URL", "http://app:8080/")
OUT = Path(os.environ.get("EVIDENCE_DIR", "/tmp/evidence"))
SITE = Path("/g/site")


def served(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return r.read()


def data(prefix=""):
    """Données servies (aperçu ou version publique) : les comptes attendus en dérivent, rien n'est codé en dur."""
    return json.loads(served(f"{prefix}data/genealogies.json")), json.loads(served(f"{prefix}data/manifest.json"))


class Frise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # le navigateur teste l'image servie par « app » : elle doit être celle du disque (sinon : sudo appctl rebuild)
        stale = [f for f in ("app.js", "style.css", "data/manifest.json", "apercu/data/manifest.json")
                 if (SITE / f).exists() and served(f) != (SITE / f).read_bytes()]
        if stale:
            raise unittest.SkipTest(f"image app périmée pour {stale} : lancer sudo appctl rebuild avant les tests")
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        OUT.mkdir(parents=True, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop()

    def setUp(self):
        self.ctxs = []

    def tearDown(self):
        # en cas d'échec : trace Playwright et capture de chaque page, pour diagnostiquer sans rejouer
        res = self._outcome.result
        failed = any(t is self for t, _ in res.errors + res.failures)
        for i, ctx in enumerate(self.ctxs):
            if failed:
                for j, pg in enumerate(ctx.pages):
                    pg.screenshot(path=str(OUT / f"echec_{self._testMethodName}_{i}_{j}.png"), full_page=True)
                ctx.tracing.stop(path=str(OUT / f"echec_{self._testMethodName}_{i}.zip"))
            else:
                ctx.tracing.stop()
            ctx.close()

    def page(self, **kw):
        ctx = self.browser.new_context(**({"viewport": {"width": 1440, "height": 1000}} | kw))
        ctx.tracing.start(screenshots=True, snapshots=True)
        self.ctxs.append(ctx)
        p = ctx.new_page()
        p.requests, p.errors = [], []
        p.on("request", lambda r: p.requests.append(r.url))
        p.on("console", lambda m: m.type == "error" and p.errors.append(m.text))
        p.on("pageerror", lambda e: p.errors.append(str(e)))
        return p

    def frise(self, gid, p=None, **kw):
        p = p or self.page(**kw)
        p.goto(f"{BASE}#/g/{gid}"); p.wait_for_selector("#svg .target")
        return p

    def test_accueil_catalogue(self):
        d, _ = data()
        p = self.page()
        p.goto(BASE); p.wait_for_selector("#catalog .entries a")
        self.assertEqual(p.locator("#catalog .entries a").count(), len(d["genealogies"]))
        cat = p.locator("#catalog").inner_text()
        for disc in ("Physique", "Biologie", "Médecine", "Économie", "Sciences de la Terre", "Mathématiques"):
            self.assertIn(disc, cat)
        years = [int(re.search(r"-?\d+", y.inner_text()).group()) for y in p.locator("#catalog > .entries .year").all()]
        self.assertEqual(years, sorted(years))                                   # le catalogue est une chronologie
        self.assertEqual(p.locator("#catalog .sig").count(), len(d["genealogies"]))   # une signature par généalogie
        self.assertIn("données fictives", p.locator("#catalog").inner_text())
        self.assertEqual(p.errors, [])
        p.screenshot(path=str(OUT / "accueil.png"), full_page=True)

    def test_accueil_recherche_annoncee(self):
        p = self.page()
        p.goto(BASE); p.wait_for_selector("#catalog .entries a")
        p.fill("#q", "transformer")
        self.assertEqual([a.inner_text() for a in p.locator("#catalog .entries a").all()], ["Préentraînement génératif (GPT)"])
        self.assertEqual(p.get_attribute("#q-found", "role"), "status")          # résultat annoncé aux lecteurs d'écran
        self.assertEqual(p.inner_text("#q-found"), "1 frise trouvée.")
        p.fill("#q", "")
        p.click("#catalog a:has-text('E = mc²')")
        p.wait_for_selector("#svg .target")
        self.assertEqual(p.evaluate("document.activeElement.id"), "g-title")      # le focus suit le changement de vue
        self.assertEqual(p.errors, [])

    def test_accueil_toute_la_ligne_ouvre_la_frise(self):
        p = self.page()
        p.goto(BASE); p.wait_for_selector("#catalog .entries a")
        p.locator("#catalog li:has-text('Calcul différentiel')").click(position={"x": 30, "y": 20})
        p.wait_for_function("location.hash === '#/g/calcul'")
        self.assertEqual(p.errors, [])

    def test_emc2_composition_familles_convergence(self):
        p = self.frise("emc2")
        fams = [t.text_content() for t in p.locator("#svg .fam").all()]
        self.assertEqual(fams, ["Mathématiques", "Mouvement et relativité", "Lumière", "Électromagnétisme", "Énergie", "Masse et matière"])
        self.assertEqual(p.locator("#svg .fam-line").count(), 6)
        self.assertEqual(p.locator("#svg .fam-line.empty").count(), 0)
        self.assertEqual(p.locator("#svg .ms").count(), 16)
        self.assertTrue(p.locator("#g-partial").is_hidden())
        # toutes les lignes finissent au point de la découverte
        tx = float(p.locator("#svg .target circle").get_attribute("cx")); ty = float(p.locator("#svg .target circle").get_attribute("cy"))
        for d in [x.get_attribute("d") for x in p.locator("#svg .fam-line").all()]:
            ex, ey = map(float, d.rsplit(" ", 1)[1].split(","))
            self.assertAlmostEqual(ex, tx, 3); self.assertAlmostEqual(ey, ty, 3)
        # ordre chronologique respecté sur l'axe
        ids = ("DEC019", "DEC022", "DEC020", "DEC021", "DEC023", "DEC006", "DEC025", "C06", "DEC024", "C07", "C04", "C05", "C08", "C01", "C09", "C02")
        xs = {i: float(p.locator(f'#svg .ms[data-id="{i}"] .dot').get_attribute("cx")) for i in ids}
        self.assertEqual(sorted(xs, key=xs.get), list(ids))
        self.assertIn("Euclide vers 300 av. J.-C.", p.locator('#svg .ms[data-id="DEC019"] .lbl').text_content())
        self.assertIn("none", p.locator('#svg .ms[data-id="DEC023"]').get_attribute("class"))     # Newton : aucune flèche
        self.assertLess(xs["C02"], tx)
        # marqueurs de preuve : C02 dépendance documentée (plein), C01 antériorité seule, C08 aucun lien
        self.assertIn("doc", p.locator('#svg .ms[data-id="C02"]').get_attribute("class"))
        self.assertIn("prior", p.locator('#svg .ms[data-id="C01"]').get_attribute("class"))
        self.assertIn("none", p.locator('#svg .ms[data-id="C08"]').get_attribute("class"))
        self.assertIn("21 novembre 1905", p.locator("#svg .target").text_content())
        self.assertIn("27 septembre 1905", p.locator("#svg .target").text_content())
        # libellés lisibles sans ouvrir de fiche : auteur + année + intitulé
        self.assertIn("Poynting 1884", p.locator('#svg .ms[data-id="C05"] .lbl').text_content())
        self.assertEqual(p.errors, [])
        p.screenshot(path=str(OUT / "frise_emc2.png"), full_page=True)

    def test_gpt_et_information_au_niveau_emc2(self):
        d, _ = data()
        G = {g["id"]: g for g in d["genealogies"]}
        for gid in ("gpt", "information", "adn", "evolution", "penicilline", "calcul", "economie", "chimie", "poynting", "expansion", "ocean"):
            n, fams = sum(len(b["milestones"]) for b in G[gid]["branches"]), len(G[gid]["branches"])
            p = self.frise(gid)
            self.assertEqual(p.locator("#svg .ms").count(), n)
            self.assertEqual(p.locator("#svg .fam-line").count(), fams)
            self.assertTrue(p.locator("#g-partial").is_hidden())
            svg = p.locator("#svg").bounding_box()
            for t in p.locator("#svg .target .t-title").all():                  # titre de la cible non coupé
                b = t.bounding_box(); self.assertLessEqual(b["x"] + b["width"], svg["x"] + svg["width"], gid)
            for fam, line in zip(p.locator("#svg .fam").all(), p.locator("#svg .fam-line").all()):
                start = float(line.get_attribute("d")[1:].split(",")[0])        # nom de famille avant sa ligne
                self.assertLessEqual(fam.bounding_box()["x"] + fam.bounding_box()["width"], svg["x"] + start, (gid, fam.text_content()))
            boxes = [b.bounding_box() for b in p.locator("#svg .ms .lbl").all()]
            for i, a in enumerate(boxes):
                for b in boxes[i + 1:]:
                    self.assertFalse(not (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or
                                          a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"]), (gid, a, b))
            # points d'une même famille séparés (couleur de la famille)
            dots = p.evaluate("""() => [...document.querySelectorAll('#svg .ms')].map(g => {
                const c = g.querySelector('.dot'); return [c.getAttribute('stroke'), +c.getAttribute('cx')]; })""")
            byband = {}
            for col, cx in dots: byband.setdefault(col, []).append(cx)
            for xs in byband.values():
                xs.sort(); self.assertTrue(all(b - a >= 11.9 for a, b in zip(xs, xs[1:])), (gid, xs))
            self.assertEqual(p.errors, [])
            p.screenshot(path=str(OUT / f"frise_{gid}_dense.png"), full_page=True)
        p = self.frise("calcul")                                              # libellé complet, sur deux lignes
        self.assertIn("Organisation déductive de lagéométrie", p.locator('#svg .ms[data-id="DEC019"] .lbl').text_content())   # 2 lignes, sans « … »

    def test_libelles_sans_collision(self):
        p = self.frise("emc2")
        boxes = [b.bounding_box() for b in p.locator("#svg .ms .lbl").all()]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                overlap = not (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or
                               a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"])
                self.assertFalse(overlap, (a, b))

    def test_fiche_une_reference_et_lien_vers_sa_genealogie(self):
        p = self.page()
        p.goto(f"{BASE}#/g/emc2/C05"); p.wait_for_selector("#card:not([hidden])")
        body = p.locator("#c-body")
        self.assertEqual(body.locator(".ref a[rel~=external]").count(), 1)      # une seule référence d'origine
        self.assertLessEqual(body.locator(".wiki a").count(), 1)
        txt = body.inner_text()
        self.assertIn("Poynting", txt); self.assertIn("Texte d’origine", txt)
        self.assertIn("influence attestée", txt)                      # R01 avec Maxwell
        p.wait_for_timeout(300); p.screenshot(path=str(OUT / "fiche_C05.png"))
        p.click("#c-body .go a:has-text('Ouvrir sa généalogie')")
        p.wait_for_function("location.hash === '#/g/poynting'")
        self.assertIn("Revenir à E = mc²", p.locator("#trail").inner_text())
        p.click("#trail a"); p.wait_for_function("location.hash === '#/g/emc2'")
        self.assertEqual(p.errors, [])

    def test_passer_d_une_genealogie_a_l_autre(self):
        p = self.frise("emc2")
        rel = p.locator("#g-rel").inner_text()
        for t in ("Remonter plus loin", "Calcul différentiel", "Flux d’énergie électromagnétique", "Chimie quantitative",
                  "Gravitation universelle", "Théorie électromagnétique"):
            self.assertIn(t, rel)                                                # les jalons qui ont leur propre généalogie
        nav = p.locator("#g-nav")
        prev = int(re.search(r"\d{4}", nav.locator(".prev").inner_text()).group()); nxt = int(re.search(r"\d{4}", nav.locator(".next").inner_text()).group())
        self.assertTrue(prev <= 1905 <= nxt, (prev, nxt))                            # voisines chronologiques de E = mc² (1905)
        p.click("#g-rel a:has-text('Calcul différentiel')"); p.wait_for_function("location.hash === '#/g/calcul'")
        self.assertIn("Revenir à E = mc²", p.locator("#trail").inner_text())
        self.assertIn("E = mc²", p.locator("#g-rel").inner_text())               # « figure dans »
        p.select_option("#g-select", "information"); p.wait_for_function("location.hash === '#/g/information'")
        self.assertIn("Préentraînement génératif", p.locator("#g-rel").inner_text())
        p.click("#g-nav .next"); p.wait_for_function("location.hash === '#/g/transistor'")      # 1948, après information
        self.assertEqual(p.errors, [])

    def test_apercu_prive_de_la_version_publique(self):
        p = self.page()
        p.goto(f"{BASE}apercu/#/g/emc2"); p.wait_for_selector("#svg .target")
        notice = p.locator("#notice").inner_text()
        ad, am = data("apercu/")
        if am.get("trial"):                                                        # paquet ouvert : proposition en essai
            self.assertIn("non approuvé", notice)
        else:                                                                      # paquet approuvé
            self.assertNotIn("non approuvé", notice)
        self.assertIn("Les références sont identifiées", notice)
        self.assertEqual(p.locator("#svg .ms").count(), 16)                        # 16 jalons + la cible
        p.goto(f"{BASE}apercu/#/g/emc2/DEC023"); p.wait_for_selector("#card:not([hidden])")
        self.assertIn("Réserve", p.locator("#c-body .reserve").inner_text())
        p.goto(f"{BASE}apercu/#/g/emc2/C05"); p.wait_for_selector("#card:not([hidden])")
        txt = p.locator("#c-body").inner_text()
        self.assertIn("cite son traité", txt)                                     # réserve sur R01 (v3)
        self.assertNotIn("Faraday", txt)                                           # DL014 retiré
        p.wait_for_timeout(300); p.screenshot(path=str(OUT / "apercu_C05.png"))
        self.assertEqual(p.locator("#g-select option").count(), len(ad["genealogies"]))   # frises réelles du paquet en cours
        p.goto(f"{BASE}apercu/#/g/adn/DEC057"); p.wait_for_selector("#card:not([hidden])")
        self.assertIn("texte original non relu", p.locator("#c-body .verif").inner_text())
        self.assertEqual(p.errors, [])

    def test_invention_imprimerie(self):
        p = self.page()
        p.goto(f"{BASE}#/"); p.wait_for_selector("#catalog .entries a")
        self.assertIn("Invention. Imprimerie", p.locator("#catalog li", has_text="Imprimerie à caractères mobiles").inner_text())
        p.goto(f"{BASE}#/g/imprimerie/DEC179"); p.wait_for_selector("#card:not([hidden])")
        self.assertEqual(p.locator("#g-kind").inner_text(), "Invention")
        self.assertIn("Bi Sheng", p.locator("#c-body").inner_text())
        self.assertEqual(p.locator("#svg .ms").count(), 7)                         # 7 jalons + la cible
        self.assertEqual(p.errors, [])

    def test_relation_invention_decouverte(self):
        p = self.page()                                                            # Watt dans la frise de Poynting (Carnot)
        p.goto(f"{BASE}#/g/poynting/DEC183"); p.wait_for_selector("#card:not([hidden])")
        body = p.locator("#c-body").inner_text()
        self.assertIn("Ouvrir sa généalogie : Machine à vapeur", body)
        p.goto(f"{BASE}#/g/poynting/C12"); p.wait_for_selector("#card:not([hidden])")
        self.assertIn("Watt", p.locator("#c-body .rels").first.inner_text())
        self.assertEqual(p.errors, [])

    def test_jalon_partage_figure_aussi_dans(self):
        p = self.page()
        p.goto(f"{BASE}#/g/emc2/C04"); p.wait_for_selector("#card:not([hidden])")
        self.assertIn("Flux d’énergie électromagnétique", p.locator("#c-body").inner_text())
        p.goto(f"{BASE}#/g/FIX-A/FX2"); p.wait_for_selector("#card:not([hidden])")
        self.assertIn("Donnée fictive", p.locator("#c-body").inner_text())
        self.assertIn("Généalogie fictive B", p.locator("#c-body").inner_text())

    def test_cible_dependance_orientee_et_anteriorite(self):
        p = self.page()
        p.goto(f"{BASE}#/g/emc2/C03"); p.wait_for_selector("#card:not([hidden])")
        txt = p.locator("#c-body").inner_text()
        self.assertIn("dépendance documentée", txt); self.assertIn("antériorité seule", txt)
        self.assertGreaterEqual(p.locator("#svg .rel").count(), 2)       # liens du jalon sélectionné tracés
        self.assertEqual(p.locator("#svg .rel.anteriorite").count(), 1)

    def test_clavier_zoom_mobile_et_aucune_requete_externe(self):
        p = self.frise("emc2")
        p.locator('#svg .ms[data-id="C09"]').focus(); p.keyboard.press("Enter")
        p.wait_for_selector("#card:not([hidden])")
        self.assertIn("Lorentz", p.locator("#c-body").inner_text())
        p.keyboard.press("Escape"); p.wait_for_selector("#card", state="hidden")
        before = p.locator("#root").get_attribute("transform")
        p.click("#zin"); self.assertNotEqual(p.locator("#root").get_attribute("transform"), before)
        p.click("#zfit"); self.assertEqual(p.locator("#root").get_attribute("transform"), "translate(0,0) scale(1)")
        bad = [u for u in p.requests if not u.startswith(BASE) and not u.startswith("data:")]
        self.assertEqual(bad, [])
        m = self.frise("emc2", viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        self.assertGreaterEqual(m.locator("#svg").bounding_box()["width"], 1000)
        m.screenshot(path=str(OUT / "frise_mobile.png"))
        self.assertEqual(p.errors + m.errors, [])

    def test_frise_peu_dense_et_contributions_associees(self):
        p = self.frise("penicilline")
        self.assertTrue(p.locator("#g-partial").is_hidden())
        p.goto(f"{BASE}#/g/adn/DEC012"); p.wait_for_selector("#card:not([hidden])")
        body = p.locator("#c-body")
        self.assertIn("Contributions associées (même date)", body.inner_text())
        self.assertIn("25 avril 1953", body.inner_text())                         # date précisée au jour
        self.assertEqual(p.locator("#svg .ms").count(), 14)                        # DEC013/014 pas sur la frise
        self.assertEqual(p.locator('#svg .ms[data-id="DEC013"]').count(), 0)
        body.locator("a[href='#/g/adn/DEC013']").click()
        p.wait_for_function("location.hash === '#/g/adn/DEC013'")
        self.assertIn("publiée en même temps", p.locator("#c-body .kind").inner_text())
        p.goto(f"{BASE}#/g/information/DEC010"); p.wait_for_selector("#card:not([hidden])")
        self.assertEqual(p.locator("#c-body").inner_text().count("influence attestée"), 2)
        p.screenshot(path=str(OUT / "frise_information.png"), full_page=True)
        self.assertEqual(p.errors, [])

    def test_grand_arbre(self):
        """Toutes les frises réelles une fois : reliées dans le dessin, ou seules dans la liste ; un trait = une
        cible qui figure dans une autre frise ; survoler allume la lignée ; cliquer ouvre la frise."""
        p = self.page()
        p.goto(BASE); p.wait_for_selector("#catalog .entries a")
        p.click(".tree-cta a"); p.wait_for_selector("#tree .node")
        drawn = p.eval_on_selector_all("#tree .node", "els => els.map(e => e.dataset.id)")
        alone = p.eval_on_selector_all("#t-alone li", "els => els.map(e => e.dataset.id)")
        reel = p.evaluate("""async () => { const d = await (await fetch('data/genealogies.json')).json();
            const g = d.genealogies.filter(x => x.status !== 'fictif'), of = {};
            for (const x of g) of[x.target] = x.id;
            const e = new Set();
            for (const x of g) for (const b of x.branches) for (const m of b.milestones) if (of[m] && of[m] !== x.id) e.add(of[m] + '>' + x.id);
            return { ids: g.map(x => x.id), edges: [...e] }; }""")
        self.assertEqual(sorted(drawn + alone), sorted(reel["ids"]))             # chaque frise réelle une fois, aucune fictive
        self.assertFalse(set(drawn) & set(alone))
        edges = p.eval_on_selector_all("#tree .edge", "els => els.map(e => e.dataset.a + '>' + e.dataset.b)")
        self.assertEqual(sorted(edges), sorted(reel["edges"]))                    # aucun trait déduit
        linked = {x for e in edges for x in e.split(">")}
        self.assertEqual(linked, set(drawn))                                      # dessinée = reliée
        p.hover('#tree .node[data-id="pile"]')
        self.assertIn("lit", p.get_attribute("#tree", "class"))
        on = set(p.eval_on_selector_all("#tree .node.on", "els => els.map(e => e.dataset.id)"))
        self.assertIn("pile", on); self.assertIn("telegraphe", on)
        self.assertNotIn("adn", on)
        p.fill("#tq", "zzzz")
        self.assertIn("Aucune frise", p.inner_text("#t-found"))
        p.fill("#tq", "")
        p.click('#tree .node[data-id="pile"]')
        p.wait_for_function("location.hash === '#/g/pile'"); p.wait_for_selector("#svg .target")
        self.assertTrue(p.locator("#arbre").is_hidden())
        p.click(".top .to-tree"); p.wait_for_selector("#tree .node")
        self.assertEqual(p.title(), "Le grand arbre des frises")
        self.assertEqual(p.errors, [])
        p.screenshot(path=str(OUT / "arbre.png"), full_page=True)

    def test_focus_fiche_et_colonne(self):
        p = self.frise("emc2")
        p.locator('#svg .ms[data-id="C09"]').focus(); p.keyboard.press("Enter")
        p.wait_for_selector("#card:not([hidden])")
        self.assertEqual(p.evaluate("document.activeElement.id"), "card")
        card, main = p.locator("#card").bounding_box(), p.locator("main").bounding_box()
        self.assertLessEqual(main["x"] + main["width"], card["x"] + 1)             # rien n'est caché sous la fiche
        p.keyboard.press("Escape"); p.wait_for_selector("#card", state="hidden")
        self.assertEqual(p.evaluate("document.activeElement.dataset.id"), "C09")  # le focus revient au jalon
        p.click("#zin")
        before = p.locator("#root").get_attribute("transform")
        p.click("#pl"); self.assertNotEqual(p.locator("#root").get_attribute("transform"), before)   # déplacement sans glisser
        p.goto(f"{BASE}#/g/emc2/DEC183"); p.wait_for_selector("#svg .target")
        self.assertTrue(p.locator("#card").is_hidden())                            # jalon étranger à la frise : ignoré
        p.focus(".skip"); p.keyboard.press("Enter"); self.assertEqual(p.evaluate("location.hash"), "#/g/emc2/DEC183")
        self.assertEqual(p.evaluate("document.activeElement.id"), "main")
        self.assertEqual(p.errors, [])

    def test_arbre_clavier_et_mobile(self):
        p = self.page()
        p.goto(f"{BASE}#/arbre"); p.wait_for_selector("#tree .node")
        self.assertEqual(p.locator('#tree .node[tabindex="0"]').count(), 1)       # un seul arrêt de tabulation
        first = p.locator('#tree .node[tabindex="0"]').get_attribute("data-id")
        p.locator('#tree .node[tabindex="0"]').focus(); p.keyboard.press("ArrowRight")
        now = p.evaluate("document.activeElement.dataset.id")
        self.assertNotEqual(now, first)
        self.assertEqual(p.locator('#tree .node[tabindex="0"]').get_attribute("data-id"), now)
        self.assertIn(", invention,", p.locator("#tree .node.k-invention").first.get_attribute("aria-label"))   # catégorie dite
        self.assertEqual(p.locator("#tree .node.k-invention rect.mark").count(), p.locator("#tree .node.k-invention").count())
        p.focus("#to-list"); p.keyboard.press("Enter")
        self.assertTrue(p.evaluate("document.getElementById('t-aslist').open"))
        self.assertEqual(p.evaluate("location.hash"), "#/arbre")
        m = self.page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        m.goto(f"{BASE}#/arbre"); m.wait_for_selector("#tree .node")
        self.assertLessEqual(m.evaluate("document.documentElement.scrollWidth"), 390)   # seul le dessin défile
        m.locator('#tree .node[data-id="pile"]').tap()
        m.wait_for_function("location.hash === '#/g/pile'")
        self.assertEqual(p.errors + m.errors, [])

    def test_frise_mobile_ouverte_sur_la_cible(self):
        m = self.frise("emc2", viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        pl, tg = m.locator("#plate").bounding_box(), m.locator("#svg .target circle").bounding_box()
        self.assertTrue(pl["x"] <= tg["x"] <= pl["x"] + pl["width"])                # le point d'arrivée est dans le cadre
        self.assertLess(m.locator("#plate").bounding_box()["y"], m.locator("#g-rel").bounding_box()["y"])   # la frise avant les frises reliées
        self.assertEqual(m.errors, [])

    def test_aucun_innerHTML_ni_eval(self):
        src = Path("/g/site/app.js").read_text()
        for bad in ("innerHTML", "eval(", "new Function", "insertAdjacentHTML", "document.write"):
            self.assertNotIn(bad, src, bad)
        self.assertTrue(re.search(r"Content-Security-Policy", Path("/g/site/index.html").read_text()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
