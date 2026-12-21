FROM cgr.dev/chainguard/minio-client:latest AS mc

FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-client sshpass curl ca-certificates nmap hydra iputils-ping \
 && rm -rf /var/lib/apt/lists/*

# Client MinIO (mc) copié depuis l'image Chainguard
COPY --from=mc /usr/bin/mc /usr/local/bin/mc