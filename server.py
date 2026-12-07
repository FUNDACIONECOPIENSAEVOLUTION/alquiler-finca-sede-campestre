"""ECOHOST local connector. Standard library only. Never expose this server to the Internet."""
import datetime as dt
import json
import os
import re
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = 8765
MINIMUM = {"2026-12-31": 3000000}
UUID = re.compile(r"^[0-9a-fA-F-]{36}$")

def build_payload(body, property_id, plan_ids):
    if not UUID.fullmatch(property_id) or not plan_ids or any(not UUID.fullmatch(p) for p in plan_ids):
        raise ValueError("Configura los identificadores de propiedad y planes de Channex.")
    if not isinstance(body, dict) or body.get("currency") != "COP":
        raise ValueError("La moneda debe ser COP.")
    rates = body.get("rates")
    if not isinstance(rates, dict) or not 1 <= len(rates) <= 366:
        raise ValueError("Se requieren de 1 a 366 tarifas.")
    values = []
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date()
    for day, rate in sorted(rates.items()):
        if dt.date.fromisoformat(day).isoformat() != day or dt.date.fromisoformat(day) < today:
            raise ValueError("Fecha inválida o pasada: " + day)
        if type(rate) is not int or not max(1, MINIMUM.get(day, 1)) <= rate <= 100000000:
            raise ValueError("Tarifa inválida: " + day)
        for plan in plan_ids:
            values.append({"property_id": property_id, "rate_plan_id": plan,
                           "date": day, "rate": str(rate) + ".00"})
    return {"values": values}

def submit(body):
    mode = os.environ.get("ECOHOST_MODE", "disabled")
    if mode not in ("staging", "production"):
        raise ValueError("Conector desactivado. Configura staging primero.")
    if mode == "production" and os.environ.get("ECOHOST_LIVE_APPROVED") != "yes":
        raise ValueError("Producción no autorizada.")
    if os.environ.get("ECOHOST_PLAN_CURRENCY") != "COP":
        raise ValueError("Confirma que los planes del gestor están configurados en COP.")
    key = os.environ.get("CHANNEX_API_KEY", "")
    if not key:
        raise ValueError("Falta la clave del gestor, en variable de entorno local.")
    payload = build_payload(body, os.environ.get("CHANNEX_PROPERTY_ID", ""),
                            os.environ.get("CHANNEX_RATE_PLAN_IDS", "").split(","))
    base = "https://staging.channex.io" if mode == "staging" else "https://app.channex.io"
    req = urllib.request.Request(base + "/api/v1/restrictions",
        data=json.dumps(payload).encode(), headers={"Content-Type":"application/json",
        "user-api-key":key}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as response:
        result = json.load(response)
    tasks = [x.get("id") for x in result.get("data", []) if isinstance(x, dict) and x.get("id")]
    warnings = result.get("meta", {}).get("warnings", [])
    if warnings or not tasks:
        raise RuntimeError("El gestor devolvió advertencias o no confirmó tareas; revisar posibles cambios parciales.")
    record = {"at":dt.datetime.now(dt.timezone.utc).isoformat(),"mode":mode,
              "task_ids":tasks,"rates":body["rates"],"status":"accepted_by_manager"}
    with (ROOT / "audit.local.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"status":"accepted_"+mode,"task_ids":tasks,
            "message":"Gestor aceptó tareas en "+mode+". Verifica el resultado en cada canal; no equivale a publicación confirmada."}

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, obj):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(data)))
        self.end_headers();self.wfile.write(data)

    def host_ok(self):
        return self.headers.get("Host") == "127.0.0.1:"+str(PORT)

    def do_GET(self):
        if not self.host_ok():
            self.send_error(403); return
        assets={"/":("index.html","text/html; charset=utf-8"),
                "/index.html":("index.html","text/html; charset=utf-8"),
                "/logo%20ecopiensa%20%20traspaewncia.png":("logo ecopiensa  traspaewncia.png","image/png")}
        if self.path not in assets:
            self.send_error(404);return
        name,typ=assets[self.path]; data=(ROOT/name).read_bytes()
        self.send_response(200);self.send_header("Content-Type",typ)
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)

    def do_POST(self):
        if (not self.host_ok() or self.path != "/api/publish" or
            self.headers.get("Origin") != "http://127.0.0.1:"+str(PORT) or
            self.headers.get("X-Ecohost") != "publish"):
            self.send_json(403,{"message":"Solicitud no autorizada."});return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=100000: raise ValueError("Tamaño inválido.")
            body=json.loads(self.rfile.read(n))
            self.send_json(200,submit(body))
        except (ValueError,TypeError,KeyError) as e:
            self.send_json(400,{"message":str(e)})
        except urllib.error.HTTPError as e:
            self.send_json(502,{"message":"Gestor respondió HTTP "+str(e.code)+". No confirmado; revisar antes de reintentar."})
        except Exception:
            self.send_json(502,{"message":"Envío o auditoría no confirmado. Verifica el gestor antes de reintentar."})

if __name__ == "__main__":
    print("ECOHOST: http://127.0.0.1:8765 (solo equipo local)")
    ThreadingHTTPServer(("127.0.0.1",PORT),Handler).serve_forever()
