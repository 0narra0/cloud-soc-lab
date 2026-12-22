# Rapport de tests de détection - résultats

Laboratoire : cloud privé simulé (Docker) supervisé par Wazuh 4.12.0.
Toutes les attaques ont été réalisées uniquement dans le laboratoire, depuis le conteneur `attacker` (172.19.0.5) ou directement sur la cible.
Heures indiquées en heure locale (Maroc).

Légende : ✅ validé · ⚠️ partiel / corrigé · ⏳ à faire · ❌ non détecté

## 1. Tableau des résultats

| # | Scénario | Technique ATT&CK | Testé | Alerte générée (ID, niveau) | Heure action | Heure alerte | Délai | Telegram | Réponse automatique | Résultat |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Brute force SSH (9 échecs) | T1110.001 | Oui | 2502 (intégrée), niv. 10 | ⏳ | 07:29 (22/12) | ⏳ | ✅ Reçu | ✅ IP 172.19.0.5 bloquée (`firewall-drop`, 10 min) après ajout de 2502 | ⚠️ Validé après correction |
| S2 | Compte compromis (échecs puis succès) | T1078 | Non | 100001 attendue | | | | | Blocage IP prévu | ⏳ |
| S3 | Création d'un compte local | T1136.001 | Non | 5902 + 100002 attendues | | | | | - | ⏳ |
| S4 | Élévation via sudo | T1548.003 | Non | 5402 attendue | | | | | - | ⏳ |
| S5 | Modification de sudoers | T1098 | Non | 100002 attendue | | | | | - | ⏳ |
| S6 | Ajout de clé SSH | T1098.004 | Non | 100003 attendue | | | | | - | ⏳ |
| S7 | Persistance cron | T1053.003 | Oui | 100004, niv. 10 | ⏳ | 21:07 (21/12) | ⏳ | ✅ Reçu | - | ✅ |
| S8 | Effacement de auth.log | T1070.002 | Non | 100005 attendue | | | | | - | ⏳ |
| S9 | Minage simulé (xmrig) | T1496 | Non | 100006 attendue | | | | | - | ⏳ |
| S10 | Force brute de clés S3 | T1110 | Oui | 100101 (niv. 3) puis 100110, niv. 10 | ⏳ | 06:25 (22/12) | ⏳ | ✅ Reçu | - | ⚠️ Détecté (source 172.19.0.1, voir faux positifs) |
| S11 | Bucket rendu public | T1530 | Oui | 100111 attendue : non déclenchée | ⏳ | - | - | ❌ | - | ❌ Nom d'API à corriger |
| S12 | Exfiltration (30 objets) | T1530 / T1567 | ⏳ | 100112 attendue | | | | | Désactivation d'`alice` prévue | ⏳ |
| S13 | Création de compte cloud | T1136.003 | Oui | 100113, niv. 8 | ⏳ | 11:18 (21/12) | ⏳ | - (niveau < 10) | - | ✅ |
| S14 | Escalade de privilèges cloud | T1098.003 | Oui | 100114, niv. 10 | ⏳ | 11:18 (21/12) | ⏳ | ✅ (après correction de l'intégration) | - | ✅ |
| S15 | Suppression de bucket | T1485 | Non | 100115 attendue | | | | | - | ⏳ |

## 2. Indicateurs (à mettre à jour à la fin des tests)

| Indicateur | Valeur actuelle |
|---|---|
| Règles implémentées | 15 / 15 (chargées sans erreur par `wazuh-analysisd`) |
| Scénarios testés | 6 / 15 (S1, S7, S10, S11, S13, S14) |
| Scénarios détectés | 5 / 6 testés, soit **83 %** |
| Notifications Telegram | Reçues pour toutes les alertes de niveau ≥ 10 détectées (S1, S7, S10, S14) |
| Réponses automatiques validées | 1 / 2 (blocage IP validé ; désactivation de clé à tester avec S12) |
| Délai moyen de détection | À calculer (FIM et journaux : quelques secondes ; commandes surveillées : ≤ 60 s) |

Formules : taux de détection = scénarios détectés ÷ scénarios testés ; délai = heure de l'alerte - heure de l'action.

## 3. Faux positifs observés

| Alerte | Source | Cause | Type | Amélioration proposée |
|---|---|---|---|---|
| 100110 (force brute de clés) | 172.19.0.1 (passerelle Docker = poste administrateur) | À confirmer : session expirée de la console MinIO ouverte dans le navigateur, qui multiplie les requêtes refusées (403) | Faux positif probable | Liste blanche de l'IP d'administration, ou ne compter que les erreurs `InvalidAccessKeyId` / `SignatureDoesNotMatch` |
| 100101 (accès refusé, niv. 3) | 172.19.0.5 | Erreur de saisie du mot de passe lors de la configuration de `mc` | Événement légitime (niveau bas, pas d'alerte) | Aucune : le niveau 3 n'envoie pas de notification |

## 4. Difficultés rencontrées et corrections

| # | Problème | Cause | Correction |
|---|---|---|---|
| 1 | `pull access denied for minio/minio` | MinIO a retiré ses images de Docker Hub | Passage aux images `cgr.dev/chainguard/minio` et `minio-client` |
| 2 | MinIO redémarrait en boucle | Ligne `command:` supprimée par erreur dans `docker-compose.yml` | Ligne rétablie |
| 3 | Aucun message Telegram | `hook_url` sans le préfixe `bot` devant le token | URL corrigée |
| 4 | Aucun message Telegram (suite) | `CERTIFICATE_VERIFY_FAILED` : l'antivirus inspecte le HTTPS et remplace le certificat | Vérification du certificat désactivée dans le script (labo) ; en production, ajouter le certificat racine au conteneur |
| 5 | IP non bloquée après le brute force SSH | La réponse visait 5712/5763, mais Wazuh déclenchait la règle intégrée 2502 | Ajout de 2502 dans `<rules_id>` de la réponse `firewall-drop` |
| 6 | Règle R11 non déclenchée | Nom de l'appel d'API différent selon la version de MinIO | En cours : analyse du journal d'audit pour identifier le nom réel |
| 7 | Token Telegram visible sur une capture | Erreur de manipulation | Token révoqué et régénéré avec BotFather (`/revoke`) |
