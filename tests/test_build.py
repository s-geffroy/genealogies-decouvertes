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
DEC2 = "/specs/archives/genealogies_lot02_20261203.zip"
DEC3 = "/specs/archives/genealogies_lot03a_20261204.zip"
DEC3B = "/specs/archives/genealogies_lot03b_20261204.zip"
DEC3C = "/specs/archives/genealogies_lot03c_20261204.zip"
DEC3D = "/specs/archives/genealogies_lot03d_20261204.zip"
DEC4 = "/specs/archives/genealogies_lot04_20261204.zip"
DEC5 = "/curation/lots/lot05_imprimerie"
DEC6 = "/curation/lots/lot06_vapeur"
DEC7 = "/curation/lots/lot07_vaccination"
DEC8 = "/curation/lots/lot08_telephone"
DEC9 = "/curation/lots/lot09_transistor"
DEC10 = "/curation/lots/lot10_television"
DEC11_13 = ["/curation/lots/lot11_telephone_portable", "/curation/lots/lot12_stylo_bille", "/curation/lots/lot13_briquet",
            "/curation/lots/lot14_theorie_germes", "/curation/lots/lot15_gps", "/curation/lots/lot16_rayons_x", "/curation/lots/lot17_structure_atome", "/curation/lots/lot18_tableau_periodique", "/curation/lots/lot19_laser", "/curation/lots/lot20_radio", "/curation/lots/lot21_photographie", "/curation/lots/lot22_ampoule", "/curation/lots/lot23_web", "/curation/lots/lot24_moteur_recherche", "/curation/lots/lot25_wikipedia", "/curation/lots/lot26_netflix", "/curation/lots/lot27_spotify", "/curation/lots/lot28_deezer", "/curation/lots/lot29_ordinateur", "/curation/lots/lot30_circuit_integre", "/curation/lots/lot31_internet", "/curation/lots/lot32_radioactivite", "/curation/lots/lot33_mecanique_quantique", "/curation/lots/lot34_fission", "/curation/lots/lot35_cinema", "/curation/lots/lot36_enregistrement_sonore", "/curation/lots/lot37_avion", "/curation/lots/lot38_satellite", "/curation/lots/lot39_irm", "/curation/lots/lot40_groupes_sanguins", "/curation/lots/lot41_insuline", "/curation/lots/lot42_courriel", "/curation/lots/lot43_youtube", "/curation/lots/lot44_smartphone", "/curation/lots/lot45_pile", "/curation/lots/lot46_telegraphe", "/curation/lots/lot47_cellule", "/curation/lots/lot48_photosynthese", "/curation/lots/lot49_anesthesie", "/curation/lots/lot50_automobile", "/curation/lots/lot51_vitamines", "/curation/lots/lot52_tectonique", "/curation/lots/lot53_heliocentrisme", "/curation/lots/lot54_telescope", "/curation/lots/lot55_energie", "/curation/lots/lot56_electron", "/curation/lots/lot57_supraconductivite", "/curation/lots/lot58_radar", "/curation/lots/lot59_trous_noirs", "/curation/lots/lot60_ondes_gravitationnelles", "/curation/lots/lot61_neutron", "/curation/lots/lot62_positon", "/curation/lots/lot63_pcr", "/curation/lots/lot64_crispr", "/curation/lots/lot65_fibre_optique", "/curation/lots/lot66_pulsar", "/curation/lots/lot67_quarks", "/curation/lots/lot68_plastique", "/curation/lots/lot69_fond_cosmologique", "/curation/lots/lot70_exoplanete", "/curation/lots/lot71_higgs", "/curation/lots/lot72_code_genetique", "/curation/lots/lot73_clonage", "/curation/lots/lot74_cellules_ips", "/curation/lots/lot75_trou_ozone", "/curation/lots/lot76_effet_de_serre", "/curation/lots/lot77_helice_alpha", "/curation/lots/lot78_influx_nerveux", "/curation/lots/lot79_vaccin_arn", "/curation/lots/lot80_batterie_lithium", "/curation/lots/lot81_led_bleue", "/curation/lots/lot82_energie_noire", "/curation/lots/lot83_matiere_noire", "/curation/lots/lot84_neutrino", "/curation/lots/lot85_microscope_electronique", "/curation/lots/lot86_holographie", "/curation/lots/lot87_streptomycine", "/curation/lots/lot88_vaccin_polio", "/curation/lots/lot89_genome_humain", "/curation/lots/lot90_dynamo", "/curation/lots/lot91_radioastronomie", "/curation/lots/lot92_greffe_rein", "/curation/lots/lot93_verre", "/curation/lots/lot94_beton", "/curation/lots/lot95_acier", "/curation/lots/lot96_ascenseur", "/curation/lots/lot97_eau_potable", "/curation/lots/lot98_tout_a_legout", "/curation/lots/lot99_chasse_eau", "/curation/lots/lot100_savon", "/curation/lots/lot101_machine_a_coudre", "/curation/lots/lot102_lave_linge", "/curation/lots/lot103_nylon", "/curation/lots/lot104_fermeture_eclair", "/curation/lots/lot105_conserve", "/curation/lots/lot106_engrais_azotes", "/curation/lots/lot107_refrigerateur", "/curation/lots/lot108_lessive", "/curation/lots/lot109_horloge", "/curation/lots/lot110_fuseaux_horaires", "/curation/lots/lot111_calendrier", "/curation/lots/lot112_courant_alternatif", "/curation/lots/lot113_systeme_metrique", "/curation/lots/lot114_billet_de_banque", "/curation/lots/lot115_assurance", "/curation/lots/lot116_securite_sociale", "/curation/lots/lot117_surgeles", "/curation/lots/lot118_micro_ondes", "/curation/lots/lot119_aluminium", "/curation/lots/lot120_code_barres", "/curation/lots/lot121_sucre", "/curation/lots/lot122_rasoir", "/curation/lots/lot123_papier", "/curation/lots/lot124_dentifrice", "/curation/lots/lot125_metro", "/curation/lots/lot126_feux_signalisation", "/curation/lots/lot127_machine_a_ecrire", "/curation/lots/lot128_carte_a_puce", "/curation/lots/lot129_pneumatique", "/curation/lots/lot130_bicyclette", "/curation/lots/lot131_raffinage_petrole", "/curation/lots/lot132_moteur_electrique", "/curation/lots/lot133_jeu_video", "/curation/lots/lot134_photo_numerique", "/curation/lots/lot135_panneau_solaire", "/curation/lots/lot136_climatisation", "/curation/lots/lot137_serrure", "/curation/lots/lot138_aspirateur", "/curation/lots/lot139_aspirine", "/curation/lots/lot140_lunettes", "/curation/lots/lot141_lave_vaisselle", "/curation/lots/lot142_cafe", "/curation/lots/lot143_cuisiniere", "/curation/lots/lot144_chauffe_eau", "/curation/lots/lot145_stethoscope", "/curation/lots/lot146_thermometre", "/curation/lots/lot147_contraception", "/curation/lots/lot148_pansement", "/curation/lots/lot149_preservatif", "/curation/lots/lot150_javel", "/curation/lots/lot151_fer_a_repasser", "/curation/lots/lot152_tissage", "/curation/lots/lot153_crayon", "/curation/lots/lot154_poste", "/curation/lots/lot155_presse_quotidienne", "/curation/lots/lot156_photocopieur", "/curation/lots/lot157_chauffage_central", "/curation/lots/lot158_biere", "/curation/lots/lot159_sodas", "/curation/lots/lot160_couches", "/curation/lots/lot161_monnaie", "/curation/lots/lot162_banque_cheque", "/curation/lots/lot163_code_route", "/curation/lots/lot164_sport", "/curation/lots/lot165_cigarette", "/curation/lots/lot166_cosmetiques", "/curation/lots/lot167_jouets", "/curation/lots/lot168_meuble_kit", "/curation/lots/lot169_tourisme", "/curation/lots/lot170_loterie", "/curation/lots/lot171_gaz_naturel", "/curation/lots/lot172_recyclage", "/curation/lots/lot173_restaurant", "/curation/lots/lot174_chaine_froid", "/curation/lots/lot175_automat", "/curation/lots/lot176_liens", "/curation/lots/lot177_predecesseurs", "/curation/lots/lot178_circulation_sang", "/curation/lots/lot179_theorie_atomique", "/curation/lots/lot180_geometrie_non_euclidienne", "/curation/lots/lot181_incompletude", "/curation/lots/lot182_logarithmes", "/curation/lots/lot183_probabilites", "/curation/lots/lot184_droits_homme", "/curation/lots/lot185_cle_publique", "/curation/lots/lot186_nombres_complexes", "/curation/lots/lot187_quaternions", "/curation/lots/lot188_entropie", "/curation/lots/lot189_temps_geologique", "/curation/lots/lot190_revue_scientifique", "/curation/lots/lot191_brevet", "/curation/lots/lot192_vitesse_lumiere", "/curation/lots/lot193_optique_ondulatoire", "/curation/lots/lot194_pression_atmospherique", "/curation/lots/lot195_loi_ohm", "/curation/lots/lot196_epidemiologie", "/curation/lots/lot197_antisepsie", "/curation/lots/lot198_pathologie_cellulaire", "/curation/lots/lot199_medecine_experimentale", "/curation/lots/lot200_synthese_uree", "/curation/lots/lot201_spectroscopie", "/curation/lots/lot202_benzene", "/curation/lots/lot203_electrolyse", "/curation/lots/lot204_renforts", "/curation/lots/lot205_vulcanisation", "/curation/lots/lot206_froid_absorption", "/curation/lots/lot207_selenium", "/curation/lots/lot208_kepler_optique", "/curation/lots/lot209_carbone_acier", "/curation/lots/lot210_airs_priestley", "/curation/lots/lot211_acides_anhydres", "/curation/lots/lot212_gaz_eclairage", "/curation/lots/lot213_induction", "/curation/lots/lot214_blanchiment_chlore", "/curation/lots/lot215_glaces_coulees", "/curation/lots/lot216_hypocauste", "/curation/lots/lot217_citations", "/curation/lots/lot218_calorimetrie", "/curation/lots/lot219_air_fixe", "/curation/lots/lot220_barometre", "/curation/lots/lot221_froid_evaporation", "/curation/lots/lot222_symbiose_homme_machine", "/curation/lots/lot223_effet_doppler", "/curation/lots/lot224_liquefaction_gaz", "/curation/lots/lot225_acier_creuset", "/curation/lots/lot226_statistique_mortalite", "/curation/lots/lot227_libre_service", "/curation/lots/lot228_scorbut", "/curation/lots/lot229_bec_bunsen", "/curation/lots/lot230_dynamo_auto_excitee", "/curation/lots/lot231_malthus_population", "/curation/lots/lot232_cosmologie_statique", "/curation/lots/lot233_force_centrifuge", "/curation/lots/lot234_electricite_animale", "/curation/lots/lot235_sucre_hepatique", "/curation/lots/lot236_interferences_young", "/curation/lots/lot237_hygiene_publique", "/curation/lots/lot238_schwarzschild_1916", "/curation/lots/lot239_dirac_antielectron", "/curation/lots/lot240_zwicky_amas", "/curation/lots/lot241_tyndall_gaz", "/curation/lots/lot242_brisure_symetrie", "/curation/lots/lot243_resonance_magnetique", "/curation/lots/lot244_liaison_chimique", "/curation/lots/lot245_polycondensation", "/curation/lots/lot246_uree_prout", "/curation/lots/lot247_chimie_agricole", "/curation/lots/lot248_progesterone", "/curation/lots/lot249_immunite_crispr", "/curation/lots/lot250_arn_modifie", "/curation/lots/lot251_carie_miller", "/curation/lots/lot252_nitrure_gallium", "/curation/lots/lot253_ozone_chlore", "/curation/lots/lot254_traite_cafe", "/curation/lots/lot255_chaux_vicat", "/curation/lots/lot256_presse_hydraulique", "/curation/lots/lot257_papier_sans_chiffons", "/curation/lots/lot258_saccheri_paralleles", "/curation/lots/lot259_rapport_metre", "/curation/lots/lot260_revue_medicale", "/curation/lots/lot261_computus", "/curation/lots/lot262_bodin_monnaie", "/curation/lots/lot263_locke_gouvernement", "/curation/lots/lot264_mulcaster_exercices", "/curation/lots/lot265_guide_murray", "/curation/lots/lot266_encyclopedie_sucre", "/curation/lots/lot267_nicotiane", "/curation/lots/lot268_education_frobel", "/curation/lots/lot269_vol_oiseaux", "/curation/lots/lot270_machine_pratt", "/curation/lots/lot271_couture_mecanique", "/curation/lots/lot272_draisienne", "/curation/lots/lot273_catalogue_chippendale", "/curation/lots/lot274_cabinet_aisance", "/curation/lots/lot275_navette_volante", "/curation/lots/lot276_agrafes_judson", "/curation/lots/lot277_signal_ferroviaire", "/curation/lots/lot278_laveuse_vaisselle", "/curation/lots/lot279_petite_poste", "/curation/lots/lot280_assurance_maladie", "/curation/lots/lot281_micrographia", "/curation/lots/lot282_statique_vegetaux", "/curation/lots/lot283_combustion_lavoisier", "/curation/lots/lot284_rotations_faraday", "/curation/lots/lot285_desintegration_beta", "/curation/lots/lot286_electron_dirac", "/curation/lots/lot287_jonction_pn", "/curation/lots/lot288_ondes_hertz", "/curation/lots/lot289_geometrie_descartes", "/curation/lots/lot290_almageste", "/curation/lots/lot291_chronophotographie", "/curation/lots/lot292_chemin_de_fer_liverpool", "/curation/lots/lot293_foyer_franklin", "/curation/lots/lot294_fardier_cugnot", "/curation/lots/lot295_ferment_lactique", "/curation/lots/lot296_microbes_attenues", "/curation/lots/lot297_pansement_gamgee", "/curation/lots/lot298_histoire_vie_mort", "/curation/lots/lot299_aqueducs_frontin", "/curation/lots/lot300_distillation_silliman", "/curation/lots/lot301_serrures_anglaises", "/curation/lots/lot302_citations"]
EMC2_V3 = "/curation/decision_publication_emc2_PROPOSITION_v3.json"
EMC2_OK = "/curation/decision_publication_emc2_APPROVED.json"
TOUTES = "/curation/decision_publication_paquet18_PROPOSITION.json"
PAQUET17 = "/curation/decision_publication_paquet17_PROPOSITION.json"
PAQUET16 = "/curation/decision_publication_paquet16_PROPOSITION.json"
PAQUET15 = "/curation/decision_publication_paquet15_PROPOSITION.json"
PAQUET14 = "/curation/decision_publication_paquet14_PROPOSITION.json"
PAQUET13 = "/curation/decision_publication_paquet13_PROPOSITION.json"
PAQUET12 = "/curation/decision_publication_paquet12_PROPOSITION.json"
PAQUET11 = "/curation/decision_publication_paquet11_PROPOSITION.json"
PAQUET10 = "/curation/decision_publication_paquet10_PROPOSITION.json"
PAQUET9 = "/curation/decision_publication_paquet9_PROPOSITION.json"
PAQUET8 = "/curation/decision_publication_paquet8_PROPOSITION.json"
PAQUET7 = "/curation/decision_publication_paquet7_PROPOSITION.json"
PAQUET6 = "/curation/decision_publication_paquet6_PROPOSITION.json"
PAQUET5 = "/curation/decision_publication_paquet5_PROPOSITION.json"
PAQUET4 = "/curation/decision_publication_paquet4_PROPOSITION.json"
PAQUET3 = "/curation/decision_publication_paquet3_PROPOSITION.json"
PAQUET2 = "/curation/decision_publication_paquet2_PROPOSITION.json"
PAQUET1 = "/curation/decision_publication_paquet1_PROPOSITION.json"
TOUTES_OK = "/curation/decision_publication_toutes_APPROVED.json"
PAQUET1_OK = "/curation/decision_publication_paquet1_APPROVED.json"
PAQUET2_OK = "/curation/decision_publication_paquet2_APPROVED.json"
PAQUET3_OK = "/curation/decision_publication_paquet3_APPROVED.json"
PAQUET4_OK = "/curation/decision_publication_paquet4_APPROVED.json"
PAQUET5_OK = "/curation/decision_publication_paquet5_APPROVED.json"
PAQUET6_OK = "/curation/decision_publication_paquet6_APPROVED.json"
PAQUET7_OK = "/curation/decision_publication_paquet7_APPROVED.json"
PAQUET8_OK = "/curation/decision_publication_paquet8_APPROVED.json"
PAQUET9_OK = "/curation/decision_publication_paquet9_APPROVED.json"
PAQUET10_OK = "/curation/decision_publication_paquet10_APPROVED.json"
PAQUET11_OK = "/curation/decision_publication_paquet11_APPROVED.json"
PAQUET12_OK = "/curation/decision_publication_paquet12_APPROVED.json"
PAQUET13_OK = "/curation/decision_publication_paquet13_APPROVED.json"
PAQUET14_OK = "/curation/decision_publication_paquet14_APPROVED.json"
PAQUET15_OK = "/curation/decision_publication_paquet15_APPROVED.json"
PAQUET16_OK = "/curation/decision_publication_paquet16_APPROVED.json"
PAQUET17_OK = "/curation/decision_publication_paquet17_APPROVED.json"
PAQUET18_OK = "/curation/decision_publication_paquet18_APPROVED.json"
DATES = "/specs/archives/dates_20261204_proposition.json"


def run(*extra, fixtures=True, mode="preview", recipes=None):
    t = tempfile.mkdtemp()
    args = ["--recipes", str(recipes or G / "recipes"), "--v2", V2, "--discoveries", DEC, "--discoveries", DEC2, "--discoveries", DEC3, "--discoveries", DEC3B, "--discoveries", DEC3C, "--discoveries", DEC3D, "--discoveries", DEC4, "--discoveries", DEC5, "--discoveries", DEC6, "--discoveries", DEC7, "--discoveries", DEC8, "--discoveries", DEC9, "--discoveries", DEC10, *[a for l in DEC11_13 for a in ("--discoveries", l)], "--mode", mode, "--out", t,
            "--gaps", f"{t}/gaps.txt", *extra]
    if fixtures:
        args += ["--fixtures", str(G / "fixtures/demo_fictive.json")]
    code = build.main(args)
    data = json.loads((Path(t) / "genealogies.json").read_text()) if code == 0 else None
    return code, data, t



AJOUTS_VALIDES = {"DL118"} | {f"DL{n}" for n in range(347, 383)} | {"DL416", "DL418", "DL406", "DL408", "DL460", "DL415"} | {"DL488", "DL489"} | {"DL553", "DL558", "DL564", "DL565", "DL566", "DL567", "DL568", "DL583", "DL584", "DL589", "DL595", "DL605", "DL606", "DL607", "DL608"} | {"DL610", "DL612", "DL619", "DL620", "DL631", "DL645", "DL646", "DL647", "DL653", "DL677", "DL678", "DL684", "DL685", "DL693", "DL704", "DL705", "DL707", "DL708", "DL718"} | {"DL722", "DL723", "DL728", "DL729", "DL730", "DL731", "DL756", "DL757", "DL758", "DL779", "DL791", "DL793", "DL803", "DL804", "DL807", "DL808", "DL824", "DL825", "DL830", "DL840", "DL842", "DL856", "DL857", "DL858", "DL859", "DL870", "DL872", "DL877", "DL880", "DL881", "DL883", "DL884", "DL918", "DL923", "DL927"} | {"DL937", "DL940", "DL941", "DL945", "DL951", "DL952", "DL954", "DL966", "DL982", "DL985", "DL986", "DL999", "DL1002", "DL1003", "DL1004", "DL1008", "DL1009", "DL1034", "DL1063", "DL1064"}   # lot 13 ; lot 14 : Ohm 1827 -> Ampère, Volta ; lots 205-217 : frises sur des travaux partagés, citations : liens attestés entre jalons existants ou vers un prédécesseur ajouté
JALONS_AJOUTES = {"DEC1153", "DEC1154", "DEC1155"} | {"DEC1223", "DEC1176", "DEC1312", "DEC1313"} | {"DEC1366", "DEC1431"} | {"DEC1447", "DEC1449"} | {"DEC1648"}   # Peano (turing), Clapeyron (energie), Peverone (probabilites), Ibn al-Nafis (circulation_sang), Crawford (theorie_atomique), Huber (medecine_experimentale)
# jalons existants ajoutés à une frise publiée (cités par sa cible) : retirés de cette frise seulement
AJOUTS_PAR_FRISE = {"telescope": {"DEC146"}, "thermometre": {"DEC120", "DEC416"}, "restauration_rapide": {"DEC702"}, "lave_linge": {"DEC815"}, "chimie": {"DEC639"}, "revue_medicale": {"DEC348"}, "scorbut": {"DEC1239"}}


def sans_ajouts_valides(g):
    """Ajouts au contenu publié décidés par l'utilisateur après approbation : lien DL118 (Helmholtz -> Carnot, 2026-12-06) ;
    liens DL347-DL379 attestés dans des frises publiées (autorisation de l'utilisateur du 2026-12-07) ;
    prédécesseurs DEC1153-DEC1155 cités par la cible de leur frise et leurs liens DL380-DL382 (accord du 2026-12-07) ;
    lot 13 (« mets à jour les autres frises en fonction », 2026-12-07) : prédécesseurs cités par une cible publiée et liens attestés."""
    retire = JALONS_AJOUTES | AJOUTS_PAR_FRISE.get(g["id"], set())
    branches = [{**b, "milestones": [m for m in b["milestones"] if m not in retire]} for b in g["branches"]]
    return {**g, "links": [l for l in g["links"] if l["id"] not in AJOUTS_VALIDES
                           and l["source"] not in retire and l["target"] not in retire],
            "branches": [b for b in branches if b["milestones"]]}


def recettes_avant_ajouts():
    """Recettes telles qu'approuvées avant l'ajout des prédécesseurs JALONS_AJOUTES : un paquet déjà approuvé
    ne les nomme pas, et une frise trouée est refusée ; on le reconstruit donc avec ses recettes d'origine."""
    d = Path(tempfile.mkdtemp())
    for f in (G / "recipes").glob("*.json"):
        r = json.loads(f.read_text())
        if r.get("branches"):
            retire = JALONS_AJOUTES | AJOUTS_PAR_FRISE.get(f.stem, set())
            bs = [{**b, "milestones": [m for m in b["milestones"] if m not in retire]} for b in r["branches"]]
            r["branches"] = [b for b in bs if b["milestones"]]
        (d / f.name).write_text(json.dumps(r, ensure_ascii=False))
    return d

class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code, cls.d, cls.t = run()
        cls.g = {g["id"]: g for g in cls.d["genealogies"]}

    def test_genealogies_et_jalons(self):
        self.assertEqual(self.code, 0)
        self.assertEqual(sorted(self.g), ["FIX-A", "FIX-B", "acides_anhydres", "acier", "acier_creuset", "adn", "agrafes_judson", "air_fixe", "airs_priestley", "almageste", "aluminium", "ampoule", "anesthesie", "antisepsie", "aqueducs_frontin", "arn_modifie", "ascenseur", "aspirateur", "aspirine", "assurance", "assurance_maladie", "atome", "automat", "automobile", "avion", "banque_cheque", "barometre", "batterie_lithium", "bec_bunsen", "benzene", "beton", "bicyclette", "biere", "billet_de_banque", "blanchiment_chlore", "bodin_monnaie", "brevet", "briquet", "brisure_symetrie", "cabinet_aisance", "cafe", "calcul", "calendrier", "calorimetrie", "carbone_acier", "carie_miller", "carte_a_puce", "catalogue_chippendale", "cellule", "cellules_ips", "chaine_froid", "chasse_eau", "chauffage_central", "chauffe_eau", "chaux_vicat", "chemin_de_fer_liverpool", "chimie", "chimie_agricole", "chronophotographie", "cigarette", "cinema", "circuit_integre", "circulation_sang", "cle_publique", "climatisation", "clonage", "code_barres", "code_genetique", "code_route", "combustion_lavoisier", "computus", "conserve", "contraception", "cosmetiques", "cosmologie_statique", "couches", "courant_alternatif", "courriel", "couture_mecanique", "crayon", "crispr", "cuisiniere", "deezer", "dentifrice", "desintegration_beta", "dirac_antielectron", "distillation_silliman", "draisienne", "droits_homme", "dynamo", "dynamo_auto_excitee", "eau_potable", "economie", "education_frobel", "effet_de_serre", "effet_doppler", "electricite_animale", "electrolyse", "electron", "electron_dirac", "emc2", "encyclopedie_sucre", "energie", "energie_noire", "engrais_azotes", "enregistrement_sonore", "entropie", "epidemiologie", "evolution", "exoplanete", "expansion", "fardier_cugnot", "fer_a_repasser", "ferment_lactique", "fermeture_eclair", "feux_signalisation", "fibre_optique", "fission", "fond_cosmologique", "force_centrifuge", "foyer_franklin", "froid_absorption", "froid_evaporation", "fuseaux_horaires", "gaz_eclairage", "gaz_naturel", "genome_humain", "geometrie_descartes", "geometrie_non_euclidienne", "germes", "glaces_coulees", "gps", "gpt", "gravitation", "greffe_rein", "groupes_sanguins", "guide_murray", "helice_alpha", "heliocentrisme", "heredite", "higgs", "histoire_vie_mort", "holographie", "horloge", "hygiene_publique", "hypocauste", "immunite_crispr", "imprimerie", "incompletude", "induction", "influx_nerveux", "information", "insuline", "interferences_young", "internet", "irm", "javel", "jeu_video", "jonction_pn", "jouets", "kepler_optique", "laser", "lave_linge", "lave_vaisselle", "laveuse_vaisselle", "led_bleue", "lessive", "liaison_chimique", "libre_service", "liquefaction_gaz", "locke_gouvernement", "logarithmes", "loi_ohm", "loterie", "lunettes", "machine_a_coudre", "machine_a_ecrire", "machine_pratt", "malthus_population", "matiere_noire", "maxwell", "mecanique_quantique", "medecine_experimentale", "metro", "meuble_kit", "micro_ondes", "microbes_attenues", "micrographia", "microscope_electronique", "monnaie", "moteur_electrique", "moteur_recherche", "mulcaster_exercices", "navette_volante", "netflix", "neutrino", "neutron", "nicotiane", "nitrure_gallium", "nombres_complexes", "nylon", "ocean", "ondes_gravitationnelles", "ondes_hertz", "optique_ondulatoire", "ordinateur", "ozone_chlore", "panneau_solaire", "pansement", "pansement_gamgee", "papier", "papier_sans_chiffons", "pathologie_cellulaire", "pcr", "penicilline", "petite_poste", "photo_numerique", "photocopieur", "photographie", "photosynthese", "pile", "plastique", "pneumatique", "polycondensation", "portable", "positon", "poste", "poynting", "preservatif", "presse_hydraulique", "presse_quotidienne", "pression_atmospherique", "probabilites", "progesterone", "pulsar", "quarks", "quaternions", "radar", "radio", "radioactivite", "radioastronomie", "raffinage_petrole", "rapport_metre", "rasoir", "rayons_x", "recyclage", "refrigerateur", "relativite", "resonance_magnetique", "restauration_rapide", "revue_medicale", "revue_scientifique", "rotations_faraday", "saccheri_paralleles", "satellite", "savon", "schwarzschild_1916", "scorbut", "securite_sociale", "selenium", "serrure", "serrures_anglaises", "signal_ferroviaire", "smartphone", "sodas", "spectroscopie", "sport", "spotify", "statique_vegetaux", "statistique_mortalite", "stethoscope", "streptomycine", "stylo_bille", "sucre", "sucre_hepatique", "supraconductivite", "surgeles", "symbiose_homme_machine", "synthese_uree", "systeme_metrique", "tableau_periodique", "tectonique", "telegraphe", "telephone", "telescope", "television", "temps_geologique", "theorie_atomique", "thermometre", "tissage", "tourisme", "tout_a_legout", "traite_cafe", "transistor", "trou_ozone", "trous_noirs", "turing", "tyndall_gaz", "uree_prout", "vaccin_arn", "vaccin_polio", "vaccination", "vapeur", "verre", "vitamines", "vitesse_lumiere", "vol_oiseaux", "vulcanisation", "web", "wikipedia", "youtube", "zwicky_amas"])
        self.assertEqual(len([g for g in self.g.values() if g["status"] != "fictif"]), 310)
        self.assertEqual(self.g["vapeur"]["kind"], "invention")
        dl = next(l for l in self.g["poynting"]["links"] if l["id"] == "DL029")       # découverte <- invention
        self.assertEqual((dl["source"], dl["target"], dl["type"]), ("C12", "DEC183", "DEPENDS_ON"))
        imp = self.g["imprimerie"]
        self.assertEqual((imp["kind"], imp["target"]), ("invention", "DEC175"))
        self.assertTrue(all(g.get("kind", "decouverte") in ("decouverte", "invention", "service") for g in self.g.values()))
        e = self.g["emc2"]
        self.assertEqual(e["target"], "C03")
        self.assertEqual([b["label"] for b in e["branches"]], ["Mathématiques", "Mouvement et relativité", "Lumière",
                                                              "Électromagnétisme", "Énergie", "Masse et matière"])
        self.assertEqual({b["label"]: b["milestones"] for b in e["branches"]},
                         {"Mathématiques": ["DEC019", "DEC020", "DEC021"], "Mouvement et relativité": ["DEC022", "DEC023", "C09", "C02"],
                          "Lumière": ["DEC024", "C08"], "Électromagnétisme": ["DEC025", "C04", "C05"],
                          "Énergie": ["C06", "C07"], "Masse et matière": ["DEC006", "C01"]})
        self.assertEqual(sum(len(b["milestones"]) for b in e["branches"]), 16)
        self.assertEqual(e["target_date"], {"year": 1905, "month": 11, "day": 21, "precision": "day",
                                            "kind": "publication", "received": "1905-09-27"})

    def test_rien_apres_la_cible_et_rien_d_interne(self):
        e = self.g["emc2"]
        ids = {i for b in e["branches"] for i in b["milestones"]}
        self.assertFalse(ids & {"C10", "C11", "C12", "C13", "C14", "C15"})     # familles absentes ou après 1905
        self.assertNotIn("DEC016", self.d["milestones"])                         # Wegener : réservé
        blob = (Path(self.t) / "genealogies.json").read_text()
        for bad in ("R14", "internal_only", "drive.google", "drive_", "\"drive\"", "sha256\": \"", "access_status", "rights", "qualification", "EC-", "OPS-"):
            self.assertNotIn(bad, blob, bad)
        self.assertEqual(sorted(l["id"] for l in e["links"]), ["DL014", "DL373", "DL376", "DL377", "R01", "R02", "R03", "R04"])   # DL014 : Faraday -> Poynting (lot 03d) ; DL373/376/377 : Maxwell cite Faraday, Fizeau, Helmholtz (ajouts validés 2026-12-07)
        for lot in (DEC2, DEC3, DEC3B, DEC3C, DEC3D):
            files = build.read_lot(lot)[0]
            for n in json.loads(files["recipes_editorial.json"]):
                if n.get("notes"):
                    self.assertNotIn(n["notes"][:50], blob)                      # notes éditoriales internes
            q = json.loads(files["qualification_interne.json"])
            for x in (q if isinstance(q, list) else [v for v in q.values() if isinstance(v, dict)]):
                if x.get("notes"):
                    self.assertNotIn(x["notes"][:50], blob)

    def test_identifiants_stables_partages(self):
        self.assertIn("C04", [i for b in self.g["poynting"]["branches"] for i in b["milestones"]])   # même Maxwell que dans E = mc²
        self.assertEqual(self.g["poynting"]["target"], "C05")
        self.assertNotIn("DEC004", self.d["milestones"]); self.assertNotIn("DEC005", self.d["milestones"])
        self.assertIn("DEC017", self.g["gpt"]["branches"][-1]["milestones"])      # même Transformer, branche attention

    def test_lot03a_densite_et_wikipedia_du_lot(self):
        code, d, _ = run("--wikipedia", DEC3)
        self.assertEqual(code, 0)
        n = {g["id"]: sum(len(b["milestones"]) for b in g["branches"]) for g in d["genealogies"]}
        fam = {g["id"]: len(g["branches"]) for g in d["genealogies"]}
        self.assertEqual((n["information"], fam["information"]), (13, 4))
        self.assertEqual((n["gpt"], fam["gpt"]), (16, 5))
        for gid, nn, ff in (("adn", 14, 5), ("evolution", 12, 5), ("penicilline", 13, 4), ("calcul", 12, 4), ("economie", 12, 4),
                            ("chimie", 14, 5), ("poynting", 13, 4), ("expansion", 13, 4), ("ocean", 12, 5)):
            self.assertEqual((n[gid], fam[gid]), (nn, ff), gid)
        adn = next(g for g in d["genealogies"] if g["id"] == "adn")
        self.assertIn("DEC066", [i for b in adn["branches"] for i in b["milestones"]])   # même année : admis
        self.assertEqual(adn.get("associated"), ["DEC013", "DEC014"])                    # conservé à la transposition
        _, _, t = run()
        self.assertIn("adn : DEC066 de la même année que la cible (ordre non établi)", Path(f"{t}/gaps.txt").read_text())
        wiki = [m for m in d["milestones"].values() if m.get("wikipedia")]
        self.assertTrue(wiki)
        self.assertTrue(all(build.WIKI.match(m["wikipedia"]) for m in wiki))
        # un lot ultérieur à null n'efface pas une correspondance déjà connue
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"C03": "https://fr.wikipedia.org/wiki/E%3Dmc2"}, f)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as g:
            json.dump({"C03": None}, g)
        self.assertEqual(run("--wikipedia", f.name, "--wikipedia", g.name)[1]["milestones"]["C03"]["wikipedia"],
                         "https://fr.wikipedia.org/wiki/E%3Dmc2")

    def test_lot02_union_associees_dates(self):
        self.assertEqual(sorted(l["id"] for l in self.g["information"]["links"]), ["DL005", "DL006"])   # vers DEC010 (lot 01)
        self.assertEqual({l["evidence"] for l in self.g["information"]["links"]}, {"influence"})
        self.assertEqual(sorted(l["id"] for l in self.g["evolution"]["links"]), ["DL007", "DL012", "DL361", "DL362"])   # DL361-362 : Darwin cite Kölreuter et Lamarck (ajouts validés 2026-12-07)
        self.assertEqual(self.g["adn"]["associated"], ["DEC013", "DEC014"])
        self.assertNotIn("DEC013", [i for b in self.g["adn"]["branches"] for i in b["milestones"]])
        self.assertEqual(self.d["milestones"]["DEC019"]["date"], {"year": -300, "precision": "approx", "kind": "publication"})
        self.assertIn("C15", self.g["expansion"]["branches"][0]["milestones"])          # identifiant v2 réutilisé
        for g in self.g.values():                                                        # aucun doublon dans une frise
            ids = [i for b in g["branches"] for i in b["milestones"]]
            self.assertEqual(len(ids), len(set(ids)), g["id"])

    def test_alias_en_double_refuse_et_wikipedia(self):
        with tempfile.TemporaryDirectory() as r:
            rec = json.loads((G / "recipes/emc2.json").read_text())
            Path(r, "emc2.json").write_text(json.dumps(rec))
            self.assertEqual(run(recipes=r, fixtures=False)[0], 0)
            rec["branches"][1]["milestones"].append("DEC002")          # DEC002 = C02 (maps_to) : doublon
            Path(r, "emc2.json").write_text(json.dumps(rec))
            self.assertEqual(run(recipes=r, fixtures=False)[0], 2)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"C03": "https://fr.wikipedia.org/wiki/E%3Dmc2", "C04": None}, f)
        code, d, _ = run("--wikipedia", f.name)
        self.assertEqual(d["milestones"]["C03"]["wikipedia"], "https://fr.wikipedia.org/wiki/E%3Dmc2")
        for bad in ("http://fr.wikipedia.org/wiki/X", "https://evil.example/wiki/X", "javascript:alert(1)"):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump({"C03": bad}, f)
            self.assertEqual(run("--wikipedia", f.name)[0], 2, bad)

    def test_une_reference_originale_par_jalon(self):
        for i, m in self.d["milestones"].items():
            if m.get("status") == "fictif":
                continue
            self.assertIn("reference", m, i)
            self.assertTrue(m["reference"]["url"].startswith("https://"), i)
        self.assertEqual(self.d["milestones"]["C06"]["reference"].get("note"), "notice du texte d'origine")

    def test_pas_de_jalon_en_double(self):
        """Un même article (DOI) ne doit pas donner deux jalons. Doppler 1842 (DEC229 de gps) a été
        fusionné dans DEC129 sur décision de l'utilisateur (2026-12-06)."""
        vus = {}
        for i, m in self.d["milestones"].items():
            u = m.get("reference", {}).get("url", "").lower().rstrip("/")
            if "doi.org/" in u or "wikisource.org/wiki/%c3%9cber_das_farbige" in u:
                vus.setdefault(u, []).append(i)
        doubles = sorted(v for v in vus.values() if len(v) > 1)
        self.assertEqual(doubles, [])

    def test_evidence_et_orientation(self):
        ev = {l["id"]: (l["source"], l["target"], l["evidence"]) for l in self.g["emc2"]["links"]}
        self.assertEqual(ev["R03"], ("C03", "C02", "dependance"))      # orientation stockée conservée
        self.assertEqual(ev["R04"], ("C01", "C03", "anteriorite"))
        self.assertEqual(ev["R01"][2], "influence")

    def test_lacunes_signalees(self):
        gaps = Path(self.t, "gaps.txt").read_text()
        self.assertNotIn("branche sans jalon", gaps)
        self.assertNotIn("frise peu dense", gaps)                                # les 12 frises réelles sont denses

    def test_dates_precisees_sans_toucher_aux_lots(self):
        code, d, t = run("--dates", DATES)
        self.assertEqual(code, 0)
        M = d["milestones"]
        self.assertEqual((M["DEC066"]["date"]["precision"], M["DEC066"]["date"]["month"]), ("month", 2))
        self.assertEqual((M["DEC012"]["date"]["month"], M["DEC012"]["date"]["day"]), (4, 25))
        self.assertNotIn("ordre non établi", Path(f"{t}/gaps.txt").read_text())  # Pauling-Corey avant Watson-Crick
        doc = json.loads(Path(DATES).read_text())
        for patch in ({"expected": {"year": 1952, "date_precision": "year"}},
                      {"proposed": {"publication_date": "1954-02", "date_precision": "month"}}):
            bad = json.loads(json.dumps(doc)); bad["updates"][0].update(patch)
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(bad, f)
            self.assertEqual(run("--dates", f.name)[0], 2, patch)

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

    def test_publication_objet_par_objet(self):
        e = self.g["emc2"]
        ids = [e["target"]] + [i for b in e["branches"] for i in b["milestones"]]
        approved = {"schema": "genealogy-publication-decision/1", "status": "APPROVED", "apply_allowed": True,
                    "approved_by": "TEST", "approved_at": "2026-12-04", "genealogies": ["emc2"],
                    "objects": ids + ["R01", "R02", "R03", "DL014"],             # R04 non approuvé ; DL014 vise DEC005 = C05
                    "wikipedia": {"C03": "https://fr.wikipedia.org/wiki/E%3Dmc2"}, "scope_notice": "Portée test.",
                    "credit": "Crédit test.", "license": "CC BY 4.0"}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(approved, f)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as w:
            json.dump({"C03": "https://fr.wikipedia.org/wiki/E%3Dmc2", "C04": "https://fr.wikipedia.org/wiki/X"}, w)
        code, d, t = run("--decision", f.name, "--wikipedia", w.name, mode="publish", fixtures=False)
        self.assertEqual(code, 0)
        self.assertEqual([g["id"] for g in d["genealogies"]], ["emc2"])
        g = d["genealogies"][0]
        self.assertEqual(sorted(l["id"] for l in g["links"]), ["DL014", "R01", "R02", "R03"])
        self.assertEqual(set(d["milestones"]), set(ids))
        self.assertTrue(all(m["status"] == "public" and "origin" not in m for m in d["milestones"].values()))
        self.assertTrue(all("origin" not in l for l in g["links"]))
        self.assertEqual({i for i, m in d["milestones"].items() if m.get("wikipedia")}, {"C03"})   # URL non approuvée retirée
        mf = json.loads(Path(t, "manifest.json").read_text())
        self.assertEqual((mf["mode"], mf["scope_notice"], mf["credit"], mf["license"]), ("publish", "Portée test.", "Crédit test.", "CC BY 4.0"))
        self.assertNotIn("v2_manifest_sha256", mf)
        # un jalon de la frise non approuvé : refus (pas de frise trouée)
        approved["objects"] = ids[:-1]
        with open(f.name, "w") as fh:
            json.dump(approved, fh)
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


class Lot04EtApercu(unittest.TestCase):
    """Lot 04 (cinq frises nouvelles) et aperçu privé de la version publique d'E = mc² (--trial)."""

    @classmethod
    def setUpClass(cls):
        cls.code, cls.d, _ = run()
        cls.g = {g["id"]: g for g in cls.d["genealogies"]}

    def test_cinq_frises_du_lot04(self):
        want = {"gravitation": ("DEC023", 14), "maxwell": ("C04", 13), "heredite": ("DEC008", 12),
                "turing": ("DEC009", 13), "relativite": ("C15", 16)}   # relativite : + Le Verrier 1859 et Einstein 1915 (Mercure), cités par C15 (lot 238)
        for gid, (target, n) in want.items():
            g = self.g[gid]
            self.assertEqual(g["target"], target)
            self.assertEqual(sum(len(b["milestones"]) for b in g["branches"]), n, gid)
            self.assertTrue(all(len(b["milestones"]) >= 2 for b in g["branches"]), gid)
        self.assertEqual(self.g["relativite"]["target_date"]["year"], 1916)        # C15 garde 1916 ; 1915 = DEC174
        self.assertEqual(self.d["milestones"]["DEC174"]["date"]["year"], 1915)
        self.assertEqual(sorted(l["id"] for l in self.g["turing"]["links"]),
                         ["DL024", "DL025", "DL406", "DL407", "DL408", "DL414", "DL415", "DL416"])   # liens du lot 13 (Gödel, Peano)
        self.assertIn("DL023", [l["id"] for l in self.g["chimie"]["links"]])       # nomenclature 1787 -> Traité 1789

    def test_apercu_trial(self):
        code, d, t = run("--decision", EMC2_V3, "--trial", mode="publish", fixtures=False)
        self.assertEqual(code, 0)
        mf = json.loads(Path(t, "manifest.json").read_text())
        self.assertIs(mf["trial"], True)
        g = d["genealogies"][0]
        self.assertEqual(sorted(l["id"] for l in g["links"]), ["R01", "R02", "R03", "R04"])   # DL014 exclu
        self.assertIn("Maxwell", next(l for l in g["links"] if l["id"] == "R01")["reserve"])
        self.assertEqual(sorted(i for i, m in d["milestones"].items() if m.get("reserve")),
                         ["C06", "C07", "C08", "DEC019", "DEC021", "DEC023", "DEC025"])
        # sans --trial, la même proposition est refusée ; --trial hors publish aussi
        self.assertEqual(run("--decision", EMC2_V3, mode="publish", fixtures=False)[0], 2)
        self.assertEqual(run("--trial")[0], 2)

    def test_decision_approuvee_identique_a_la_v3(self):
        v3, ok = json.loads(Path(EMC2_V3).read_text()), json.loads(Path(EMC2_OK).read_text())
        self.assertEqual((ok["status"], ok["apply_allowed"]), ("APPROVED", True))
        self.assertTrue(ok["approved_by"] and ok["approved_at"])
        self.assertEqual({k: v for k, v in ok.items() if k not in ("status", "apply_allowed", "approved_by", "approved_at", "basis")},
                         {k: v for k, v in v3.items() if k not in ("status", "apply_allowed", "approved_by", "approved_at", "basis")})
        code, d, t = run("--decision", EMC2_OK, mode="publish", fixtures=False)
        self.assertEqual(code, 0)
        mf = json.loads(Path(t, "manifest.json").read_text())
        self.assertNotIn("trial", mf)
        self.assertNotIn("approved_by", Path(t, "manifest.json").read_text() + Path(t, "genealogies.json").read_text())
        _, d3, _ = run("--decision", EMC2_V3, "--trial", mode="publish", fixtures=False)
        self.assertEqual(d, d3)                                                     # même contenu que l'aperçu v3

    def test_toutes_les_frises_en_essai(self):
        code, d, t = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        self.assertEqual(code, 0)
        self.assertEqual(len(d["genealogies"]), 310)
        self.assertEqual({g["id"] for g in d["genealogies"] if g.get("kind") == "invention"}, {"acier", "acier_creuset", "agrafes_judson", "aluminium", "ampoule", "anesthesie", "antisepsie", "ascenseur", "aspirateur", "aspirine", "assurance", "automobile", "avion", "batterie_lithium", "bec_bunsen", "beton", "bicyclette", "billet_de_banque", "blanchiment_chlore", "briquet", "cabinet_aisance", "cafe", "carte_a_puce", "catalogue_chippendale", "chaine_froid", "chasse_eau", "chauffage_central", "chauffe_eau", "chaux_vicat", "chemin_de_fer_liverpool", "chronophotographie", "cigarette", "cinema", "circuit_integre", "cle_publique", "climatisation", "code_barres", "conserve", "contraception", "cosmetiques", "couches", "courant_alternatif", "couture_mecanique", "crayon", "crispr", "cuisiniere", "dentifrice", "draisienne", "dynamo", "dynamo_auto_excitee", "eau_potable", "education_frobel", "engrais_azotes", "enregistrement_sonore", "fardier_cugnot", "fer_a_repasser", "fermeture_eclair", "feux_signalisation", "fibre_optique", "foyer_franklin", "froid_absorption", "gaz_eclairage", "gaz_naturel", "glaces_coulees", "gps", "greffe_rein", "holographie", "horloge", "hypocauste", "imprimerie", "internet", "irm", "javel", "jeu_video", "jonction_pn", "jouets", "laser", "lave_linge", "lave_vaisselle", "laveuse_vaisselle", "led_bleue", "lessive", "libre_service", "lunettes", "machine_a_coudre", "machine_a_ecrire", "machine_pratt", "metro", "meuble_kit", "micro_ondes", "microscope_electronique", "monnaie", "moteur_electrique", "navette_volante", "nicotiane", "nitrure_gallium", "nylon", "ordinateur", "panneau_solaire", "pansement", "pansement_gamgee", "papier", "papier_sans_chiffons", "pcr", "photo_numerique", "photocopieur", "photographie", "pile", "plastique", "pneumatique", "portable", "preservatif", "presse_quotidienne", "radar", "radio", "raffinage_petrole", "rasoir", "refrigerateur", "satellite", "securite_sociale", "serrure", "serrures_anglaises", "signal_ferroviaire", "smartphone", "sodas", "sport", "stethoscope", "stylo_bille", "sucre", "surgeles", "systeme_metrique", "telegraphe", "telephone", "telescope", "television", "thermometre", "tissage", "tout_a_legout", "transistor", "vaccin_arn", "vaccin_polio", "vaccination", "vapeur", "verre", "vol_oiseaux", "vulcanisation", "web"})
        self.assertTrue(all(g["status"] == "public" and not g["id"].startswith("FIX") for g in d["genealogies"]))
        self.assertNotIn("DL014", {l["id"] for g in d["genealogies"] for l in g["links"]})
        M = d["milestones"]
        self.assertFalse(any("origin" in m for m in M.values()))
        self.assertTrue(all("verification" not in m for m in M.values() if "reserve" in m))   # pas de doublon
        self.assertGreater(sum("verification" in m for m in M.values()), 100)
        e = next(g for g in d["genealogies"] if g["id"] == "emc2")                 # E = mc² inchangée (hors ajouts validés)
        _, d1, _ = run("--decision", EMC2_OK, mode="publish", fixtures=False)
        self.assertEqual(sans_ajouts_valides(e), sans_ajouts_valides(d1["genealogies"][0]))
        self.assertEqual(run("--decision", TOUTES, mode="publish", fixtures=False)[0], 2)   # non approuvée

    def test_decision_publiee_refusee_si_une_frise_a_change(self):
        # la frise Poynting contient désormais Watt (DEC183), absent de la décision publiée :
        # pas de frise trouée, rien de non approuvé ne part
        self.assertEqual(run("--decision", TOUTES_OK, mode="publish", fixtures=False)[0], 2)

    def test_paquet1_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET1).read_text()), json.loads(Path(PAQUET1_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET1_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 21))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 2 n'altère pas le paquet 1

    def test_paquet2_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET2).read_text()), json.loads(Path(PAQUET2_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        # Seul écart admis depuis l'approbation : Doppler DEC229 fusionné dans DEC129 (décision du 2026-12-06).
        self.assertIn("DEC229", ok["objects"])
        fusion = json.loads(Path(PAQUET2_OK).read_text().replace('"DEC229"', '"DEC129"'))
        fusion["objects"] = list(dict.fromkeys(fusion["objects"]))
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(fusion, f)
        code, d, _ = run("--decision", f.name, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 41))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 3 n'altère pas le paquet 2

    def test_paquet3_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET3).read_text()), json.loads(Path(PAQUET3_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET3_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 97))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 4 n'altère pas le paquet 3

    def test_paquet4_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET4).read_text()), json.loads(Path(PAQUET4_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET4_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 153))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 5 n'altère pas le paquet 4

    def test_paquet5_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET5).read_text()), json.loads(Path(PAQUET5_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET5_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 161))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 6 n'altère pas le paquet 5

    def test_paquet6_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET6).read_text()), json.loads(Path(PAQUET6_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET6_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 169))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 7 n'altère pas le paquet 6

    def test_paquet7_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET7).read_text()), json.loads(Path(PAQUET7_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET7_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 177))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 8 n'altère pas le paquet 7

    def test_paquet8_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET8).read_text()), json.loads(Path(PAQUET8_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET8_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 186))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 9 n'altère pas le paquet 8 (hors ajouts validés)

    def test_paquet9_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET9).read_text()), json.loads(Path(PAQUET9_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET9_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 188))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 10 n'altère pas le paquet 9

    def test_paquet10_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET10).read_text()), json.loads(Path(PAQUET10_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET10_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 188))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 11 n'altère pas le paquet 10

    def test_paquet11_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET11).read_text()), json.loads(Path(PAQUET11_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET11_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 188))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 12 n'altère pas le paquet 11

    def test_paquet12_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET12).read_text()), json.loads(Path(PAQUET12_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET12_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 188))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 13 n'altère pas le paquet 12

    def test_paquet13_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET13).read_text()), json.loads(Path(PAQUET13_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET13_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 202))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 14 n'altère pas le paquet 13

    def test_paquet14_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET14).read_text()), json.loads(Path(PAQUET14_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET14_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 214))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 15 n'altère pas le paquet 14

    def test_paquet15_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET15).read_text()), json.loads(Path(PAQUET15_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET15_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 214))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 16 n'altère pas le paquet 15

    def test_paquet16_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET16).read_text()), json.loads(Path(PAQUET16_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET16_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 246))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 17 n'altère pas le paquet 16

    def test_paquet17_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(PAQUET17).read_text()), json.loads(Path(PAQUET17_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET17_OK, mode="publish", fixtures=False, recipes=recettes_avant_ajouts())
        self.assertEqual((code, len(d["genealogies"])), (0, 289))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        g2 = {g["id"]: g for g in d2["genealogies"]}
        self.assertEqual([sans_ajouts_valides(g) for g in d["genealogies"]], [sans_ajouts_valides(g2[g["id"]]) for g in d["genealogies"]])   # paquet 18 n'altère pas le paquet 17

    def test_paquet18_approuve_identique_a_la_proposition(self):
        p, ok = json.loads(Path(TOUTES).read_text()), json.loads(Path(PAQUET18_OK).read_text())
        self.assertEqual(ok["status"], "APPROVED")
        for k in ("genealogies", "objects", "wikipedia", "reserves", "verification", "scope_notice", "credit", "license"):
            self.assertEqual(ok[k], p[k], k)
        code, d, _ = run("--decision", PAQUET18_OK, mode="publish", fixtures=False)
        self.assertEqual((code, len(d["genealogies"])), (0, 310))
        _, d2, _ = run("--decision", TOUTES, "--trial", mode="publish", fixtures=False)
        self.assertEqual(d["genealogies"], d2["genealogies"])

    def test_verification_sur_objet_non_publie_refusee(self):
        dec = json.loads(Path(TOUTES).read_text())
        dec["verification"]["ZZZ999"] = "objet hors décision"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(dec, f)
        self.assertEqual(run("--decision", f.name, "--trial", mode="publish", fixtures=False)[0], 2)

    def test_reserve_sur_objet_non_publie_refusee(self):
        dec = json.loads(Path(EMC2_V3).read_text())
        dec["reserves"]["DL014"] = "lien exclu"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(dec, f)
        self.assertEqual(run("--decision", f.name, "--trial", mode="publish", fixtures=False)[0], 2)
