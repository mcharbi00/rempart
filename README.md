# Rempart

[![Tests](https://github.com/mcharbi00/rempart/actions/workflows/ci.yml/badge.svg)](https://github.com/mcharbi00/rempart/actions/workflows/ci.yml)

Rempart vérifie la sécurité d'un serveur Debian, corrige sa configuration avec Ansible, puis le vérifie à nouveau pour prouver le résultat.

Le projet contient un labo Docker : un serveur volontairement mal configuré, sur lequel tout peut être essayé sans risque.

## Résultat de la démo

Règles respectées : **0/10** avant, **10/10** après.

| Règle | Guide ANSSI | Avant | Après |
|---|---|---|---|
| Connexion SSH de root interdite | R33 | ❌ | ✅ |
| Connexion SSH par clé uniquement | R79 | ❌ | ✅ |
| 3 essais SSH maximum par connexion | R79 | ❌ | ✅ |
| Affichage graphique à distance (X11) désactivé | R63 | ❌ | ✅ |
| Pare-feu : tout est bloqué par défaut | bonne pratique | ❌ | ✅ |
| Mises à jour de sécurité automatiques | R61 | ❌ | ✅ |
| Fichier des mots de passe protégé | R50 | ❌ | ✅ |
| Nouveaux fichiers privés par défaut (umask 077) | R36 | ❌ | ✅ |
| Redirections réseau ICMP refusées | R12 | ❌ | ✅ |
| Serveur Telnet absent | R62 | ❌ | ✅ |

*Rapport réel, généré par `./demo.sh`. Le score de départ est de 0/10 parce que le serveur du labo est affaibli exprès : ce n'est pas le score d'une Debian fraîchement installée.*

## Lancer la démo

Il faut Docker (avec Compose) et Python 3.10 ou plus récent. Rien d'autre n'est installé sur votre machine.

```bash
./demo.sh                                    # audit, durcissement, audit, rapport
python3 -m unittest tests.test_rapport       # tests rapides, sans Docker
python3 -m unittest tests.test_labo          # tests sur le labo, après la démo
docker compose -f labo/compose.yml down      # supprimer le labo
```

## Architecture

```mermaid
flowchart LR
    D[demo.sh] -->|1. audit.py| C[Conteneur cible<br>Debian 13 + systemd]
    A[Conteneur contrôleur<br>Ansible] -->|2. durcir.yml, en SSH| C
    C -->|3. avant.json, apres.json| R[rapport.py]
    R --> M[rapport.md]
```

| Fichier | Rôle |
|---|---|
| `audit.py` | Vérifie les 10 règles et écrit le résultat en JSON. Ne modifie rien. |
| `durcir.yml` | Applique les 10 règles avec Ansible. |
| `rapport.py` | Compare les deux audits. |
| `demo.sh` | Enchaîne toutes les étapes. |
| `labo/` | Les deux conteneurs de test. |

## Les 10 règles

Les numéros renvoient au guide de l'ANSSI [Recommandations de configuration d'un système GNU/Linux](https://cyber.gouv.fr/sites/default/files/document/fr_np_linux_configuration-v2.0.pdf) (v2.0). Ils ont été relevés dans le référentiel [ComplianceAsCode](https://github.com/ComplianceAsCode/content/blob/master/controls/anssi.yml), qui reprend la numérotation du guide.

| Règle | Recommandation |
|---|---|
| Connexion SSH de root interdite | R33, comptes d'administration dédiés |
| Connexion SSH par clé uniquement | R79, durcissement des services exposés |
| 3 essais SSH maximum par connexion | R79 |
| Affichage graphique à distance (X11) désactivé | R63, configuration minimale des services |
| Pare-feu : tout est bloqué par défaut | bonne pratique, sans numéro |
| Mises à jour de sécurité automatiques | R61, mises à jour régulières |
| Fichier des mots de passe protégé | R50, droits des fichiers sensibles |
| Nouveaux fichiers privés par défaut | R36, valeur de l'umask |
| Redirections réseau ICMP refusées | R12, options IPv4 |
| Serveur Telnet absent | R62, services installés au minimum |

R63 et R79 sont des recommandations générales : les réglages SSH précis (3 essais, clé obligatoire, X11) sont mon interprétation.

**Rempart applique quelques recommandations de l'ANSSI. Il ne rend pas un serveur conforme au guide, qui en contient 80.**

## Choix techniques

- **L'audit est séparé d'Ansible.** Si Ansible vérifiait son propre travail, une erreur pourrait passer inaperçue.
- **L'audit regarde l'état réel quand c'est possible.** Par exemple, `sshd -T` donne la configuration appliquée, même si une option est définie dans plusieurs fichiers.
- **Les tests vérifient aussi les effets.** Ils essaient de se connecter en root, d'atteindre un port fermé et de redémarrer le serveur.
- **Ansible vérifie l'accès avant d'agir.** Il s'arrête si l'utilisateur n'a pas de clé SSH, pour ne pas couper l'accès au serveur.
- **Aucune dépendance Python.** La bibliothèque standard suffit.

## Utiliser Rempart sur un autre serveur

À essayer d'abord sur une machine virtuelle jetable. **Le pare-feu ne laisse entrer que SSH (port 22)** : un site web, par exemple, ne serait plus accessible sans ajouter ses ports dans `durcir.yml`.

1. Ajouter le serveur dans `inventaire.ini`, avec `ansible_user` : un compte qui a une clé SSH et les droits `sudo`.
2. Auditer : `ssh serveur sudo python3 - < audit.py > avant.json`
3. Durcir : `ansible-playbook -i inventaire.ini durcir.yml --limit serveur`

## Limites

- Testé uniquement sur Debian 13 en conteneur, pas sur un serveur physique ni une machine virtuelle.
- Il n'y a pas de retour arrière automatique.
- La règle umask concerne les sessions de connexion, pas les services ni les commandes SSH directes.
- Le conteneur cible est « privilégié » pour faire tourner systemd : il ne faut pas l'exposer sur un réseau.
- Le compte de test utilise `sudo` sans mot de passe, pour automatiser la démo. C'est à éviter en production.

## Améliorations possibles

- Rendre les ports autorisés configurables.
- Ajouter la journalisation avec auditd (R73), à tester sur une machine virtuelle.
- Revenir en arrière si le durcissement échoue.

## Licence

[MIT](LICENSE)
