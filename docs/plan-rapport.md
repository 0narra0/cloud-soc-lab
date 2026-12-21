# Plan du rapport final (25-35 pages)

## Introduction générale (1 p)
Contexte de la migration vers le cloud, problématique du sujet, objectifs, organisation du rapport.

## 1. Cahier des charges (3 p)
- Besoins fonctionnels : collecter, détecter, alerter, répondre.
- Besoins non fonctionnels : quasi temps réel, coût nul, reproductibilité, traçabilité.
- Périmètre retenu et **justification de la réduction** : cloud privé conteneurisé (Docker) au lieu d'AWS
  (coût nul, pas de risque de facturation, déploiement rapide) ; éléments hors périmètre listés en perspectives.
- Planning (3 jours) et répartition des tâches.

## 2. État de l'art (5-7 p)
- Modèle de responsabilité partagée (IaaS / PaaS / SaaS).
- Menaces cloud : CSA Top Threats, OWASP Cloud-Native Top 10 (identifiants, mauvaise configuration du stockage,
  clés exposées, minage, exfiltration).
- SIEM, XDR, CSPM, CWPP, SOAR : définitions et différences (tableau).
- MITRE ATT&CK for Cloud.
- Comparatif des solutions : Wazuh vs Elastic Security vs Splunk (tableau) → choix de Wazuh (open source,
  agents + FIM + Active Response intégrés).

## 3. Architecture (4 p)
- Schéma en 5 couches (reprendre le diagramme du README) et correspondance avec les éléments du labo
  (conteneurs ≈ VM, MinIO ≈ S3, audit MinIO ≈ CloudTrail, comptes MinIO ≈ IAM).
- Flux de données et ports, choix techniques justifiés.

## 4. Mise en œuvre (6 p)
- Déploiement de Wazuh et du cloud simulé (docker-compose, Git).
- Configuration de la collecte (agents, FIM, commandes, audit MinIO).
- Captures : agents actifs, événements reçus.

## 5. Ingénierie de détection (5 p)
- Les 15 règles (tableau de `docs/regles.md`), exemple de règle commentée (corrélation R12).
- Matrice de couverture ATT&CK, choix des seuils.

## 6. Tests d'attaque et résultats (5 p)
- Méthodologie purple teaming, tableau de `tests/scenarios.md` rempli.
- Taux de détection, délais, faux positifs, analyse critique.

## 7. Réponse aux incidents (3 p)
- Cycle NIST SP 800-61, les 3 playbooks, démonstration de bout en bout (attaque → alerte → Telegram → action).

## Conclusion et perspectives (1-2 p)
Bilan, limites (environnement simulé, pas de logs cloud natifs), perspectives : déploiement sur AWS avec
CloudTrail, Suricata (réseau), Falco + Kubernetes, TheHive/Shuffle, MISP, détection d'anomalies par Isolation Forest.

## Annexes
Extraits de configuration, règles complètes, captures supplémentaires.

---

# Plan de la présentation (12-15 diapositives, 15 min)
1. Titre · 2. Contexte et problématique · 3. Objectifs et périmètre · 4. Architecture · 5. Choix techniques ·
6. Collecte · 7. Règles et matrice ATT&CK · 8. Scénarios de test · 9. Résultats (taux, délais) ·
10. Réponse automatique et playbooks · 11. **Démo en direct** (S1 puis S12) · 12. Limites et perspectives · 13. Conclusion

Prévoir une **vidéo de secours** de la démo (enregistrement d'écran de S1 et S12 avec réception Telegram).
