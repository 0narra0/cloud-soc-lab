FROM cgr.dev/chainguard/minio-client:latest AS mc

FROM ubuntu:22.04
ARG WAZUH_VERSION=4.12.0
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server rsyslog sudo cron iptables curl gnupg ca-certificates procps lsb-release python3 \
 && curl -fsSL https://packages.wazuh.com/key/GPG-KEY-WAZUH | gpg --dearmor -o /usr/share/keyrings/wazuh.gpg \
 && echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
      > /etc/apt/sources.list.d/wazuh.list \
 && apt-get update && apt-get install -y wazuh-agent=${WAZUH_VERSION}-1 \
 && rm -rf /var/lib/apt/lists/*

# Client MinIO (mc) copié depuis l'image Chainguard
COPY --from=mc /usr/bin/mc /usr/local/bin/mc

# Utilisateur de labo (mot de passe défini au démarrage)
RUN useradd -m -s /bin/bash labuser && mkdir -p /run/sshd /var/log/minio

COPY ossec.conf /var/ossec/etc/ossec.conf.tpl
COPY disable-minio-user.py /var/ossec/active-response/bin/disable-minio-user.py
COPY entrypoint.sh /entrypoint.sh
RUN chmod 750 /var/ossec/active-response/bin/disable-minio-user.py \
 && chown root:wazuh /var/ossec/active-response/bin/disable-minio-user.py \
 && chmod +x /entrypoint.sh

EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]