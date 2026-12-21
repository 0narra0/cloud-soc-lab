#!/usr/bin/python3
"""Active Response Wazuh : désactive l'utilisateur MinIO à l'origine d'une alerte
(exfiltration massive). Protocole Wazuh >= 4.2 (JSON sur stdin + check_keys)."""
import json
import subprocess
import sys
import datetime

LOG = "/var/ossec/logs/active-responses.log"
PROTECTED = {"minioadmin"}  # ne jamais désactiver le compte root


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now():%Y/%m/%d %H:%M:%S} disable-minio-user: {msg}\n")


def main():
    msg = json.loads(sys.stdin.readline())
    command = msg.get("command")
    alert = msg.get("parameters", {}).get("alert", {})
    access_key = alert.get("data", {}).get("accessKey", "")

    if command != "add":
        log(f"commande ignorée : {command}")
        return

    # Poignée de main : clé unique = access key
    check = {"version": 1, "origin": {"name": "disable-minio-user", "module": "active-response"},
             "command": "check_keys", "parameters": {"keys": [access_key]}}
    print(json.dumps(check), flush=True)
    answer = json.loads(sys.stdin.readline())
    if answer.get("command") != "continue":
        log(f"abandon pour {access_key}")
        return

    if not access_key or access_key in PROTECTED:
        log(f"clé absente ou protégée ({access_key!r}), aucune action")
        return

    res = subprocess.run(["/usr/local/bin/mc", "--config-dir", "/root/.mc",
                          "admin", "user", "disable", "local", access_key],
                         capture_output=True, text=True)
    log(f"désactivation de {access_key} -> rc={res.returncode} {res.stdout.strip()} {res.stderr.strip()}")


if __name__ == "__main__":
    main()
