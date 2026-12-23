"""Audit de sécurité d'un serveur Debian : 10 règles, résultat en JSON.

À lancer en root sur le serveur à vérifier. Ce script lit, il ne modifie rien.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def lire_commande(*commande):
    """Renvoie la sortie d'une commande, ou "" si elle n'existe pas ou échoue."""
    try:
        resultat = subprocess.run(commande, capture_output=True, text=True)
    except FileNotFoundError:
        return ""
    return resultat.stdout if resultat.returncode == 0 else ""


def option_ssh(nom):
    # "sshd -T" donne la configuration réellement appliquée. Lire le fichier
    # serait moins fiable : une option peut être définie à plusieurs endroits.
    for ligne in lire_commande("/usr/sbin/sshd", "-T").splitlines():
        cle, _, valeur = ligne.partition(" ")
        if cle == nom:
            return valeur
    return ""


def ssh_root_interdit():
    return option_ssh("permitrootlogin") == "no"


def ssh_par_cle_seulement():
    return option_ssh("passwordauthentication") == "no"


def ssh_essais_limites():
    essais = option_ssh("maxauthtries")
    return essais.isdigit() and int(essais) <= 3


def ssh_sans_x11():
    return option_ssh("x11forwarding") == "no"


def pare_feu_bloque_par_defaut():
    regles = lire_commande("/usr/sbin/nft", "list", "ruleset")
    return re.search(r"hook input .*policy drop", regles) is not None


def mises_a_jour_automatiques():
    reglage = lire_commande("apt-config", "dump", "APT::Periodic::Unattended-Upgrade")
    return '"1"' in reglage and shutil.which("unattended-upgrade") is not None


def shadow_protege():
    # 0o137 : tous les droits sauf lecture/écriture pour root et lecture pour le groupe.
    return os.stat("/etc/shadow").st_mode & 0o137 == 0


def umask_restrictif():
    return lire_commande("sh", "-lc", "umask").strip() == "0077"


def redirections_icmp_refusees():
    # Mettre "all" à 0 ne suffit pas : Linux peut encore suivre le réglage de l'interface.
    reglages = Path("/proc/sys/net/ipv4/conf").glob("*/accept_redirects")
    return all(reglage.read_text().strip() == "0" for reglage in reglages)


def telnet_absent():
    return shutil.which("telnetd", path="/usr/sbin") is None


# (fonction, description, recommandation du guide Linux de l'ANSSI)
REGLES = [
    (ssh_root_interdit, "Connexion SSH de root interdite", "R33"),
    (ssh_par_cle_seulement, "Connexion SSH par clé uniquement", "R79"),
    (ssh_essais_limites, "3 essais SSH maximum par connexion", "R79"),
    (ssh_sans_x11, "Affichage graphique à distance (X11) désactivé", "R63"),
    (pare_feu_bloque_par_defaut, "Pare-feu : tout est bloqué par défaut", "bonne pratique"),
    (mises_a_jour_automatiques, "Mises à jour de sécurité automatiques", "R61"),
    (shadow_protege, "Fichier des mots de passe protégé", "R50"),
    (umask_restrictif, "Nouveaux fichiers privés par défaut (umask 077)", "R36"),
    (redirections_icmp_refusees, "Redirections réseau ICMP refusées", "R12"),
    (telnet_absent, "Serveur Telnet absent", "R62"),
]


def main():
    if not Path("/etc/debian_version").exists() or os.geteuid() != 0:
        sys.exit("Ce script doit être lancé en root sur un serveur Debian.")

    resultats = [
        {"regle": description, "anssi": reference, "ok": verifier()}
        for verifier, description, reference in REGLES
    ]
    print(json.dumps(resultats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
