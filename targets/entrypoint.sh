#!/bin/bash
set -e

# Mot de passe de l'utilisateur de labo
echo "labuser:${LAB_USER_PASSWORD:?LAB_USER_PASSWORD manquant}" | chpasswd

# Journaux système (auth.log) puis services
rsyslogd
service cron start >/dev/null
/usr/sbin/sshd

# Alias MinIO pour le script de réponse (uniquement sur web-server)
if [ -n "$MINIO_ROOT_USER" ]; then
  for i in $(seq 1 10); do
    mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" >/dev/null 2>&1 && break
    sleep 3
  done
  mkdir -p /root/.mc && cp -r /root/.mc /var/ossec/.mc 2>/dev/null || true
fi

# Configuration de l'agent Wazuh
sed -e "s/__MANAGER__/${WAZUH_MANAGER:-wazuh.manager}/" \
    -e "s/__AGENT_NAME__/${AGENT_NAME:-$(hostname)}/" \
    /var/ossec/etc/ossec.conf.tpl > /var/ossec/etc/ossec.conf
chown root:wazuh /var/ossec/etc/ossec.conf
touch /var/log/minio/minio-audit.json

/var/ossec/bin/wazuh-control start

echo "[+] $(hostname) prêt"
tail -F /var/ossec/logs/ossec.log
