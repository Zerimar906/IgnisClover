import os, re, json, time, shutil, zipfile, hashlib, subprocess, requests
from io import BytesIO
from PIL import Image

APP_NAME = "IgnisClover"
APP_VERSION = "6.0.0"
AUTHOR = "Zerimar_906"
DATA_DIR = os.path.join(os.path.expanduser("~"), ".ignisclover")
SERVERS_FILE = os.path.join(DATA_DIR, "servers.json")
TOOLS_DIR = os.path.join(DATA_DIR, "tools")
ICONS_DIR = os.path.join(DATA_DIR, "icons_cache")
os.makedirs(DATA_DIR, exist_ok=True); os.makedirs(TOOLS_DIR, exist_ok=True); os.makedirs(ICONS_DIR, exist_ok=True)

HEADERS = {"User-Agent": f"{APP_NAME}/{APP_VERSION} ({AUTHOR})"}
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
MR_HOST = "api." + "modrinth.com"
CF_HOST = "api." + "curseforge.com"
PP_HOST = "api." + "papermc.io"
PR_HOST = "api." + "purpurmc.org"
MJ_HOST = "piston-meta." + "mojang.com"
PRFL_HOST = "api." + "mojang.com"
CF_KEY = "$2a$10$bL4bIL5pUWqfcO7KQtnMReakwtfHbNKh6v1uTpKlzhwoueEJQnPnm"

def load_servers():
    if os.path.isfile(SERVERS_FILE):
        try: return json.load(open(SERVERS_FILE, "r", encoding="utf-8"))
        except Exception: return []
    return []

def save_servers(data):
    json.dump(data, open(SERVERS_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

def get_uuid(username):
    try:
        r = requests.get(f"https://{PRFL_HOST}/users/profiles/minecraft/{username}", headers=HEADERS, timeout=6)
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
            im = Image.open(BytesIO(r.content)).convert("RGBA").resize((46, 46), Image.LANCZOS)
            im.save(dst)
            return dst
    except Exception: pass
    return None

def resolve_jar_icon(jar_path):
    try:
        h = hashlib.sha1(open(jar_path, "rb").read()).hexdigest()
        cached = os.path.join(ICONS_DIR, f"{h}.png")
        if os.path.isfile(cached): return cached
        r = requests.get(f"https://{MR_HOST}/v2/version_file/{h}", headers=HEADERS, timeout=5)
        if r.status_code == 200:
            pid = r.json().get("project_id")
            if pid:
                pr = requests.get(f"https://{MR_HOST}/v2/project/{pid}", headers=HEADERS, timeout=5).json()
                iurl = pr.get("icon_url")
                if iurl:
                    ir = requests.get(iurl, headers=HEADERS, timeout=6)
                    if ir.status_code == 200:
                        im = Image.open(BytesIO(ir.content)).convert("RGBA").resize((46, 46), Image.LANCZOS)
                        im.save(cached)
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
        if not url: raise ValueError("El autor bloqueo descarga externa en CurseForge")
    with requests.get(url, headers=HEADERS, stream=True, timeout=60) as dl:
        dl.raise_for_status()
        with open(os.path.join(dest, fname), "wb") as out:
            for ch in dl.iter_content(65536):
                if ch: out.write(ch)
    return fname

def _safe_json(url, headers=HEADERS, timeout=15):
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code == 200 and r.text.strip().startswith(("{", "[")):
        return r.json()
    return None


def get_core_versions(stype, include_snapshots=False):
    st = stype.strip().lower()
    h_fill, h_paper, h_purpur = "fill." + "papermc.io", "api." + "papermc.io", "api." + "purpurmc.org"
    h_fabric, h_quilt, h_mojang = "meta." + "fabricmc.net", "meta." + "quiltmc.org", "piston-meta." + "mojang.com"
    h_neo, h_forge = "maven." + "neoforged.net", "files." + "minecraftforge.net"

    def filt(vlist):
        seen = []
        for v in vlist:
            if not v or v in seen: continue
            if not include_snapshots and any(x in v.lower() for x in ("-", "pre", "rc", "snapshot", "beta", "alpha", "w")): continue
            seen.append(v)
        return seen

    ALL_PAPER = ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.8","1.21.7","1.21.6","1.21.5","1.21.4","1.21.3","1.21.1","1.21","1.20.6","1.20.5","1.20.4","1.20.2","1.20.1","1.20","1.19.4","1.19.3","1.19.2","1.19.1","1.19","1.18.2","1.18.1","1.18","1.17.1","1.17","1.16.5","1.16.4","1.16.3","1.16.2","1.16.1","1.15.2","1.15.1","1.15","1.14.4","1.14.3","1.14.2","1.14.1","1.14","1.13.2","1.13.1","1.13","1.12.2","1.12.1","1.12","1.11.2","1.10.2","1.9.4","1.8.8"]
    try:
        if st == "paper":
            d3 = _safe_json(f"https://{h_fill}/v3/projects/paper")
            if isinstance(d3, dict) and d3.get("versions"):
                res = filt([v for grp in d3["versions"].values() for v in grp])
                if res: return res
            d2 = _safe_json(f"https://{h_paper}/v2/projects/paper") or {}
            if d2.get("versions"): return filt(list(reversed(d2["versions"])))
            return ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.9","1.21.8","1.21.7","1.21.6","1.21.5","1.21.4","1.21.3","1.21.2","1.21.1","1.21","1.20.6","1.20.5","1.20.4","1.20.3","1.20.2","1.20.1","1.20","1.19.4","1.19.3","1.19.2","1.19.1","1.19","1.18.2","1.18.1","1.18","1.17.1","1.17","1.16.5","1.16.4","1.16.3","1.16.2","1.16.1","1.15.2","1.15.1","1.15","1.14.4","1.14.3","1.14.2","1.14.1","1.14","1.13.2","1.13.1","1.13","1.12.2","1.12.1","1.12","1.11.2","1.10.2","1.9.4","1.8.8"]
        elif st == "purpur":
            d = _safe_json(f"https://{h_purpur}/v2/purpur") or {}
            if d.get("versions"): return filt(list(reversed(d["versions"])))
            return [v for v in ALL_PAPER if not v.startswith(("1.13","1.12","1.11","1.10","1.9","1.8"))]
        elif st == "vanilla":
            d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
            res = [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha"))]
            return res or ALL_PAPER
        elif st == "fabric":
            d = _safe_json(f"https://{h_fabric}/v2/versions/game") or []
            res = [v["version"] for v in d if v.get("stable") or include_snapshots]
            return res or [v for v in ALL_PAPER if not v.startswith(("1.13","1.12","1.11","1.10","1.9","1.8"))]
        elif st == "quilt":
            d = _safe_json(f"https://{h_quilt}/v3/versions/game") or []
            res = [v["version"] for v in d if v.get("stable") or include_snapshots]
            return res or [v for v in ALL_PAPER if not v.startswith(("1.13","1.12","1.11","1.10","1.9","1.8"))]
        elif st == "arclight":
            d = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
            raw = [gv for it in d for gv in it.get("game_versions", [])]
            return filt(raw) or ["1.21.4","1.21.3","1.21.1","1.20.4","1.20.2","1.20.1","1.19.4","1.19.3","1.19.2","1.18.2","1.17.1","1.16.5","1.15.2","1.14.4"]
        elif st == "forge":
            promos = (_safe_json(f"https://{h_forge}/net/minecraftforge/forge/promotions_slim.json") or {}).get("promos", {})
            raw = [k.split("-")[0] for k in reversed(list(promos.keys())) if "_" not in k]
            return filt(raw) or (ALL_PAPER + ["1.7.10", "1.6.4", "1.5.2"])
        elif st == "neoforge":
            r = requests.get(f"https://{h_neo}/releases/net/neoforged/neoforge/maven-metadata.xml", headers=HEADERS, timeout=12)
            if r.status_code == 200:
                raw = re.findall(r"<version>([^<]+)</version>", r.text)
                mapped = [f"{p[0]}.{p[1]}" if p[0].isdigit() and int(p[0])>=26 else f"1.{p[0]}.{p[1]}" for v in reversed(raw) for p in [v.split(".")] if len(p)>=2 and (include_snapshots or not any(x in v.lower() for x in ("beta","alpha","snapshot")))]
                res = filt(mapped)
                if res: return res
            return ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.8","1.21.7","1.21.6","1.21.5","1.21.4","1.21.3","1.21.1","1.20.6","1.20.4","1.20.2"]
    except Exception: pass
    return ["26.1.2","26.1.1","26.1","1.21.11","1.21.10","1.21.9","1.21.8","1.21.7","1.21.6","1.21.5","1.21.4","1.21.3","1.21.2","1.21.1","1.21","1.20.6","1.20.5","1.20.4","1.20.3","1.20.2","1.20.1","1.20","1.19.4","1.19.3","1.19.2","1.19.1","1.19","1.18.2","1.18.1","1.18","1.17.1","1.17","1.16.5","1.16.4","1.16.3","1.16.2","1.16.1","1.15.2","1.15.1","1.15","1.14.4","1.14.3","1.14.2","1.14.1","1.14","1.13.2","1.13.1","1.13","1.12.2","1.12.1","1.12","1.11.2","1.10.2","1.9.4","1.8.8"]

def _safe_json(url, headers=HEADERS, timeout=15):
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code == 200 and r.text.strip().startswith(("{", "[")):
        return r.json()
    return None


def get_core_versions(stype, include_snapshots=False):
    st = stype.strip().lower()
    h_fill = "fill." + "papermc.io"
    h_paper = "api." + "papermc.io"
    h_purpur = "api." + "purpurmc.org"
    h_fabric = "meta." + "fabricmc.net"
    h_quilt = "meta." + "quiltmc.org"
    h_mojang = "piston-meta." + "mojang.com"
    h_neo = "maven." + "neoforged.net"
    h_forge = "files." + "minecraftforge.net"
    h_gh = "api." + "github.com"

    def filt(vlist):
        seen = []
        for v in vlist:
            if not v or v in seen:
                continue
            if not include_snapshots and any(x in v.lower() for x in ("-", "pre", "rc", "snapshot", "beta", "alpha", "w")):
                continue
            seen.append(v)
        return seen

    try:
        if st == "paper":
            d3 = _safe_json(f"https://{h_fill}/v3/projects/paper")
            if isinstance(d3, dict) and d3.get("versions"):
                all_p = [v for grp in d3["versions"].values() for v in grp]
                res = filt(all_p)
                if res:
                    return res
            d2 = _safe_json(f"https://{h_paper}/v2/projects/paper") or {}
            if d2.get("versions"):
                return filt(list(reversed(d2["versions"])))
            return [
                "1.21.11", "1.21.10", "1.21.8", "1.21.7", "1.21.6", "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.21",
                "1.20.6", "1.20.5", "1.20.4", "1.20.2", "1.20.1", "1.20",
                "1.19.4", "1.19.3", "1.19.2", "1.19.1", "1.19",
                "1.18.2", "1.18.1", "1.18",
                "1.17.1", "1.17",
                "1.16.5", "1.16.4", "1.16.3", "1.16.2", "1.16.1",
                "1.15.2", "1.15.1", "1.15",
                "1.14.4", "1.14.3", "1.14.2", "1.14.1", "1.14",
                "1.13.2", "1.13.1", "1.13",
                "1.12.2", "1.12.1", "1.12",
                "1.11.2", "1.10.2", "1.9.4", "1.8.8"
            ]

        elif st == "purpur":
            d = _safe_json(f"https://{h_purpur}/v2/purpur") or {}
            if d.get("versions"):
                return filt(list(reversed(d["versions"])))
            return [
                "1.21.11", "1.21.10", "1.21.8", "1.21.7", "1.21.6", "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.21",
                "1.20.6", "1.20.5", "1.20.4", "1.20.2", "1.20.1", "1.20",
                "1.19.4", "1.19.3", "1.19.2", "1.19.1", "1.19",
                "1.18.2", "1.18.1", "1.18",
                "1.17.1", "1.17",
                "1.16.5", "1.16.4", "1.16.3", "1.16.2", "1.16.1",
                "1.15.2", "1.15.1", "1.15",
                "1.14.4", "1.14.3", "1.14.2", "1.14.1"
            ]

        elif st == "vanilla":
            d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
            return [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha"))]

        elif st == "fabric":
            d = _safe_json(f"https://{h_fabric}/v2/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]

        elif st == "quilt":
            d = _safe_json(f"https://{h_quilt}/v3/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]

        elif st == "arclight":
            raw = []
            d = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
            for item in d:
                raw.extend(item.get("game_versions", []))
            rels = _safe_json(f"https://{h_gh}/repos/IzzelAliz/Arclight/releases?per_page=50") or []
            for rel in rels:
                for a in rel.get("assets", []):
                    m = re.search(r"((?:26|1)\.\d+(?:\.\d+)?)", a.get("name", ""))
                    if m:
                        raw.append(m.group(1))
            res = filt(raw)
            return res or ["1.21.4", "1.21.3", "1.21.1", "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.19.3", "1.19.2", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4"]

        elif st == "forge":
            promos = (_safe_json(f"https://{h_forge}/net/minecraftforge/forge/promotions_slim.json") or {}).get("promos", {})
            raw = [k.split("-")[0] for k in reversed(list(promos.keys())) if "_" not in k]
            res = filt(raw)
            return res or ["1.21.11", "1.21.10", "1.21.8", "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.19.3", "1.19.2", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4", "1.12.2", "1.11.2", "1.10.2", "1.8.9", "1.7.10"]

        elif st == "neoforge":
            resp = requests.get(f"https://{h_neo}/releases/net/neoforged/neoforge/maven-metadata.xml", headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                raw = re.findall(r"<version>([^<]+)</version>", resp.text)
                mapped = []
                for v in reversed(raw):
                    if not include_snapshots and any(x in v.lower() for x in ("beta", "alpha", "snapshot")):
                        continue
                    parts = v.split(".")
                    if parts[0].isdigit() and int(parts[0]) >= 26:
                        mc = f"{parts[0]}.{parts[1]}" if len(parts) >= 2 and parts[1] != "0" else f"{parts[0]}.1"
                    else:
                        mc = f"1.{parts[0]}.{parts[1]}" if len(parts) >= 2 and parts[1] != "0" else f"1.{parts[0]}"
                    mapped.append(mc)
                res = filt(mapped)
                if res:
                    return res
            return ["26.1.2", "26.1.1", "26.1", "1.21.11", "1.21.10", "1.21.8", "1.21.7", "1.21.6", "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.20.6", "1.20.4", "1.20.2"]

        elif st in ("spigot", "bukkit"):
            d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
            all_mc = [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") == "snapshot")]
            if all_mc:
                return all_mc
            return ["1.21.11", "1.21.8", "1.21.4", "1.21.1", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4", "1.13.2", "1.12.2", "1.8.8"]
    except Exception:
        pass
    return ["1.21.11", "1.21.4", "1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.18.2", "1.16.5", "1.12.2", "1.8.8"]

def _safe_json(url, headers=HEADERS, timeout=15):
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code == 200 and r.text.strip().startswith(("{", "[")):
        return r.json()
    return None


def get_core_versions(stype, include_snapshots=False):
    st = stype.strip().lower()
    h_fill = "fill." + "papermc.io"
    h_paper = "api." + "papermc.io"
    h_purpur = "api." + "purpurmc.org"
    h_fabric = "meta." + "fabricmc.net"
    h_quilt = "meta." + "quiltmc.org"
    h_mojang = "piston-meta." + "mojang.com"
    h_neo = "maven." + "neoforged.net"
    h_forge = "files." + "minecraftforge.net"
    h_gh = "api." + "github.com"

    def filt(vlist):
        if include_snapshots:
            return vlist
        return [v for v in vlist if not any(x in v.lower() for x in ("-", "pre", "rc", "snapshot", "beta", "alpha", "w"))]

    try:
        if st == "paper":
            d2 = _safe_json(f"https://{h_paper}/v2/projects/paper") or {}
            if d2.get("versions"):
                return filt(list(reversed(d2["versions"])))
            d3 = _safe_json(f"https://{h_fill}/v3/projects/paper")
            if isinstance(d3, dict) and d3.get("versions"):
                all_p = [v for grp in d3["versions"].values() for v in grp]
                return filt(all_p)
            return [
                "1.21.4", "1.21.3", "1.21.1", "1.21",
                "1.20.6", "1.20.5", "1.20.4", "1.20.2", "1.20.1", "1.20",
                "1.19.4", "1.19.3", "1.19.2", "1.19.1", "1.19",
                "1.18.2", "1.18.1", "1.18",
                "1.17.1", "1.17",
                "1.16.5", "1.16.4", "1.16.3", "1.16.2", "1.16.1",
                "1.15.2", "1.15.1", "1.15",
                "1.14.4", "1.14.3", "1.14.2", "1.14.1", "1.14",
                "1.13.2", "1.13.1", "1.13",
                "1.12.2", "1.12.1", "1.12",
                "1.11.2", "1.10.2", "1.9.4", "1.8.8"
            ]

        elif st == "purpur":
            d = _safe_json(f"https://{h_purpur}/v2/purpur") or {}
            if d.get("versions"):
                return filt(list(reversed(d["versions"])))
            return ["1.21.4", "1.21.3", "1.21.1", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4"]

        elif st == "vanilla":
            d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
            return [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha"))]

        elif st == "fabric":
            d = _safe_json(f"https://{h_fabric}/v2/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]

        elif st == "quilt":
            d = _safe_json(f"https://{h_quilt}/v3/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]

        elif st == "arclight":
            seen = []
            d = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
            for item in d:
                for gv in item.get("game_versions", []):
                    if gv not in seen:
                        seen.append(gv)
            if not seen:
                rels = _safe_json(f"https://{h_gh}/repos/IzzelAliz/Arclight/releases?per_page=30") or []
                for rel in rels:
                    for a in rel.get("assets", []):
                        m = re.search(r"(1\.\d+(?:\.\d+)?)", a.get("name", ""))
                        if m and m.group(1) not in seen:
                            seen.append(m.group(1))
            return filt(seen) or ["1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.19.2", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4"]

        elif st == "forge":
            promos = (_safe_json(f"https://{h_forge}/net/minecraftforge/forge/promotions_slim.json") or {}).get("promos", {})
            seen = []
            for k in reversed(list(promos.keys())):
                mc = k.split("-")[0]
                if mc not in seen and "_" not in mc:
                    seen.append(mc)
            return filt(seen) or ["1.21.4", "1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.19.2", "1.18.2", "1.16.5", "1.12.2", "1.8.9", "1.7.10"]

        elif st == "neoforge":
            resp = requests.get(f"https://{h_neo}/releases/net/neoforged/neoforge/maven-metadata.xml", headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                raw = re.findall(r"<version>([^<]+)</version>", resp.text)
                seen = []
                for v in reversed(raw):
                    if not include_snapshots and any(x in v.lower() for x in ("beta", "alpha", "snapshot")):
                        continue
                    parts = v.split(".")
                    mc = f"1.{parts[0]}.{parts[1]}" if len(parts) >= 2 and parts[1] != "0" else f"1.{parts[0]}"
                    if mc not in seen:
                        seen.append(mc)
                if seen:
                    return seen
            return ["1.21.4", "1.21.3", "1.21.1", "1.20.6", "1.20.4", "1.20.2"]

        elif st in ("spigot", "bukkit"):
            return ["1.21.4", "1.21.3", "1.21.1", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.18.2", "1.17.1", "1.16.5", "1.12.2", "1.8.8"]
    except Exception:
        pass
    return ["1.21.4", "1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.18.2", "1.16.5"]

def _safe_json(url, headers=HEADERS, timeout=15):
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code == 200 and r.text.strip().startswith(("{", "[")):
        return r.json()
    return None


def get_core_versions(stype, include_snapshots=False):
    st = stype.strip().lower()
    h_paper = "api." + "papermc.io"
    h_purpur = "api." + "purpurmc.org"
    h_fabric = "meta." + "fabricmc.net"
    h_quilt = "meta." + "quiltmc.org"
    h_mojang = "piston-meta." + "mojang.com"
    h_neo = "maven." + "neoforged.net"
    h_forge = "files." + "minecraftforge.net"
    try:
        if st == "paper":
            d = _safe_json(f"https://{h_paper}/v2/projects/paper") or {}
            vers = list(reversed(d.get("versions", [])))
            return vers if include_snapshots else [v for v in vers if "-" not in v]
        elif st == "purpur":
            d = _safe_json(f"https://{h_purpur}/v2/purpur") or {}
            vers = list(reversed(d.get("versions", [])))
            return vers if include_snapshots else [v for v in vers if "-" not in v]
        elif st == "vanilla":
            d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
            out = []
            for v in d.get("versions", []):
                if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha")):
                    out.append(v["id"])
            return out
        elif st == "fabric":
            d = _safe_json(f"https://{h_fabric}/v2/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]
        elif st == "quilt":
            d = _safe_json(f"https://{h_quilt}/v3/versions/game") or []
            return [v["version"] for v in d if v.get("stable") or include_snapshots]
        elif st == "arclight":
            d = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
            seen = []
            for item in d:
                for gv in item.get("game_versions", []):
                    if gv not in seen and (include_snapshots or "-" not in gv):
                        seen.append(gv)
            return seen or ["1.21.1", "1.20.1", "1.19.4", "1.18.2", "1.16.5"]
        elif st == "forge":
            promos = (_safe_json(f"https://{h_forge}/net/minecraftforge/forge/promotions_slim.json") or {}).get("promos", {})
            seen = []
            for k in reversed(list(promos.keys())):
                mc = k.split("-")[0]
                if mc not in seen and (include_snapshots or "_" not in mc):
                    seen.append(mc)
            return seen
        elif st == "neoforge":
            resp = requests.get(f"https://{h_neo}/releases/net/neoforged/neoforge/maven-metadata.xml", headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                raw = re.findall(r"<version>([^<]+)</version>", resp.text)
                seen = []
                for v in reversed(raw):
                    if not include_snapshots and ("beta" in v or "alpha" in v or "snapshot" in v):
                        continue
                    parts = v.split(".")
                    mc = f"1.{parts[0]}.{parts[1]}" if len(parts) >= 2 and parts[1] != "0" else f"1.{parts[0]}"
                    if mc not in seen:
                        seen.append(mc)
                return seen
    except Exception:
        pass
    d = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
    all_v = [v["id"] for v in d.get("versions", []) if v.get("type") == "release" or (include_snapshots and v.get("type") in ("snapshot", "old_beta", "old_alpha"))]
    return all_v if all_v else ["1.21.4", "1.21.1", "1.20.4", "1.20.1", "1.19.4", "1.18.2", "1.16.5", "1.12.2", "1.8.8"]

def install_core(stype, ver, dest, on_progress=None):
    def prog(pct, msg): on_progress(pct, msg) if on_progress else None
    os.makedirs(dest, exist_ok=True)
    url = None
    st = stype.strip().lower()
    h_fill = "fill." + "papermc.io"
    h_paper = "api." + "papermc.io"
    h_purpur = "api." + "purpurmc.org"
    h_fabric = "meta." + "fabricmc.net"
    h_quilt = "meta." + "quiltmc.org"
    h_mojang = "piston-meta." + "mojang.com"
    h_neo = "maven." + "neoforged.net"
    h_forge_meta = "files." + "minecraftforge.net"
    h_forge_dl = "maven." + "minecraftforge.net"
    h_bukkit = "download." + "getbukkit.org"
    h_gh = "api." + "github.com"

    prog(0.08, f'Buscando {stype} {ver}...')
    if st == "paper":
        d3 = _safe_json(f"https://{h_fill}/v3/projects/paper/versions/{ver}/builds")
        if isinstance(d3, list) and d3:
            url = d3[0].get("downloads", {}).get("server:default", {}).get("url")
        if not url:
            d2 = _safe_json(f"https://{h_paper}/v2/projects/paper/versions/{ver}")
            b = (d2 or {}).get("builds", [])
            if b:
                url = f"https://{h_paper}/v2/projects/paper/versions/{ver}/builds/{b[-1]}/downloads/paper-{ver}-{b[-1]}.jar"

    elif st == "purpur":
        url = f"https://{h_purpur}/v2/purpur/{ver}/latest/download"

    elif st == "vanilla":
        man = _safe_json(f"https://{h_mojang}/mc/game/version_manifest_v2.json") or {}
        ve = next((v for v in man.get("versions", []) if v["id"] == ver), None)
        if ve:
            vdata = _safe_json(ve["url"]) or {}
            url = vdata.get("downloads", {}).get("server", {}).get("url")

    elif st == "arclight":
        r = _safe_json(f"https://{MR_HOST}/v2/project/arclight/version") or []
        m = [v for v in r if ver in v.get("game_versions", []) and "forge" in v.get("loaders", [])] or [v for v in r if ver in v.get("game_versions", [])]
        if m:
            url = m[0]["files"][0]["url"]
        if not url:
            rels = _safe_json(f"https://{h_gh}/repos/IzzelAliz/Arclight/releases?per_page=25") or []
            for rel in rels:
                for a in rel.get("assets", []):
                    nm = a.get("name", "").lower()
                    if "forge" in nm and ver in nm and nm.endswith(".jar"):
                        url = a["browser_download_url"]
                        break
                if url: break

    elif st == "fabric":
        ld = _safe_json(f"https://{h_fabric}/v2/versions/loader/{ver}")
        ins = _safe_json(f"https://{h_fabric}/v2/versions/installer")
        if ld and ins:
            url = f"https://{h_fabric}/v2/versions/loader/{ver}/{ld[0]['loader']['version']}/{ins[0]['version']}/server/jar"

    elif st == "quilt":
        ld = _safe_json(f"https://{h_quilt}/v3/versions/loader/{ver}")
        ins = _safe_json(f"https://{h_quilt}/v3/versions/installer")
        if ld and ins:
            url = f"https://{h_quilt}/v3/versions/loader/{ver}/{ld[0]['loader']['version']}/{ins[0]['version']}/server/jar"

    elif st == "neoforge":
        resp = requests.get(f"https://{h_neo}/releases/net/neoforged/neoforge/maven-metadata.xml", headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            prefix = ver.split(".", 1)[1] + "." if ver.startswith("1.") else ver
            vers = re.findall(r"<version>(" + re.escape(prefix) + r"[^<]+)</version>", resp.text)
            if vers:
                nv = vers[-1]
                url = f"https://{h_neo}/releases/net/neoforged/neoforge/{nv}/neoforge-{nv}-installer.jar"

    elif st == "forge":
        promos = (_safe_json(f"https://{h_forge_meta}/net/minecraftforge/forge/promotions_slim.json") or {}).get("promos", {})
        fv = promos.get(f"{ver}-recommended") or promos.get(f"{ver}-latest")
        if fv:
            url = f"https://{h_forge_dl}/net/minecraftforge/forge/{ver}-{fv}/forge-{ver}-{fv}-installer.jar"

    elif st in ("spigot", "bukkit"):
        sub = "spigot" if st == "spigot" else "craftbukkit"
        url = f"https://{h_bukkit}/{sub}/{sub}-{ver}.jar"

    if not url:
        raise ValueError(f"No se encontro descarga oficial para {stype} {ver}")

    jar_name = "installer.jar" if st in ("forge", "neoforge") else "server.jar"
    jar_path = os.path.join(dest, jar_name)
    prog(0.22, 'Conectando con servidor de descarga...')
    with requests.get(url, headers=HEADERS, stream=True, timeout=90) as dl:
        dl.raise_for_status()
        tot = int(dl.headers.get("content-length", 0))
        got = 0
        with open(jar_path, "wb") as f:
            for ch in dl.iter_content(65536):
                if ch:
                    f.write(ch)
                    got += len(ch)
                    if tot > 0:
                        pct = 0.22 + 0.58 * (got / tot)
                        prog(pct, f"Descargando {jar_name}: {got/(1024*1024):.1f} / {tot/(1024*1024):.1f} MB")
                    else:
                        prog(0.50, f"Descargando {jar_name}: {got/(1024*1024):.1f} MB")

    if st in ("forge", "neoforge"):
        prog(0.84, "Ejecutando instalador oficial (esto tarda ~20s)...")
        j17 = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "java", "oracle-java17", "bin", "java.exe")
        java_bin = j17 if os.path.isfile(j17) else "java"
        subprocess.run([java_bin, "-jar", "installer.jar", "--installServer"], cwd=dest, check=True)
        for fn in os.listdir(dest):
            if fn.endswith(".jar") and "installer" not in fn.lower():
                shutil.copy2(os.path.join(dest, fn), os.path.join(dest, "server.jar"))
                break

    prog(0.96, "Generando eula.txt y configuracion inicial...")
    open(os.path.join(dest, "eula.txt"), "w").write("eula=true\n")
    prog(1.0, "Servidor listo!")

def get_playit_exe():
    exe = os.path.join(TOOLS_DIR, "playit.exe")
    if os.path.isfile(exe): return exe
    amcs = os.path.join(os.environ.get("APPDATA", ""), ".auto-mcs", "Tools", "playit")
    if os.path.isdir(amcs):
        for f in os.listdir(amcs):
            if f.lower().endswith(".exe"): return os.path.join(amcs, f)
    h_gh = "github" + ".com"
    url = f"https://{h_gh}/playit-cloud/playit-agent/releases/latest/download/playit-windows-x86_64-signed.exe"
    with requests.get(url, headers=HEADERS, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(exe, "wb") as f:
            for ch in r.iter_content(65536):
                if ch: f.write(ch)
    return exe
