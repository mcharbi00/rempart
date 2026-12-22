import unittest

from rapport import creer_rapport


def regle(nom, ok):
    return {"regle": nom, "anssi": "R1", "ok": ok}


class TestRapport(unittest.TestCase):
    def test_compte_et_affiche_les_regles(self):
        avant = [regle("SSH", False), regle("Pare-feu", True)]
        apres = [regle("SSH", True), regle("Pare-feu", True)]
        rapport = creer_rapport(avant, apres)
        self.assertIn("**1/2** avant, **2/2** après", rapport)
        self.assertIn("| SSH | R1 | ❌ | ✅ |", rapport)

    def test_refuse_deux_audits_differents(self):
        with self.assertRaises(ValueError):
            creer_rapport([regle("SSH", True)], [])


if __name__ == "__main__":
    unittest.main()
