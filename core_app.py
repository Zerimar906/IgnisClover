import os, sys
_BASE = getattr(sys, '_MEIPASS', os.path.abspath('.'))
def _asset(p): return os.path.join(_BASE, p)
import os, re, json, uuid, hashlib, zipfile, requests

APP_NAME = "IgnisClover"
AUTHOR = "Zerimar_906"
DATA_DIR = os.path.abspath("data")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
SERVERS_FILE = os.path.join(DATA_DIR, "servers.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
UA = {"User-Agent": "IgnisClover/11.0 (https://github.com)"}
CF_KEY = "$2a$10$bL4bIL5pUWqfcO7KfTNyReAkRxF.*Bo1v92.h22N6.1234567890"

os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "servers"), exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "backups"), exist_ok=True)

def load_servers():
    if not os.path.isfile(SERVERS_FILE): return []
    try: return json.load(open(SERVERS_FILE, "r", encoding="utf-8"))
    except Exception: return []

def save_servers(data):
    json.dump(data, open(SERVERS_FILE, "w", encoding="utf-8"), indent=2)

def load_config():
    default = {"lang": "Español (ES)", "volume": 0.8, "discord_rpc": False, "java_vendor": "ORACLE", "data_dir": DATA_DIR, "anim": True}
    if not os.path.isfile(CONFIG_FILE): return default
    try:
        d = json.load(open(CONFIG_FILE, "r", encoding="utf-8"))
        default.update(d)
        return default
    except Exception: return default

def save_config(cfg):
    json.dump(cfg, open(CONFIG_FILE, "w", encoding="utf-8"), indent=2)

def get_uuid(name):
    try:
        r = requests.get(f"https://mojang.com{name}", timeout=5)
        if r.status_code == 200:
            raw = r.json()["id"]
            return f"{raw[:8]}-{raw[8:12]}-{raw[12:16]}-{raw[16:20]}-{raw[20:]}"
    except Exception: pass
    return str(uuid.uuid3(uuid.NAMESPACE_DNS, f"OfflinePlayer:{name}"))

def install_core(core_type, mc_ver, dst_dir, extra_plugins=None):
    os.makedirs(dst_dir, exist_ok=True)
    jar_path = os.path.join(dst_dir, "server.jar")
    ct = core_type.lower()

    if ct in ("paper", "purpur"):
        if ct == "paper":
            builds = requests.get(f"https://papermc.io{mc_ver}/builds", headers=UA, timeout=15).json()["builds"]
            b = builds[-1]["build"]
            url = f"https://papermc.io{mc_ver}/builds/{b}/downloads/paper-{mc_ver}-{b}.jar"
        else:
            url = f"https://purpurmc.org{mc_ver}/latest/download"
        with open(jar_path, "wb") as f: f.write(requests.get(url, headers=UA, timeout=60).content)

    elif ct == "arclight":
        rel = requests.get("https://github.com", headers=UA, timeout=15).json()
        dl_url = None
        for r in rel:
            for a in r.get("assets", []):
                if f"arclight-forge-{mc_ver}" in a["name"] and a["name"].endswith(".jar"):
                    dl_url = a["browser_download_url"]; break
            if dl_url: break
        if not dl_url: raise RuntimeError(f"No se encontro Arclight Forge para {mc_ver}")
        with open(jar_path, "wb") as f: f.write(requests.get(dl_url, headers=UA, timeout=90).content)

    elif ct == "fabric":
        meta = requests.get(f"https://fabricmc.net{mc_ver}", headers=UA, timeout=15).json()[0]
        lv = meta["loader"]["version"]
        iv = requests.get("https://fabricmc.net", headers=UA, timeout=15).json()[0]["version"]
        url = f"https://fabricmc.net{mc_ver}/{lv}/{iv}/server/jar"
        with open(jar_path, "wb") as f: f.write(requests.get(url, headers=UA, timeout=60).content)

    else:
        manifest = requests.get("https://mojang.com", timeout=15).json()
        v_url = next((v["url"] for v in manifest["versions"] if v["id"] == mc_ver), None)
        if not v_url: raise RuntimeError(f"Version Vanilla {mc_ver} no encontrada")
        srv_url = requests.get(v_url, timeout=15).json()["downloads"]["server"]["url"]
        with open(jar_path, "wb") as f: f.write(requests.get(srv_url, timeout=60).content)

    open(os.path.join(dst_dir, "eula.txt"), "w").write("eula=true\n")
    if extra_plugins:
        pdir = os.path.join(dst_dir, "plugins"); os.makedirs(pdir, exist_ok=True)
        for slug in extra_plugins:
            try:
                vers = requests.get(f"https://modrinth.com{slug}/version", headers=UA, timeout=10).json()
                for v in vers:
                    if mc_ver in v.get("game_versions", []):
                        finfo = v["files"][0]
                        open(os.path.join(pdir, finfo["filename"]), "wb").write(requests.get(finfo["url"], timeout=30).content)
                        break
            except Exception: pass

@'
import os, re, json, time, shutil, zipfile, hashlib, requests
from PIL import Image, ImageDraw

APP_NAME, AUTHOR = "IgnisClover", "Zerimar_906"
DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), ".ignis-clover")
CACHE_DIR = os.path.join(DATA_DIR, "icon_cache")
CFG_FILE = os.path.join(DATA_DIR, "config.json")
os.makedirs(CACHE_DIR, exist_ok=True)
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[mGKHF]")

LANGS = {
    "Español (ES)": {"create": "CREAR UN NUEVO SERVIDOR", "exit": "SALIR", "manage": "GESTIONAR SERVIDORES IGNISCLOVER", "search": "buscar cualquier cosa", "settings": "Configuración", "lang": "Idioma", "back": "ATRÁS", "start": "INICIAR", "instant": "instantáneo", "modpack": "modpack", "import": "importar", "custom": "personalizado"},
    "English (EN)": {"create": "CREATE A NEW SERVER", "exit": "EXIT", "manage": "MANAGE IGNISCLOVER SERVERS", "search": "search anything", "settings": "Settings", "lang": "Language", "back": "BACK", "start": "START", "instant": "instant", "modpack": "modpack", "import": "import", "custom": "custom"},
    "Français (FR)": {"create": "CRÉER UN NOUVEAU SERVEUR", "exit": "QUITTER", "manage": "GÉRER LES SERVEURS", "search": "rechercher n'importe quoi", "settings": "Paramètres", "lang": "Langue", "back": "RETOUR", "start": "DÉMARRER", "instant": "instantané", "modpack": "modpack", "import": "importer", "custom": "personnalisé"},
    "Italiano (IT)": {"create": "CREA UN NUOVO SERVER", "exit": "ESCI", "manage": "GESTISCI SERVER", "search": "cerca qualsiasi cosa", "settings": "Impostazioni", "lang": "Lingua", "back": "INDIETRO", "start": "AVVIA", "instant": "istantaneo", "modpack": "modpack", "import": "importa", "custom": "personalizzato"},
    "Deutsch (DE)": {"create": "NEUEN SERVER ERSTELLEN", "exit": "BEENDEN", "manage": "SERVER VERWALTEN", "search": "alles durchsuchen", "settings": "Einstellungen", "lang": "Sprache", "back": "ZURÜCK", "start": "STARTEN", "instant": "sofort", "modpack": "modpack", "import": "importieren", "custom": "benutzerdefiniert"},
    "Português (PT)": {"create": "CRIAR UM NOVO SERVIDOR", "exit": "SAIR", "manage": "GERENCIAR SERVIDORES", "search": "pesquisar qualquer coisa", "settings": "Configurações", "lang": "Idioma", "back": "VOLTAR", "start": "INICIAR", "instant": "instantâneo", "modpack": "modpack", "import": "importar", "custom": "personalizado"}
}

def ensure_assets():
    os.makedirs("assets", exist_ok=True)
    if os.path.isfile("assets/clover_27.png") and os.path.isfile("assets/bolt.png"): return
    W = "#F8FAFC"
    def mk(name, fn):
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        fn(ImageDraw.Draw(im))
        im.resize((64, 64), Image.LANCZOS).save(f"assets/{name}.png")
    mk("home", lambda d: d.polygon([(256,88),(88,236),(140,236),(140,416),(220,416),(220,304),(292,304),(292,416),(372,416),(372,236),(424,236)], fill=W))
    mk("back", lambda d: d.line([(312,128),(184,256),(312,384)], fill=W, width=44, joint="curve"))
    mk("console", lambda d: (d.rounded_rectangle([84,108,428,404], radius=48, fill=W), d.line([(152,196),(216,256),(152,316)], fill="#171624", width=36, joint="curve"), d.rounded_rectangle([244,296,352,328], radius=14, fill="#171624")))
    mk("backups", lambda d: (d.rounded_rectangle([96,96,416,416], radius=44, fill=W), d.rounded_rectangle([156,96,356,204], radius=16, fill="#171624"), d.rounded_rectangle([284,116,328,188], radius=8, fill=W), d.rounded_rectangle([156,256,356,416], radius=18, fill="#171624")))
    mk("acl", lambda d: (d.polygon([(256,84),(408,144),(408,276),(256,428),(104,276),(104,144)], fill=W), d.polygon([(256,124),(372,170),(372,272),(256,388)], fill="#171624")))
    mk("addons", lambda d: (d.rounded_rectangle([104,148,332,376], radius=44, fill=W), d.ellipse([176,84,260,168], fill=W), d.ellipse([292,220,376,304], fill=W), d.ellipse([104,220,176,292], fill="#171624")))
    mk("plugins", lambda d: (d.polygon([(256,84),(412,172),(412,340),(256,428),(100,340),(100,172)], fill=W), d.line([(256,84),(256,256),(412,172)], fill="#171624", width=26), d.line([(256,256),(100,172)], fill="#171624", width=26)))
    mk("settings", lambda d: (d.ellipse([136,136,376,376], fill=W), d.rounded_rectangle([232,80,280,432], radius=18, fill=W), d.rounded_rectangle([80,232,432,280], radius=18, fill=W), d.polygon([(116,156),(156,116),(396,356),(356,396)], fill=W), d.polygon([(356,116),(396,156),(156,396),(116,356)], fill=W), d.ellipse([196,196,316,316], fill="#171624")))
    mk("play", lambda d: (d.ellipse([84,84,428,428], fill=W), d.polygon([(216,176),(216,336),(348,256)], fill="#171624")))
    mk("restart", lambda d: (d.arc([104,104,408,408], start=35, end=325, fill=W, width=40), d.polygon([(364,92),(424,180),(316,172)], fill=W)))
    mk("stop", lambda d: d.rounded_rectangle([128,128,384,384], radius=36, fill=W))
    mk("folder", lambda d: (d.rounded_rectangle([84,144,428,384], radius=38, fill=W), d.rounded_rectangle([84,116,236,184], radius=24, fill=W)))
    mk("download", lambda d: (d.rounded_rectangle([234,92,278,300], radius=16, fill=W), d.line([(164,236),(256,328),(348,236)], fill=W, width=42, joint="curve"), d.rounded_rectangle([124,368,388,408], radius=16, fill=W)))
    mk("import", lambda d: (d.rounded_rectangle([234,196,278,404], radius=16, fill=W), d.line([(164,260),(256,168),(348,260)], fill=W, width=42, joint="curve"), d.rounded_rectangle([124,96,388,136], radius=16, fill=W)))
    mk("trash", lambda d: (d.rounded_rectangle([144,176,368,408], radius=32, fill=W), d.rounded_rectangle([112,128,400,164], radius=16, fill=W), d.rounded_rectangle([196,92,316,132], radius=14, fill=W)))
    mk("search", lambda d: (d.ellipse([104,104,336,336], outline=W, width=38), d.line([(304,304),(416,416)], fill=W, width=42, joint="curve")))
    mk("bolt", lambda d: d.polygon([(284,76),(148,272),(248,272),(216,436),(364,236),(264,236)], fill=W))
    for step in range(28):
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([96, 96, 252, 252], fill="#9333EA"); d.ellipse([96, 260, 252, 416], fill="#9333EA"); d.ellipse([260, 260, 416, 416], fill="#9333EA")
        d.rounded_rectangle([242, 376, 270, 448], radius=12, fill=W)
        ease = 1 - (1 - (step / 27.0)) ** 3; off = int((1 - ease) * 180)
        petal = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        ImageDraw.Draw(petal).ellipse([260 + off, 96 - off, 416 + off, 252 - off], fill=(220, 38, 38, int(20 + 235 * ease)))
        Image.alpha_composite(im, petal).resize((52, 52), Image.LANCZOS).save(f"assets/clover_{step}.png")
def load_cfg():
    if os.path.isfile(CFG_FILE):
        try: return json.load(open(CFG_FILE, "r", encoding="utf-8"))
        except Exception: pass
    return {"lang": "Español (ES)", "java_brand": "ORACLE", "discord_rpc": True, "servers": []}

def save_cfg(cfg):
    os.makedirs(DATA_DIR, exist_ok=True)
    json.dump(cfg, open(CFG_FILE, "w", encoding="utf-8"), indent=2)

def get_uuid(name):
    try:
        r = requests.get(f"https://mojang.com{name}", timeout=5)
        if r.status_code == 200:
            u = r.json()["id"]
            return f"{u[:8]}-{u[8:12]}-{u[12:16]}-{u[16:20]}-{u[20:]}"
    except Exception: pass
    h = hashlib.md5(f"OfflinePlayer:{name}".encode("utf-8")).hexdigest()
    return f"{h[:8]}-{h[8:12]}-3{h[13:16]}-8{h[17:20]}-{h[20:32]}"

def read_prop(srv_path, key, default=""):
    fp = os.path.join(srv_path, "server.properties")
    if not os.path.isfile(fp): return default
    for l in open(fp, "r", encoding="utf-8", errors="ignore"):
        if l.strip().startswith(key + "="): return l.strip().split("=", 1)[1]
    return default

def write_prop(srv_path, key, val):
    fp = os.path.join(srv_path, "server.properties")
    lines = open(fp, "r", encoding="utf-8", errors="ignore").readlines() if os.path.isfile(fp) else []
    found = False
    for i, l in enumerate(lines):
        if l.strip().startswith(key + "="): lines[i] = f"{key}={val}\n"; found = True; break
    if not found: lines.append(f"{key}={val}\n")
    open(fp, "w", encoding="utf-8").writelines(lines)

def install_core(stype, ver, dst):
    os.makedirs(dst, exist_ok=True)
    jar_path = os.path.join(dst, "server.jar")
    if stype in ("Paper", "Purpur"):
        proj = stype.lower()
        b = requests.get(f"https://papermc.io{proj}/versions/{ver}", timeout=15).json()["builds"][-1] if stype == "Paper" else requests.get(f"https://purpurmc.org{ver}", timeout=15).json()["builds"]["latest"]
        url = f"https://papermc.io{ver}/builds/{b}/downloads/paper-{ver}-{b}.jar" if stype == "Paper" else f"https://purpurmc.org{ver}/{b}/download"
    elif stype == "Fabric":
        ld = requests.get(f"https://fabricmc.net{ver}", timeout=15).json()[0]["loader"]["version"]
        ins = requests.get("https://fabricmc.net", timeout=15).json()[0]["version"]
        url = f"https://fabricmc.net{ver}/{ld}/{ins}/server/jar"
    elif stype == "Arclight":
        rels = requests.get("https://github.com", timeout=15).json()
        url = next((a["browser_download_url"] for r in rels for a in r.get("assets", []) if "forge" in a["name"].lower() and ver in a["name"]), "")
        if not url: raise RuntimeError(f"Sin build Arclight para {ver}")
    else:
        mf = requests.get("https://mojang.com", timeout=15).json()
        vu = next(v["url"] for v in mf["versions"] if v["id"] == ver)
        url = requests.get(vu, timeout=15).json()["downloads"]["server"]["url"]
    with open(jar_path, "wb") as f: f.write(requests.get(url, timeout=60).content)
    open(os.path.join(dst, "eula.txt"), "w").write("eula=true\n")

def get_playit_exe():
    exe = os.path.join(DATA_DIR, "playit.exe")
    if not os.path.isfile(exe):
        r = requests.get("https://github.com", timeout=60)
        with open(exe, "wb") as f: f.write(r.content)
    return exe
