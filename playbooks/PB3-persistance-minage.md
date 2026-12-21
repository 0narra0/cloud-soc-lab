# Playbook 3 - Persistance et minage de cryptomonnaie sur une machine

| Élément | Valeur |
|---|---|
| Déclencheurs | R5, R6, R7 (FIM), R8 (effacement de logs), R9 (minage) |
| Techniques | T1098, T1098.004, T1053.003, T1070.002, T1496 |
| Gravité | Haute |
| Automatisation | Notification Telegram ; investigation et confinement manuels |

## 1. Préparation
- FIM en temps réel sur les fichiers sensibles, commandes de surveillance actives sur les agents.

## 2. Détection et analyse
- Regrouper les alertes de la même machine sur la dernière heure (filtre `agent.name`).
- Pour R9 : `ps aux`, `top` → PID, utilisateur, binaire, connexions (`ss -tunp`).
- Pour R5-R7 : consulter dans le dashboard le diff FIM (ancien / nouveau hash, utilisateur, heure).
- R8 indique une volonté de masquer les traces : élever la gravité.

## 3. Confinement
- Isoler la machine : `docker network disconnect cloud-lab <machine>` (équivalent de l'isolement d'une VM).
- Arrêter le processus de minage (`kill -9 <PID>`), conserver une copie du binaire pour analyse.

## 4. Éradication
- Supprimer la tâche cron, la clé SSH et les lignes sudoers ajoutées ; supprimer le compte créé.
- Si l'origine n'est pas claire : reconstruire le conteneur depuis l'image (`docker compose up -d --force-recreate <machine>`).

## 5. Reprise
- Reconnecter la machine au réseau, vérifier que les alertes FIM reviennent au calme.

## 6. Retour d'expérience
- Identifier le vecteur initial (souvent PB1), ajouter la règle ou le durcissement manquant.
