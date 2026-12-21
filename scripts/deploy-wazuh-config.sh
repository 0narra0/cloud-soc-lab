#!/bin/bash
# Copie les règles et l'intégration Telegram dans le conteneur Wazuh manager, puis redémarre Wazuh.
# Usage : ./scripts/deploy-wazuh-config.sh [nom_du_conteneur_manager]
set -e
MANAGER=${1:-single-node-wazuh.manager-1}
DIR="$(cd "$(dirname "$0")/.." && pwd)"

docker cp "$DIR/wazuh/manager/local_rules.xml" "$MANAGER":/var/ossec/etc/rules/local_rules.xml
docker cp "$DIR/wazuh/integrations/custom-telegram" "$MANAGER":/var/ossec/integrations/custom-telegram

docker exec "$MANAGER" bash -c '
  chown wazuh:wazuh /var/ossec/etc/rules/local_rules.xml
  chown root:wazuh /var/ossec/integrations/custom-telegram
  chmod 750 /var/ossec/integrations/custom-telegram
  /var/ossec/bin/wazuh-analysisd -t && /var/ossec/bin/wazuh-control restart'

echo "[+] Règles et intégration déployées sur $MANAGER"
