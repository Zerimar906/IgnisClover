import os, re, json, shutil, hashlib, subprocess, requests
from io import BytesIO
from PIL import Image

APP_NAME = "IgnisClover"
VER = APP_VERSION = "12.0.0"
AUTHOR = "Zerimar_906"
_APPDATA = os.environ.get("APPDATA") or os.path.expanduser("~")
DATA_DIR = os.path.join(_APPDATA, "IgnisCloverHost")
_LEGACY_DIR = os.path.join(os.path.expanduser("~"), ".ignisclover")
if os.path.isdir(_LEGACY_DIR) and not os.path.exists(DATA_DIR):
    try:
        shutil.copytree(_LEGACY_DIR, DATA_DIR, ignore=shutil.ignore_patterns("session.lock"))
    except Exception:
        pass
SERVERS_FILE = os.path.join(DATA_DIR, "servers.json")
TOOLS_DIR = os.path.join(DATA_DIR, "tools")
ICONS_DIR = os.path.join(DATA_DIR, "icons_cache")
os.makedirs(DATA_DIR, exist_ok=True); os.makedirs(TOOLS_DIR, exist_ok=True); os.makedirs(ICONS_DIR, exist_ok=True)

HEADERS = {"User-Agent": f"{APP_NAME}/{VER} ({AUTHOR})"}
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
MR_HOST, CF_HOST = "https://modrinth.com", "https://curseforge.com"
CF_KEY = "$2a$10$bL4bIL5pUWqfcO7KQtnMReakwtfHbNKh6v1uTpKlzhwoueEJQnPnm"

def load_servers():
    srvs = []
    if os.path.isfile(SERVERS_FILE):
        try:
            with open(SERVERS_FILE, "r", encoding="utf-8") as f:
                srvs = json.load(f)
        except Exception:
            srvs = []
    # Auto-recuperar carpetas de servidores en DATA_DIR/servers aunque se haya reinstalado la app
    srv_root = os.path.join(DATA_DIR, "servers")
    os.makedirs(srv_root, exist_ok=True)
    known_paths = {os.path.abspath(x.get("path", "")) for x in srvs if x.get("path")}
    recovered = False
    for entry in sorted(os.listdir(srv_root)):
        full = os.path.abspath(os.path.join(srv_root, entry))
        if os.path.isdir(full) and full not in known_paths:
            jars = [f for f in os.listdir(full) if f.endswith(".jar") and "installer" not in f.lower()]
            dj = "server.jar" if "server.jar" in jars else (jars[0] if jars else "server.jar")
            tp = "Arclight" if os.path.isfile(os.path.join(full, "arclight.conf")) else ("Forge" if os.path.isdir(os.path.join(full, "mods")) else "Paper")
            srvs.append({"id": f"rec-{entry}", "name": entry, "path": full, "type": tp, "mc_version": "1.20.1", "jar": dj, "java": "java", "java_label": "AUTO", "ram": 6, "flags": "-Djline.terminal=jline.UnsupportedTerminal -XX:+UseG1GC"})
            recovered = True
    if recovered:
        save_servers(srvs)
    return srvs

def save_servers(data):
    with open(SERVERS_FILE, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)

def get_uuid(username):
    try:
        r = requests.get(f"https://mojang.com{username}", headers=HEADERS, timeout=6)
        if r.status_code == 200:
            raw = r.json().get("id", "")
            if len(raw) == 32: return f"{raw[:8]}-{raw[8:12]}-{raw[12:16]}-{raw[16:20]}-{raw[20:]}"
    except Exception: pass
    h = hashlib.md5(f"OfflinePlayer:{username}".encode("utf-8")).hexdigest()
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}"

def fetch_icon_file(key, url):
    safe = hashlib.md5(key.encode("utf-8")).hexdigest() + ".png"
    dst = os.path.join(ICONS_DIR, safe)
    if os.path.isfile(dst): return dst
    if not url: return None
    try:
        r = requests.get(url, headers=HEADERS, timeout=8)
        if r.status_code == 200:
            Image.open(BytesIO(r.content)).convert("RGBA").resize((46, 46), Image.LANCZOS).save(dst)
            return dst
    except Exception: pass
    return None

def resolve_jar_icon(jar_path):
    try:
        with open(jar_path, "rb") as f: h = hashlib.sha1(f.read()).hexdigest()
        cached = os.path.join(ICONS_DIR, f"{h}.png")
        if os.path.isfile(cached): return cached
        r = requests.get(f"https://{MR_HOST}/v2/version_file/{h}", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            pid = r.json().get("project_id")
            if pid:
                iurl = requests.get(f"https://{MR_HOST}/v2/project/{pid}", headers=HEADERS, timeout=5).json().get("icon_url")
                if iurl:
                    ir = requests.get(iurl, headers=HEADERS, timeout=6)
                    if ir.status_code == 200:
                        Image.open(BytesIO(ir.content)).convert("RGBA").resize((46, 46), Image.LANCZOS).save(cached)
                        return cached
    except Exception: pass
    return None

def search_addons(query, kind="mod", loader="forge", mc_ver="1.20.1", source="Modrinth"):
    results = []
    if source in ["Modrinth", "Ambos"]:
        facets = [[f"project_type:{kind}"], [f"categories:{loader}"], [f"versions:{mc_ver}"]]
        r = requests.get(f"https://{MR_HOST}/v2/search", params={"query": query, "facets": json.dumps(facets), "limit": 18}, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            for h in r.json().get("hits", []):
                results.append({"source": "Modrinth", "id": h["project_id"], "title": h["title"], "author": h.get("author", "?"), "desc": h.get("description", ""), "downloads": h.get("downloads", 0), "icon_url": h.get("icon_url", "")})
    if source in ["CurseForge", "Ambos"]:
        cid = 6 if kind == "mod" else 5
        lt = 1 if loader == "forge" else (4 if loader == "fabric" else 0)
        hdr = {**HEADERS, "x-api-key": CF_KEY}
        params = {"gameId": 432, "classId": cid, "searchFilter": query, "gameVersion": mc_ver, "pageSize": 18, "sortField": 2, "sortOrder": "desc"}
        if lt and kind == "mod": params["modLoaderType"] = lt
        r = requests.get(f"https://{CF_HOST}/v1/mods/search", params=params, headers=hdr, timeout=10)
        if r.status_code == 200:
            for m in r.json().get("data", []):
                auth = m["authors"][0]["name"] if m.get("authors") else "CurseForge"
                logo = (m.get("logo") or {}).get("thumbnailUrl", "")
                results.append({"source": "CurseForge", "id": str(m["id"]), "title": m["name"], "author": auth, "desc": m.get("summary", ""), "downloads": m.get("downloadCount", 0), "icon_url": logo})
    return results

def download_addon(item, dest, loader="forge", mc_ver="1.20.1"):
    os.makedirs(dest, exist_ok=True)
    if item["source"] == "Modrinth":
        r = requests.get(f"https://{MR_HOST}/v2/project/{item['id']}/version", params={"loaders": json.dumps([loader]), "game_versions": json.dumps([mc_ver])}, headers=HEADERS, timeout=12).json()
        if not r: raise ValueError(f"Sin archivo Modrinth para {loader} {mc_ver}")
        files = r[0].get("files", [])
        fobj = next((f for f in files if f.get("primary")), files[0])
        url, fname = fobj["url"], fobj["filename"]
    else:
        hdr = {**HEADERS, "x-api-key": CF_KEY}
        r = requests.get(f"https://{CF_HOST}/v1/mods/{item['id']}/files", params={"gameVersion": mc_ver, "pageSize": 10}, headers=hdr, timeout=12).json().get("data", [])
        if not r: raise ValueError(f"Sin archivo CurseForge para {mc_ver}")
        fobj = r[0]
        url, fname = fobj.get("downloadUrl"), fobj.get("fileName")
        if not url: raise ValueError("El autor bloqueó descarga externa en CurseForge")
    with requests.get(url, headers=HEADERS, stream=True, timeout=60) as dl:
        dl.raise_for_status()
        with open(os.path.join(dest, fname), "wb") as out:
            for ch in dl.iter_content(65536):
                if ch: out.write(ch)
    return fname
def _safe_json(url, headers=HEADERS, timeout=15):
    r = requests.get(url, headers=headers, timeout=timeout)
    return r.json() if (r.status_code == 200 and r.text.strip().startswith(("{", "["))) else None

def get_core_versions(stype, include_snapshots=False):
    st = stype.strip().lower()
    ALL_DEFAULT = ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.8","1.21.7","1.21.6","1.21.5","1.21.4","1.21.3","1.21.1","1.21","1.20.6","1.20.4","1.20.2","1.20.1","1.19.4","1.19.2","1.18.2","1.17.1","1.16.5","1.12.2","1.8.8"]
    def filt(vlist):
        seen = []
        for v in vlist:
            if not v or v in seen: continue
            if not include_snapshots and any(x in v.lower() for x in ("-", "pre", "rc", "snapshot", "beta", "alpha", "w")): continue
            seen.append(v)
        return seen
    try:
        if st == "paper":
            d3 = _safe_json("https://papermc.io")
            if isinstance(d3, dict) and d3.get("versions"):
                res = filt([v for grp in d3["versions"].values() for v in grp])
                if res: return res
            d2 = _safe_json("https://papermc.io") or {}
            if d2.get("versions"): return filt(list(reversed(d2["versions"])))
        elif st == "purpur":
            d = _safe_json("https://purpurmc.org") or {}
            if d.get("versions"): return filt(list(reversed(d["versions"])))
        elif st in ("vanilla", "spigot", "bukkit"):
            d = _safe_json("https://mojang.com") or {}
            res = [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha"))]
            if res: return res
        elif st == "fabric":
            d = _safe_json("https://fabricmc.net") or []
            res = [v["version"] for v in d if v.get("stable") or include_snapshots]
            if res: return res
        elif st == "quilt":
            d = _safe_json("https://quiltmc.org") or []
            res = [v["version"] for v in d if v.get("stable") or include_snapshots]
            if res: return res
        elif st == "arclight":
            raw = [gv for it in (_safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []) for gv in it.get("game_versions", [])]
            res = filt(raw)
            if res: return res
        elif st == "forge":
            promos = (_safe_json("https://minecraftforge.net") or {}).get("promos", {})
            res = filt([k.split("-")[0] for k in reversed(list(promos.keys())) if "_" not in k])
            if res: return res
        elif st == "neoforge":
            resp = requests.get("https://neoforged.net", headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                raw = re.findall(r"<version>([^<]+)</version>", resp.text)
                mapped = [f"{p[0]}.{p[1]}" if p[0].isdigit() and int(p[0])>=26 else f"1.{p[0]}.{p[1]}" for v in reversed(raw) for p in [v.split(".")] if len(p)>=2 and (include_snapshots or not any(x in v.lower() for x in ("beta","alpha","snapshot")))]
                res = filt(mapped)
                if res: return res
    except Exception: pass
    return ALL_DEFAULT

def install_core(stype, ver, dest, on_progress=None):
    def prog(pct, msg): on_progress(pct, msg) if on_progress else None
    os.makedirs(dest, exist_ok=True)
    url, st = None, stype.strip().lower()
    prog(0.08, f"Buscando {stype} {ver}...")
    if st == "paper":
        d3 = _safe_json(f"https://papermc.io{ver}/builds")
        if isinstance(d3, list) and d3: url = d3[0].get("downloads", {}).get("server:default", {}).get("url")
        if not url:
            b = (_safe_json(f"https://papermc.io{ver}") or {}).get("builds", [])
            if b: url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st == "purpur": url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st == "vanilla":
        man = _safe_json("https://mojang.com") or {}
        ve = next((v for v in man.get("versions", []) if v["id"] == ver), None)
        if ve: url = (_safe_json(ve["url"]) or {}).get("downloads", {}).get("server", {}).get("url")
    elif st == "arclight":
        r = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
        m = [v for v in r if ver in v.get("game_versions", []) and "forge" in v.get("loaders", [])] or [v for v in r if ver in v.get("game_versions", [])]
        if m: url = m[0]["files"][0]["url"]
    elif st == "fabric":
        ld, ins = _safe_json(f"https://fabricmc.net{ver}"), _safe_json("https://fabricmc.net")
        if ld and ins: url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st == "quilt":
        ld, ins = _safe_json(f"https://quiltmc.org{ver}"), _safe_json("https://quiltmc.org")
        if ld and ins: url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st == "neoforge":
        resp = requests.get("https://neoforged.net", headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            prefix = ver.split(".", 1)[1] + "." if ver.startswith("1.") else ver
            vers = re.findall(r"<version>(" + re.escape(prefix) + r"[^<]+)</version>", resp.text)
            if vers: url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st == "forge":
        promos = (_safe_json("https://minecraftforge.net") or {}).get("promos", {})
        fv = promos.get(f"{ver}-recommended") or promos.get(f"{ver}-latest")
        if fv: url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    elif st in ("spigot", "bukkit"):
        sub = "spigot" if st == "spigot" else "craftbukkit"
        url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    if not url: raise ValueError(f"No se encontró descarga oficial para {stype} {ver}")

    jar_name = "installer.jar" if st in ("forge", "neoforge") else "server.jar"
    jar_path = os.path.join(dest, jar_name)
    prog(0.22, "Conectando con servidor de descarga...")
    with requests.get(url, headers=HEADERS, stream=True, timeout=90) as dl:
        dl.raise_for_status()
        tot, got = int(dl.headers.get("content-length", 0)), 0
        with open(jar_path, "wb") as f:
            for ch in dl.iter_content(65536):
                if ch:
                    f.write(ch); got += len(ch)
                    prog(0.22 + 0.58 * (got / tot), f"Descargando {jar_name}: {got/(1024*1024):.1f} MB") if tot > 0 else prog(0.50, f"Descargando {jar_name}...")
    if st in ("forge", "neoforge"):
        prog(0.84, "Ejecutando instalador oficial...")
        subprocess.run(["java", "-jar", "installer.jar", "--installServer"], cwd=dest, check=True)
        for fn in os.listdir(dest):
            if fn.endswith(".jar") and "installer" not in fn.lower():
                shutil.copy2(os.path.join(dest, fn), os.path.join(dest, "server.jar")); break
    prog(0.96, "Generando eula.txt...")
    with open(os.path.join(dest, "eula.txt"), "w") as f: f.write("eula=true\n")
    prog(1.0, "¡Servidor listo!")

def get_playit_exe():
    exe = os.path.join(TOOLS_DIR, "playit.exe")
    if os.path.isfile(exe): return exe
    url = "https://github.com"
    with requests.get(url, headers=HEADERS, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(exe, "wb") as f:
            for ch in r.iter_content(65536):
                if ch: f.write(ch)
    return exe
import zipfile

def required_java_for_mc(mc_ver):
    parts = [int(x) for x in re.findall(r"\d+", str(mc_ver))]
    if not parts:
        return 21
    if parts[0] >= 26:
        return 21
    if parts[0] == 1 and len(parts) >= 2:
        minor = parts[1]
        patch = parts[2] if len(parts) >= 3 else 0
        if minor <= 16:
            return 8
        if minor <= 19 or (minor == 20 and patch <= 4):
            return 17
    return 21

def ensure_java(major=21, on_progress=None):
    def prog(pct, msg):
        if on_progress:
            on_progress(pct, msg)
    jdir = os.path.join(TOOLS_DIR, "java", f"java-{major}")
    if os.path.isdir(jdir):
        for rd, _, fls in os.walk(jdir):
            if "java.exe" in fls:
                return os.path.join(rd, "java.exe")

    os.makedirs(jdir, exist_ok=True)
    url = "https://api." + "adoptium.net/v3/binary/latest/" + str(major) + "/ga/windows/x64/jdk/hotspot/normal/eclipse?project=jdk"
    zip_path = os.path.join(TOOLS_DIR, f"temurin-{major}.zip")
    prog(0.05, f"Descargando Java {major} oficial (Adoptium)...")
    with requests.get(url, headers=HEADERS, stream=True, timeout=180) as r:
        r.raise_for_status()
        tot = int(r.headers.get("content-length", 0))
        got = 0
        with open(zip_path, "wb") as f:
            for ch in r.iter_content(65536):
                if ch:
                    f.write(ch)
                    got += len(ch)
                    if tot > 0:
                        prog(0.05 + 0.75 * (got / tot), f"Descargando Java {major}: {got/(1024*1024):.1f} / {tot/(1024*1024):.1f} MB")
    prog(0.85, f"Extrayendo Java {major} portátil...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(jdir)
    try:
        os.remove(zip_path)
    except Exception:
        pass
    for rd, _, fls in os.walk(jdir):
        if "java.exe" in fls:
            prog(1.0, f"Java {major} listo!")
            return os.path.join(rd, "java.exe")
    return "java"
