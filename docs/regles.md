# Bibliothèque de règles de détection

| # | ID Wazuh | Détection | Source | Niveau | MITRE ATT&CK | Réponse |
|---|---|---|---|---|---|---|
| R1 | 5712 / 5763 (intégrées) | Brute force SSH | auth.log | 10 | T1110.001 Brute Force: Password Guessing | Blocage IP (firewall-drop) |
| R2 | 100001 | Connexion SSH réussie après des échecs | auth.log (corrélation) | 12 | T1078 Valid Accounts | Blocage IP |
| R3 | 5902 (intégrée) | Création d'un utilisateur Linux | auth.log | 8 | T1136.001 Create Account: Local | Alerte |
| R4 | 5402 (intégrée) | Élévation `sudo` vers root | auth.log | 3 | T1548.003 Sudo and Sudo Caching | Journalisation |
| R5 | 100002 | Modification passwd / shadow / group / sudoers | FIM | 10 | T1098 Account Manipulation | Alerte Telegram |
| R6 | 100003 | Modification de `authorized_keys` | FIM | 12 | T1098.004 SSH Authorized Keys | Alerte Telegram |
| R7 | 100004 | Tâche cron ajoutée / modifiée | FIM | 10 | T1053.003 Cron | Alerte Telegram |
| R8 | 100005 | auth.log vidé ou supprimé | Commande surveillée | 12 | T1070.002 Clear Linux Logs | Alerte Telegram |
| R9 | 100006 | Processus de minage | Commande surveillée | 12 | T1496 Resource Hijacking | Alerte Telegram |
| R10 | 100110 | Rafale d'accès refusés sur le stockage objet | Audit MinIO (corrélation) | 10 | T1110 Brute Force | Alerte Telegram |
| R11 | 100111 | Politique de bucket modifiée (bucket public) | Audit MinIO | 10 | T1530 Data from Cloud Storage | Alerte Telegram |
| R12 | 100112 | Téléchargement massif (≥ 20 objets / 60 s, même clé) | Audit MinIO (corrélation) | 12 | T1530, T1567 Exfiltration Over Web Service | Désactivation de la clé |
| R13 | 100113 | Création d'un compte ou d'une clé d'accès | Audit MinIO | 8 | T1136.003, T1098.001 | Alerte |
| R14 | 100114 | Politique attachée à un compte | Audit MinIO | 10 | T1098.003 Additional Cloud Roles | Alerte Telegram |
| R15 | 100115 | Suppression d'un bucket | Audit MinIO | 10 | T1485 Data Destruction | Alerte Telegram |

## Matrice de couverture ATT&CK (tactiques)

| Tactique | Techniques couvertes |
|---|---|
| Credential Access | T1110, T1110.001 |
| Initial Access / Persistence | T1078 |
| Persistence | T1136.001, T1136.003, T1098, T1098.001, T1098.004, T1053.003 |
| Privilege Escalation | T1548.003, T1098.003 |
| Defense Evasion | T1070.002 |
| Collection | T1530 |
| Exfiltration | T1567 |
| Impact | T1496, T1485 |

## Remarques de mise au point

- Les noms d'API d'administration MinIO (`AddUser`, `AttachDetachPolicy`...) peuvent varier selon la version :
  vérifier le champ `api.name` dans le dashboard (Threat Hunting → filtre `data.source: minio-audit`) et ajuster R13/R14.
- Tester une règle sans attaque : `docker exec -it <manager> /var/ossec/bin/wazuh-logtest` puis coller une ligne de log.
- Les seuils (R10 : 8 refus / 60 s ; R12 : 20 téléchargements / 60 s) sont à justifier dans le rapport
  et à ajuster selon les faux positifs observés.
