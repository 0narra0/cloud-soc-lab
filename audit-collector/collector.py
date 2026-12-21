"""Reçoit le webhook d'audit MinIO et écrit une ligne JSON par événement.
Le fichier est lu par l'agent Wazuh de web-server (log_format json)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

OUT = "/logs/minio-audit.json"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0)
        try:
            data = json.loads(body)
            events = data if isinstance(data, list) else [data]
            with open(OUT, "a") as f:
                for ev in events:
                    ev["source"] = "minio-audit"          # étiquette pour les règles Wazuh
                    ev.pop("requestHeader", None)          # allège l'événement
                    ev.pop("responseHeader", None)
                    f.write(json.dumps(ev, separators=(",", ":")) + "\n")
        except (ValueError, OSError) as exc:
            print(f"[!] événement ignoré : {exc}", flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("[+] collecteur d'audit MinIO en écoute sur :8080", flush=True)
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
