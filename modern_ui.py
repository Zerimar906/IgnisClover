import customtkinter as ctk

class ModernDropdown(ctk.CTkFrame):
    def __init__(self, master, values, width=220, height=36, corner_radius=18,
                 fg_color="#2B2942", button_color="#6E11B0", button_hover_color="#9333EA",
                 font=None, command=None, **kwargs):
        super().__init__(master, fg_color="transparent", width=width, height=height)
        self.values = list(values) if values else [""]
        self.val = self.values[0]
        self.command = command
        self.popup = None
        self.w = width
        self.h = height
        self.cr = corner_radius
        self.fg = fg_color
        self.btn_col = button_color
        self.hov_col = button_hover_color
        self.fnt = font or ctk.CTkFont(size=12, weight="bold")

        self.btn = ctk.CTkButton(
            self, text=f"{self.val}   \u25be", width=width, height=height,
            corner_radius=corner_radius, fg_color=fg_color, hover_color=button_color,
            border_width=1, border_color="#383654", font=self.fnt,
            anchor="w", command=self.toggle
        )
        self.btn.pack(fill="both", expand=True)

    def get(self):
        return self.val

    def set(self, value):
        self.val = str(value)
        if self.btn.winfo_exists():
            self.btn.configure(text=f"{self.val}   \u25be")

    def configure(self, **kwargs):
        if "values" in kwargs:
            self.values = list(kwargs.pop("values"))
        if kwargs:
            super().configure(**kwargs)

    def _close_popup(self):
        if self.popup and self.popup.winfo_exists():
            self.popup.destroy()
        self.popup = None
        if self.btn.winfo_exists():
            self.btn.configure(text=f"{self.val}   \u25be", border_color="#383654")

    def toggle(self):
        if self.popup and self.popup.winfo_exists():
            self._close_popup()
            return

        self.btn.configure(text=f"{self.val}   \u25b4", border_color="#9333EA")
        top = self.winfo_toplevel()
        self.popup = ctk.CTkToplevel(top)
        self.popup.overrideredirect(True)
        self.popup.configure(fg_color="#11101B")
        self.popup.attributes("-topmost", True)

        bx = self.btn.winfo_rootx()
        by = self.btn.winfo_rooty() + self.btn.winfo_height() + 4
        item_h = 34
        max_h = min(260, len(self.values) * item_h + 14)
        self.popup.geometry(f"{max(self.w, 200)}x{max_h}+{bx}+{by}")

        box = ctk.CTkScrollableFrame(
            self.popup, fg_color="#11101B", corner_radius=16,
            border_width=1, border_color="#9333EA",
            scrollbar_button_color="#6E11B0", scrollbar_button_hover_color="#9333EA"
        ) if len(self.values) > 7 else ctk.CTkFrame(
            self.popup, fg_color="#11101B", corner_radius=16,
            border_width=1, border_color="#9333EA"
        )
        box.pack(fill="both", expand=True)

        def select(v):
            self.set(v)
            self._close_popup()
            if self.command:
                self.command(v)

        for v in self.values:
            active = (v == self.val)
            b = ctk.CTkButton(
                box, text=f"\u2713  {v}" if active else f"    {v}",
                height=30, corner_radius=12,
                fg_color="#6E11B0" if active else "transparent",
                hover_color="#9333EA" if active else "#212033",
                text_color="#FFFFFF", anchor="w",
                font=ctk.CTkFont(size=11, weight="bold" if active else "normal"),
                command=lambda x=v: select(x)
            )
            b.pack(fill="x", padx=6, pady=2)

        self.popup.bind("<FocusOut>", lambda e: self.after(120, self._close_popup))
        self.popup.focus_set()
import os
import customtkinter as ctk
from PIL import Image

def center_on_parent(win, w, h):
    try:
        win.update_idletasks()
        p = win.master
        if p is not None and p.winfo_exists() and p.winfo_width() > 100:
            px, py = p.winfo_rootx(), p.winfo_rooty()
            pw, ph = p.winfo_width(), p.winfo_height()
            x = px + (pw - w) // 2
            y = py + (ph - h) // 2
        else:
            x = (win.winfo_screenwidth() - w) // 2
            y = (win.winfo_screenheight() - h) // 2
        win.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
    except Exception:
        pass

class ModernDialog(ctk.CTkToplevel):
    def __init__(self, title, message, kind="info", buttons=("ACEPTAR",)):
        super().__init__()
        self.result = None
        self.overrideredirect(True)
        chroma = "#FF00FF"
        self.configure(fg_color=chroma)
        try:
            self.wm_attributes("-transparentcolor", chroma)
        except Exception:
            pass
        self.attributes("-topmost", True)
        self.grab_set()

        lines = sum(max(1, (len(ln) // 46) + 1) for ln in message.splitlines())
        w = 560
        h = max(255, min(390, 155 + lines * 24))
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        center_on_parent(self, w, h)

        accent = "#DC2626" if kind in ("error", "warn") else "#9333EA"
        card = ctk.CTkFrame(self, fg_color="#171624", bg_color=chroma, corner_radius=26, border_width=2, border_color=accent)
        card.pack(fill="both", expand=True, padx=4, pady=4)

        hdr = ctk.CTkFrame(card, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(18, 6))
        badge_txt = "!" if kind in ("error", "warn") else ("❓" if kind == "ask" else "✓")
        ctk.CTkLabel(hdr, text=badge_txt, width=36, height=36, corner_radius=18, fg_color=accent, text_color="#FFFFFF", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkLabel(hdr, text=f"  {title}", font=ctk.CTkFont(size=15, weight="bold"), text_color="#F8FAFC").pack(side="left")

        ctk.CTkLabel(card, text=message, font=ctk.CTkFont(size=13), text_color="#E5E7EB", wraplength=480, justify="center").pack(fill="both", expand=True, padx=20, pady=(4, 10))

        brow = ctk.CTkFrame(card, fg_color="transparent")
        brow.pack(pady=(0, 16))

        def close_with(val):
            self.result = val
            self.destroy()

        if len(buttons) == 1:
            ctk.CTkButton(brow, text=buttons[0], width=155, height=38, corner_radius=19, fg_color=accent, hover_color="#6E11B0", font=ctk.CTkFont(size=12, weight="bold"), command=lambda: close_with(True)).pack()
        else:
            ctk.CTkButton(brow, text=buttons[0], width=135, height=38, corner_radius=19, fg_color="#6E11B0", hover_color="#9333EA", font=ctk.CTkFont(size=12, weight="bold"), command=lambda: close_with(True)).pack(side="left", padx=8)
            ctk.CTkButton(brow, text=buttons[1], width=135, height=38, corner_radius=19, fg_color="#212033", hover_color="#9F0712", border_width=1, border_color="#383654", font=ctk.CTkFont(size=12, weight="bold"), command=lambda: close_with(False)).pack(side="left", padx=8)

        self.bind("<Return>", lambda e: close_with(True))
        self.bind("<Escape>", lambda e: close_with(False if len(buttons) > 1 else True))
        self.focus_force()
        self.wait_window()

class SilentMessageBox:
    @staticmethod
    def showinfo(title, message, **kw):
        ModernDialog(title, message, kind="info", buttons=("ACEPTAR",))
        return "ok"

    @staticmethod
    def showerror(title, message, **kw):
        ModernDialog(title, message, kind="error", buttons=("ENTENDIDO",))
        return "ok"

    @staticmethod
    def showwarning(title, message, **kw):
        ModernDialog(title, message, kind="warn", buttons=("ACEPTAR",))
        return "ok"

    @staticmethod
    def askyesno(title, message, **kw):
        dlg = ModernDialog(title, message, kind="ask", buttons=("S\u00cd", "NO"))
        return bool(dlg.result)

messagebox = SilentMessageBox()
