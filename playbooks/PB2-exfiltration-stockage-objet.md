# Playbook 2 - Clé d'accès compromise / exfiltration du stockage objet

| Élément | Valeur |
|---|---|
| Déclencheurs | R12 (100112), avec contexte R10, R11, R13, R14 |
| Techniques | T1530, T1567, T1098.001, T1098.003 |
| Gravité | Critique |
| Automatisation | Active Response `disable-minio-user` (désactive la clé fautive) + notification Telegram |

## 1. Préparation
- Journal d'audit MinIO actif et collecté, alias `mc` administrateur configuré sur `web-server`.
- Principe du moindre privilège : comptes applicatifs en `readonly` sur un seul bucket.

## 2. Détection et analyse
- Alerte R12 : récupérer `data.accessKey`, `data.remotehost`, buckets et objets téléchargés
  (filtre `data.source: minio-audit and data.accessKey: <clé>`).
- Chercher les actions précédentes de la même clé : création de comptes (R13), politique attachée (R14),
  bucket rendu public (R11).

## 3. Confinement (automatique)
- Le script `disable-minio-user.py` exécute `mc admin user disable local <clé>`.
- Vérifier : `mc admin user info lab <clé>` → `Status: disabled`. Le compte root n'est jamais désactivé.
- Si un bucket a été rendu public : `mc anonymous set none lab/<bucket>`.

## 4. Éradication
- Supprimer les comptes / clés créés par l'attaquant (`mc admin user remove`), retirer les politiques ajoutées.
- Générer une nouvelle clé pour l'utilisateur légitime.

## 5. Reprise
- Réactiver le compte légitime avec de nouveaux identifiants, contrôler les politiques de buckets.

## 6. Retour d'expérience
- Liste des données exposées (obligation éventuelle de notification, loi 09-08 / RGPD).
- Ajuster le seuil de R12, envisager le chiffrement et le versioning des buckets.
