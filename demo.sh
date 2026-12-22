#!/usr/bin/env bash
# Démo complète dans des conteneurs jetables : audit, durcissement, audit, rapport.
set -euo pipefail
cd "$(dirname "$0")"

labo() { docker compose -f labo/compose.yml "$@"; }
auditer() { labo exec -T cible python3 - < audit.py; }

echo "== 1. Création d'un labo neuf"
labo down --volumes
labo up --build --detach

echo "== 2. Création d'une clé SSH temporaire"
labo exec -T controleur ssh-keygen -q -t ed25519 -N "" -f /root/.ssh/id_ed25519
labo exec -T controleur cat /root/.ssh/id_ed25519.pub |
  labo exec -T --user etudiant cible sh -c 'umask 077; mkdir -p ~/.ssh; cat > ~/.ssh/authorized_keys'

mkdir -p resultats
echo "== 3. Audit avant"
auditer > resultats/avant.json

echo "== 4. Durcissement"
labo exec -T controleur ansible-playbook -i inventaire.ini durcir.yml

echo "== 5. Audit après"
auditer > resultats/apres.json

python3 rapport.py resultats/avant.json resultats/apres.json | tee resultats/rapport.md
echo
echo "Pour supprimer le labo : docker compose -f labo/compose.yml down"
