"""Vérifie les effets réels du durcissement. Lancer ./demo.sh avant."""

import json
import subprocess
import unittest
from pathlib import Path

COMPOSE = ["docker", "compose", "-f", "labo/compose.yml"]


def dans(machine, commande, entree=None):
    """Exécute une commande shell dans un des conteneurs du labo."""
    return subprocess.run(
        [*COMPOSE, "exec", "-T", machine, "sh", "-c", commande],
        input=entree,
        capture_output=True,
        text=True,
    )


class TestLabo(unittest.TestCase):
    def test_les_regles_tiennent_apres_un_redemarrage(self):
        subprocess.run([*COMPOSE, "restart", "cible"], check=True, capture_output=True)
        dans("cible", "sleep 2; systemctl is-system-running --wait")
        audit = dans("cible", "python3 -", entree=Path("audit.py").read_text(encoding="utf-8"))
        echecs = [r["regle"] for r in json.loads(audit.stdout) if not r["ok"]]
        self.assertEqual(echecs, [])

    def test_ssh_accepte_etudiant_mais_refuse_root(self):
        # On donne la même clé à root : seul le réglage SSH peut expliquer le refus.
        dans("cible", "install -D -m 600 /home/etudiant/.ssh/authorized_keys /root/.ssh/authorized_keys")
        self.assertEqual(dans("controleur", "ssh -o BatchMode=yes etudiant@cible true").returncode, 0)
        refus = dans("controleur", "ssh -o BatchMode=yes root@cible true")
        self.assertIn("Permission denied", refus.stderr)

    def test_pare_feu_bloque_un_port_non_autorise(self):
        dans("cible", "nohup python3 -m http.server 8080 >/dev/null 2>&1 & sleep 1")
        connexion = "python3 -c \"import socket; socket.create_connection(('{}', 8080), 3)\""
        self.assertEqual(dans("cible", connexion.format("localhost")).returncode, 0)
        self.assertIn("TimeoutError", dans("controleur", connexion.format("cible")).stderr)

    def test_relancer_le_durcissement_ne_change_rien(self):
        resultat = dans("controleur", "ansible-playbook -i inventaire.ini durcir.yml")
        self.assertEqual(resultat.returncode, 0, resultat.stdout)
        self.assertIn("changed=0", resultat.stdout)


if __name__ == "__main__":
    unittest.main()
