import os, re, math, wave, struct, random, time, threading, requests
import pygame
from core import DATA_DIR


import json
CFG_FILE = os.path.join(DATA_DIR, "settings.json")

def load_app_cfg():
    if os.path.isfile(CFG_FILE):
        try: return json.load(open(CFG_FILE, "r", encoding="utf-8"))
        except Exception: pass
    return {}

def save_app_cfg(data):
    json.dump(data, open(CFG_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

SND_DIR = os.path.join(DATA_DIR, "sounds_fiftysounds")
MV_DIR = os.path.join(DATA_DIR, "mechvibes_v2")
os.makedirs(SND_DIR, exist_ok=True)
os.makedirs(MV_DIR, exist_ok=True)

UI_THEMES = [
    "1. Cherry MX Blue (Clic Metálico)",
    "2. Holy Panda (Thock Profundo)",
    "3. Topre Silent (Amortiguado)",
    "4. Máquina de Escribir Vintage",
    "5. Burbuja de Agua (Pop)",
    "6. Cristal Suave (Campana)",
    "7. Silencio (Off)"
]

FIFTY_TRACKS = {
    "1. Beyond the Stars": "beyond-the-stars",
    "2. In Paradisum": "in-paradisum",
    "3. A Long Walk": "a-long-walk",
    "4. Air Elements": "air-elements",
    "5. Promise": "promise",
    "6. Serenity": "serenity",
    "7. Gymnopédie No. 1": "gymnopedie",
    "8. Flying": "flying"
}
MUSIC_TRACKS = ["Apagada"] + list(FIFTY_TRACKS.keys())

def _save_wav(path, samples, rate=22050):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        wf.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples))

def _build_distinct_packs():
    rate = 22050
    for idx in range(1, 7):
        for ev, mult in [("hov", 0.55), ("key", 0.85), ("clk", 1.0)]:
            fp = os.path.join(MV_DIR, f"pack_{idx}_{ev}.wav")
            if os.path.isfile(fp): continue
            dur = 0.145 if idx in (1, 4, 6) else 0.125
            n = int(rate * dur)
            smp, prev = [], 0.0
            for i in range(n):
                t = i / rate
                rn = random.uniform(-1, 1)
                if idx == 1:
                    # Cherry MX Blue: doble clic agudo metalico
                    c1 = math.sin(2*math.pi*2800*t) * math.exp(-t*48)
                    c2 = (math.sin(2*math.pi*1650*(t-0.012)) * math.exp(-(t-0.012)*160)) if t > 0.012 else 0.0
                    val = (c1 * 0.6 + c2 * 0.7 + rn * math.exp(-t*55) * 0.35)
                elif idx == 2:
                    # Holy Panda: thock grave y profundo
                    val = (math.sin(2*math.pi*135*t)*0.75 + math.sin(2*math.pi*275*t)*0.35) * math.exp(-t*32)
                elif idx == 3:
                    # Topre Silent: golpe sordo amortiguado
                    prev = 0.82 * prev + 0.18 * rn
                    val = (math.sin(2*math.pi*105*t)*0.5 + prev*0.6) * math.exp(-t*38)
                elif idx == 4:
                    # Maquina de escribir: golpe seco + timbre metalico
                    val = (rn * math.exp(-t*48) * 0.7 + math.sin(2*math.pi*2150*t) * math.exp(-t*35) * 0.45)
                elif idx == 5:
                    # Burbuja de agua: barrido ascendente
                    f = 340 + 14500 * t
                    val = math.sin(2*math.pi*f*t) * math.sin(math.pi*(i/n)) * 0.85
                else:
                    # Cristal suave: campana limpia
                    val = (math.sin(2*math.pi*1046*t)*0.65 + math.sin(2*math.pi*1568*t)*0.25) * math.exp(-t*28)
                smp.append(val * 0.9 * mult)
            _save_wav(fp, smp, rate)

class SoundEngine:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.ui_vol = 0.01
        self.music_vol = 0.20
        self.ui_theme = "1. Cherry MX Blue (Clic Metálico)"
        self.music_track = MUSIC_TRACKS[2] if len(MUSIC_TRACKS) > 2 else "Apagada"
        self.cache = {}
        self.last_hov = 0.0
        self.mp3_map = {}
        threading.Thread(target=_build_distinct_packs, daemon=True).start()
        threading.Thread(target=self._scrape_urls, daemon=True).start()
        cfg = load_app_cfg()
        if "ui_vol" in cfg: self.ui_vol = max(0.0, min(0.01, float(cfg["ui_vol"])))
        if "music_vol" in cfg: self.music_vol = max(0.0, min(0.20, float(cfg["music_vol"])))
        if "ui_theme" in cfg and cfg["ui_theme"] in UI_THEMES: self.ui_theme = cfg["ui_theme"]
        if "music_track" in cfg and cfg["music_track"] in MUSIC_TRACKS: self.music_track = cfg["music_track"]
        if self.music_track != "Apagada": self.toggle_music(self.music_track)

    def _scrape_urls(self):
        try:
            host = "www." + "fiftysounds.com"
            html = requests.get(f"https://{host}/es/playlist/musica-relajante.html", headers={"User-Agent": "Mozilla/5.0"}, timeout=15).text
            links = re.findall(r'(?:https?:)?//[^"\'\s>]+\.mp3|/[a-zA-Z0-9_./-]+\.mp3', html)
            for lk in links:
                full = ("https:" + lk) if lk.startswith("//") else (f"https://{host}{lk}" if lk.startswith("/") else lk)
                for slug in FIFTY_TRACKS.values():
                    if slug in full.lower(): self.mp3_map[slug] = full
        except Exception: pass

    def set_ui_volume(self, v):
        self.ui_vol = max(0.0, min(0.01, float(v) * 0.01))

    def set_music_volume(self, v):
        self.music_vol = max(0.0, min(0.20, float(v) * 0.20))
        pygame.mixer.music.set_volume(self.music_vol)

    def play_ui(self, kind="clk"):
        if self.ui_vol <= 0.0001 or "7." in self.ui_theme: return
        now = time.time()
        if kind == "hov" and (now - self.last_hov) < 0.16: return
        if kind == "hov": self.last_hov = now
        idx = self.ui_theme.split(".")[0]
        key = f"pack_{idx}_{kind}"
        fp = os.path.join(MV_DIR, f"{key}.wav")
        if not os.path.isfile(fp): return
        try:
            snd = self.cache.get(key) or pygame.mixer.Sound(fp)
            self.cache[key] = snd
            snd.set_volume(self.ui_vol)
            snd.play()
        except Exception: pass

    def toggle_music(self, track=None):
        if track is not None: self.music_track = track
        pygame.mixer.music.stop()
        try: pygame.mixer.music.unload()
        except Exception: pass
        if self.music_track == "Apagada": return False
        slug = FIFTY_TRACKS.get(self.music_track)
        if not slug: return False
        fp = os.path.join(SND_DIR, f"{slug}.mp3")
        def dl_and_play():
            try:
                if not os.path.isfile(fp) or os.path.getsize(fp) < 30000:
                    if not self.mp3_map: self._scrape_urls()
                    host = "www." + "fiftysounds.com"
                    hdr = {"User-Agent": "Mozilla/5.0", "Referer": f"https://{host}/es/playlist/musica-relajante.html"}
                    for u in [c for c in [self.mp3_map.get(slug), f"https://{host}/music/{slug}.mp3", f"https://{host}/music/es/{slug}.mp3"] if c]:
                        r = requests.get(u, headers=hdr, timeout=25)
                        if r.status_code == 200 and len(r.content) > 30000:
                            tmp = f"{fp}.{int(time.time()*1000)}.tmp"
                            open(tmp, "wb").write(r.content)
                            if os.path.isfile(fp): os.remove(fp)
                            os.rename(tmp, fp)
                            break
                if os.path.isfile(fp) and os.path.getsize(fp) > 30000:
                    pygame.mixer.music.load(fp)
                    pygame.mixer.music.set_volume(self.music_vol)
                    pygame.mixer.music.play(loops=-1, fade_ms=800)
            except Exception as e:
                print("Error audio:", e)
        threading.Thread(target=dl_and_play, daemon=True).start()
        return True

SFX = SoundEngine()
