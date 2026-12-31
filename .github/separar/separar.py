"""Copia os arquivos de `lista.json` para os releases novos e confere cada um.

Só acrescenta: nada dos releases antigos é mudado. Pode rodar de novo, o que
já chegou inteiro não vai outra vez.
"""
import concurrent.futures as cf, hashlib, json, os, pathlib, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

REPO, TOKEN = os.environ["GH_REPO"], os.environ["GH_TOKEN"]
API = f"https://api.github.com/repos/{REPO}"
HERE = pathlib.Path(__file__).parent
END = time.time() + 5.3 * 3600
gate, resume = threading.Lock(), [0.0]


def call(method, url, data=None, headers=None):
    """Repete o que é passageiro; quando o GitHub pede para esperar, todos esperam."""
    for n in range(40):
        time.sleep(max(0, resume[0] - time.time()))
        h = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", **(headers or {})}
        body = open(data, "rb") if isinstance(data, pathlib.Path) else data
        try:
            with urllib.request.urlopen(urllib.request.Request(url, body, h, method=method), timeout=600) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            text = e.read()
            if e.code in (403, 429):
                wait = int(e.headers.get("retry-after") or 0)
                if e.headers.get("x-ratelimit-remaining") == "0":
                    wait = max(wait, int(e.headers["x-ratelimit-reset"]) - time.time())
                wait = max(wait, 90)
                print(f"esperar {wait:.0f}s: {text[:120]}", flush=True)
                with gate:
                    resume[0] = max(resume[0], time.time() + wait)
            elif e.code < 500:
                return e.code, text
            else:
                time.sleep(10)
        except OSError as e:
            print("rede:", e, flush=True)
            time.sleep(10)
        finally:
            if hasattr(body, "close"):
                body.close()
        if time.time() > END:
            break
    return 0, b"desisti"


def assets(rid):
    out = []
    for p in range(1, 12):
        s, t = call("GET", f"{API}/releases/{rid}/assets?per_page=100&page={p}")
        assert s == 200, t
        got = json.loads(t)
        out += got
        if len(got) < 100:
            return out


def one(rid, x, there):
    old = there.get(x["name"])
    if old and old["state"] == "uploaded" and old["digest"] == x["digest"]:
        return None
    if time.time() > END:
        return "ficou para a próxima"
    if old:  # um envio cortado, neste release novo
        call("DELETE", f"{API}/releases/assets/{old['id']}")
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d, "a")
        src = f"https://github.com/{REPO}/releases/download/{x['from']}/{urllib.parse.quote(x['name'])}"
        for n in range(6):
            try:
                h = hashlib.sha256()
                with urllib.request.urlopen(src, timeout=300) as r, open(f, "wb") as w:
                    while b := r.read(1 << 20):
                        h.update(b)
                        w.write(b)
                if "sha256:" + h.hexdigest() == x["digest"]:
                    break
            except OSError as e:
                print(x["name"], e, flush=True)
            time.sleep(5 * (n + 1))
        else:
            return "não baixou inteiro"
        url = f"https://uploads.github.com/repos/{REPO}/releases/{rid}/assets?name={urllib.parse.quote(x['name'])}"
        s, t = call("POST", url, f, {"Content-Type": "application/octet-stream", "Content-Length": str(x["size"])})
    if s != 201:
        return f"{s} {t[:150]}"
    r = json.loads(t)
    if r["name"] != x["name"] or r.get("digest") not in (None, x["digest"]):
        return f"chegou diferente: {r['name']}"
    print("ok", x["name"], flush=True)
    return None


bad = 0
for rid, files in json.loads((HERE / "lista.json").read_text()).items():
    there = {a["name"]: a for a in assets(rid)}
    with cf.ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda x: one(rid, x, there), files))
    for x, r in zip(files, res):
        if r:
            print("FALTOU", x["name"], r)
    now = {a["name"]: a for a in assets(rid)}
    good = sum(1 for x in files if (a := now.get(x["name"])) and a["state"] == "uploaded" and a["digest"] == x["digest"] and a["size"] == x["size"])
    print(f"CONFERIDO {rid}: {good} de {len(files)}, no release {len(now)}", flush=True)
    bad += good != len(files) or len(now) != len(files)
sys.exit(bool(bad))
