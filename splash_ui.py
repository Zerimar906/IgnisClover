import os, sys, tkinter as tk
from PIL import Image, ImageTk

def _asset_path(rel):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.abspath(".")), rel)

def show_boot_splash():
    splash = tk.Tk()
    splash.overrideredirect(True)
    splash.attributes("-topmost", True)
    chroma = "#FF00FF"
    splash.configure(bg=chroma)
    splash.wm_attributes("-transparentcolor", chroma)
    box_size = 240
    sw, sh = splash.winfo_screenwidth(), splash.winfo_screenheight()
    splash.geometry(f"{box_size}x{box_size}+{(sw-box_size)//2}+{(sh-box_size)//2}")
    ico_path = _asset_path("assets/app_icon.png")
    if not os.path.isfile(ico_path): ico_path = _asset_path("assets/app_icon_shadow.png")
    base = Image.open(ico_path).convert("RGBA")
    frames = []
    for i in range(65):
        t = i / 64.0
        ease = 1 - (1 - t) ** 3
        sz = max(56, int(68 + 136 * ease))
        fr = base.resize((sz, sz), Image.LANCZOS).rotate((1 - ease) * -32.0, resample=Image.BICUBIC, expand=True)
        bg = Image.new("RGBA", (box_size, box_size), (255, 0, 255, 255))
        px = fr.load()
        for y in range(fr.height):
            for x in range(fr.width):
                r, g, b, a = px[x, y]
                px[x, y] = (255, 0, 255, 255) if a < 140 else (r, g, b, 255)
        bg.paste(fr, ((box_size - fr.width) // 2, (box_size - fr.height) // 2))
        frames.append(ImageTk.PhotoImage(bg.convert("RGB"), master=splash))
    lbl = tk.Label(splash, image=frames[0], bg=chroma, bd=0, highlightthickness=0)
    lbl.pack(fill="both", expand=True)
    splash.deiconify(); splash.lift(); splash.update()
    def step(idx=0):
        if idx < len(frames):
            lbl.configure(image=frames[idx]); splash.update(); splash.after(44, lambda: step(idx + 1))
        else:
            splash.after(750, lambda: (splash.quit(), splash.destroy()))
    splash.after(20, step)
    splash.mainloop()
