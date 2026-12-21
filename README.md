# Plateforme de supervision et de détection des menaces dans un cloud privé (version labo Docker)

PFA CIR - version réduite réalisable en 2 à 3 jours.
Collecte → détection (15 règles mappées MITRE ATT&CK) → alerte Telegram → réponse automatique.

## Architecture

```mermaid
flowchart LR
  subgraph Cloud privé simulé - réseau cloud-lab
    ATT[attacker<br/>tests labo]
    WEB[web-server<br/>SSH + agent Wazuh]
    APP[app-server<br/>SSH + agent Wazuh]
    MINIO[MinIO<br/>stockage objet S3]
    COL[audit-collector<br/>≈ CloudTrail]
  end
  subgraph SIEM Wazuh
    MGR[Wazuh manager<br/>règles + Active Response]
    IDX[(Wazuh indexer)]
    DASH[Wazuh dashboard]
  end
  TG[Telegram]
  ATT -->|SSH / API S3| WEB & APP & MINIO
  MINIO -->|webhook d'audit| COL -->|minio-audit.json| WEB
  WEB & APP -->|agent 1514/tcp| MGR --> IDX --> DASH
  MGR -->|alertes ≥ 10| TG
  MGR -->|firewall-drop / disable-minio-user| WEB & APP
```

| Couche du sujet | Implémentation |
|---|---|
| Infrastructure supervisée | 2 « VM » (conteneurs Ubuntu), stockage objet MinIO, comptes IAM MinIO |
| Collecte | Agents Wazuh (auth.log, syslog, FIM, commandes), audit MinIO |
| Stockage / indexation | Wazuh indexer (OpenSearch) |
| Analyse / détection | 15 règles Wazuh mappées ATT&CK (`wazuh/manager/local_rules.xml`) |
| Alerte / visualisation / réponse | Dashboard Wazuh, Telegram, Active Response |

## Prérequis

- Linux (ou WSL2 / VM Proxmox Ubuntu) avec Docker et Docker Compose, **8 Go de RAM** conseillés (4 Go minimum).
- `sudo sysctl -w vm.max_map_count=262144` (obligatoire pour l'indexer).
- Un bot Telegram : créer avec @BotFather (token), récupérer son chat_id (par exemple via @userinfobot).

## Installation (jour 1)

### 1. Wazuh (dépôt officiel, mode single-node)

```bash
git clone https://github.com/wazuh/wazuh-docker.git -b v4.12.0
cd wazuh-docker/single-node
docker compose -f generate-indexer-certs.yml run --rm generator
```

Ouvrir `config/wazuh_cluster/wazuh_manager.conf` et coller le contenu de
`wazuh/manager/ossec-manager-snippet.xml` à l'intérieur de `<ossec_config>` (remplacer TOKEN et CHAT_ID).

```bash
docker compose up -d
# Dashboard : https://localhost  (admin / SecretPassword par défaut - à changer)
```

> La version de l'agent (`WAZUH_VERSION` dans `.env`) doit être identique ou inférieure à celle du manager.

### 2. Règles et intégration Telegram

```bash
cd cloud-soc-lab
docker ps --format '{{.Names}}' | grep manager      # nom du conteneur manager
./scripts/deploy-wazuh-config.sh single-node-wazuh.manager-1
```

### 3. Le cloud privé simulé

```bash
cp .env.example .env
docker network ls | grep single-node                # vérifier WAZUH_NETWORK
docker compose up -d --build
```

Vérifier dans le dashboard (menu Agents) que `web-server` et `app-server` sont **actifs**.
Console MinIO : http://localhost:9001

### 4. Préparer le stockage objet

```bash
docker exec -it attacker bash
mc alias set lab http://minio:9000 minioadmin 'ChangeMe2026!'
mc mb lab/donnees-clients
for i in $(seq 1 30); do echo "client $i" > /tmp/f$i.txt; mc cp /tmp/f$i.txt lab/donnees-clients/; done
mc admin user add lab alice 'AlicePass2026!'
mc admin policy attach lab readonly --user alice
```

## Tests et livrables

| Livrable du sujet | Fichier |
|---|---|
| Cahier des charges + état de l'art | `docs/plan-rapport.md` (sections 1-2) |
| Dossier d'architecture | ce README + `docs/plan-rapport.md` (section 3) |
| Infrastructure as code versionnée | `docker-compose.yml`, `targets/`, `audit-collector/` |
| Bibliothèque de 15 règles + matrice ATT&CK | `wazuh/manager/local_rules.xml`, `docs/regles.md` |
| Rapport de tests | `tests/scenarios.md` (tableau à remplir) |
| 3 playbooks | `playbooks/` |

## Nettoyage

```bash
docker compose down -v                       # cloud simulé
cd ../wazuh-docker/single-node && docker compose down   # Wazuh (ajouter -v pour tout effacer)
```

## Sécurité

- Tous les tests se font **uniquement** dans ce laboratoire local.
- Ne jamais committer `.env`, le token Telegram ni des mots de passe réels.
