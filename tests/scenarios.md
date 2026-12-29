# Rapport de tests de détection (purple teaming en laboratoire)

Toutes les actions sont réalisées **uniquement** dans le labo Docker, sur des conteneurs qui nous appartiennent.
Noter l'heure de chaque action pour calculer le délai de détection (heure de l'alerte - heure de l'action).

## Procédure par scénario

| # | Scénario | Action à réaliser (labo) | Règle(s) attendue(s) |
|---|---|---|---|
| S1 | Brute force SSH | Depuis `attacker`, une dizaine de connexions `ssh labuser@web-server` avec un mauvais mot de passe (à la main, ou avec Hydra comme prévu par le sujet) | R1, blocage IP |
| S2 | Compte compromis | Quelques échecs puis connexion avec le bon mot de passe (avant le blocage, ou après expiration de 10 min) | R2 |
| S3 | Création de compte local | Dans `web-server` : `useradd backdoor` | R3, R5 |
| S4 | Élévation de privilèges | `sudo -i` par `labuser` (l'ajouter d'abord au groupe sudo) | R4 |
| S5 | Modification sudoers | `echo 'labuser ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers` | R5 |
| S6 | Persistance SSH | Ajouter une clé publique de test dans `/home/labuser/.ssh/authorized_keys` | R6 |
| S7 | Persistance cron | Créer `/etc/cron.d/test-persistance` avec une tâche `echo` | R7 |
| S8 | Effacement de traces | `: > /var/log/auth.log` (attendre jusqu'à 60 s) | R8 |
| S9 | Minage (simulé) | `cp /bin/sleep /tmp/xmrig && /tmp/xmrig 300 &` (processus inoffensif portant le nom d'un mineur) | R9 |
| S10 | Force brute de clés S3 | `mc alias set bad http://minio:9000 alice mauvais` puis 10 × `mc ls bad` | R10 |
| S11 | Bucket rendu public | `mc anonymous set download lab/donnees-clients` | R11 |
| S12 | Exfiltration | Avec le compte `alice` : `mc cp --recursive alice/donnees-clients /tmp/vol/` (30 objets) | R12, désactivation d'`alice` |
| S13 | Création de clé d'accès | `mc admin user add lab mallory '<mot_de_passe>'` | R13 |
| S14 | Escalade IAM | `mc admin policy attach lab consoleAdmin --user mallory` | R14 |
| S15 | Destruction | `mc rb --force lab/test-a-supprimer` (bucket créé pour l'occasion) | R15 |

Vérifier la réponse automatique :
- S1 : `docker exec web-server iptables -L -n` doit montrer l'IP d'`attacker` en DROP.
- S12 : `mc admin user info lab alice` doit afficher `Status: disabled`.

## Tableau de résultats (à remplir)

| # | Technique ATT&CK | Alerte générée (ID) | Heure action | Heure alerte | Délai | Telegram reçu | Réponse auto | Faux positifs observés |
|---|---|---|---|---|---|---|---|---|
| S1 | T1110.001 | | | | | | | |
| S2 | T1078 | | | | | | | |
| S3 | T1136.001 | | | | | | | |
| S4 | T1548.003 | | | | | | | |
| S5 | T1098 | | | | | | | |
| S6 | T1098.004 | | | | | | | |
| S7 | T1053.003 | | | | | | | |
| S8 | T1070.002 | | | | | | | |
| S9 | T1496 | | | | | | | |
| S10 | T1110 | | | | | | | |
| S11 | T1530 | | | | | | | |
| S12 | T1530 / T1567 | | | | | | | |
| S13 | T1136.003 | | | | | | | |
| S14 | T1098.003 | | | | | | | |
| S15 | T1485 | | | | | | | |

**Taux de détection** = scénarios détectés / 15. **Faux positifs** : noter les alertes générées par l'activité normale
(par exemple R5 lors d'un `apt install` qui crée un utilisateur système) pendant 30 minutes d'utilisation normale.
