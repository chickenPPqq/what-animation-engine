"""Optional local Tk editor. Save plain screenplay text and render with the script CLI."""
from dataclasses import asdict
from math import radians
from pathlib import Path
import re
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk

from PIL import Image, ImageTk

from .animation.acting import EXPRESSIONS
from .characters.human import CHOICES, COLORS, PRESETS, Look, parse_look
from .creator import fitting_room, pose
from .renderer import Renderer
from .screenplay import CAMERAS, IDENTIFIER

BG, PANEL, TILE = "#0e1422", "#181f31", "#293349"
LIGHT, MUTED, MINT = "#f5f8ff", "#a7b5cf", "#54efd0"


def declaration(name, look):
    if not name.isascii() or not re.fullmatch(IDENTIFIER, name.lower()) or name.lower() in CAMERAS:
        raise ValueError("Use a unique name starting with a letter. Avoid camera names.")
    return look.declaration(name)


def preview_script(name, look, mood="happy"):
    if mood not in EXPRESSIONS:
        raise ValueError("Choose a known expression")
    return (declaration(name, look)+"\n@location garden\n@camera group\n"
            f"@emotion {name} {mood} 0\n@wave {name}\n@jump {name}\n")


def read_character(source):
    # Import only a declaration. Never load audio or run the rest of the script.
    rows = [line.split() for line in source.splitlines() if line.strip().lower().startswith("@cast ")]
    if len(rows) != 1 or len(rows[0]) < 3 or rows[0][2].lower() != "human":
        raise ValueError("Open a character script with exactly one human cast declaration.")
    _, name, _, *options = rows[0]
    look = parse_look([opt.lower() for opt in options])
    declaration(name, look)
    return name, look


def saved_mood(source, name):
    # Read the first matching facial cue without running screenplay commands.
    for line in source.lower().splitlines():
        parts = line.split()
        if parts[:2] == ["@emotion", name.lower()] and len(parts) >= 3:
            return parts[2] if parts[2] in EXPRESSIONS else "happy"
    return "happy"


class Editor:
    def __init__(self, root):
        self.root = root
        root.title("WHAT Animation Engine   /   Character Creator")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.pending = None
        self.fields = {k: tk.StringVar(root) for k in asdict(Look())}
        self.name = tk.StringVar(root)
        self.mood = tk.StringVar(root, "happy")
        self.yaw = tk.IntVar(root, -14)
        self.tone = 0.
        self.status = tk.StringVar(root, "Drag the character to rotate")
        self.buttons = {}
        stage = tk.Frame(root, bg=BG)
        stage.grid(row=0, column=0, padx=16, pady=16)
        self.preview = tk.Label(stage, bg=BG, cursor="hand2", bd=0)
        self.preview.pack()
        self.preview.bind("<Button-1>", self.begin_drag)
        self.preview.bind("<B1-Motion>", self.drag)
        tk.Label(stage, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(pady=(8, 0))
        panel = tk.Frame(root, bg=PANEL, padx=20, pady=13)
        panel.grid(row=0, column=1, padx=(0, 16), pady=16, sticky="ns")
        face = ("Segoe UI", 10, "bold")

        def label(text, row):
            tk.Label(panel, text=text, bg=PANEL, fg=MUTED, font=face).grid(
                row=row, column=0, sticky="w", padx=(0, 19), pady=5)

        def button(parent, text, fn, primary=False):
            return tk.Button(parent, text=text, command=fn, bd=0, padx=9, pady=6, font=face,
                             cursor="hand2", activebackground=MINT, activeforeground=BG,
                             bg=MINT if primary else TILE, fg=BG if primary else LIGHT)

        tk.Label(panel, text="Character Creator", bg=PANEL, fg=LIGHT,
                 font=("Segoe UI", 18, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        presets = tk.Frame(panel, bg=PANEL)
        presets.grid(row=1, column=0, columnspan=2, sticky="ew", pady=10)
        for key in PRESETS:
            button(presets, key.title(), lambda k=key: self.load(k)).pack(
                side="left", expand=True, fill="x", padx=2)
        button(presets, "Open", self.open_file).pack(side="left", fill="x", padx=2)
        label("Name", 2)
        tk.Entry(panel, textvariable=self.name, bg=TILE, fg=LIGHT, insertbackground=MINT,
                 bd=0, font=("Segoe UI", 11)).grid(row=2, column=1, sticky="ew", ipady=3)
        for i, (key, options) in enumerate(CHOICES.items(), 3):
            label(key.title(), i)
            ttk.Combobox(panel, textvariable=self.fields[key], values=options, state="readonly",
                         font=("Segoe UI", 10)).grid(row=i, column=1, sticky="ew")
        label("Height", 7)
        tk.Scale(panel, variable=self.fields["height"], from_=.90, to=1.10, resolution=.01,
                 orient="horizontal", bg=PANEL, fg=LIGHT, troughcolor=BG, activebackground=MINT,
                 highlightthickness=0, bd=0).grid(row=7, column=1, sticky="ew")
        for i, key in enumerate(COLORS, 8):
            label("Hair color" if key=="dye" else key.title(), i)
            btn = button(panel, "", lambda k=key: self.choose(k))
            btn.grid(row=i, column=1, sticky="ew", pady=2)
            btn.configure(pady=2)
            self.buttons[key] = btn
        label("Expression", 13)
        ttk.Combobox(panel, textvariable=self.mood, state="readonly", font=("Segoe UI", 10),
                     values=EXPRESSIONS).grid(row=13, column=1, sticky="ew")
        footer = tk.Frame(panel, bg=PANEL)
        footer.grid(row=14, column=0, columnspan=2, pady=(12, 0), sticky="ew")
        for title, fn in [("Front", lambda: self.yaw.set(0)), ("Copy cast", self.copy),
                          ("Save script", self.save)]:
            button(footer, title, fn, title=="Save script").pack(side="left", expand=True,
                                                                fill="x", padx=2)
        self.scene = fitting_room()
        self.renderer = Renderer(self.scene, 540)
        for value in [*self.fields.values(), self.yaw, self.mood]:
            value.trace_add("write", self.schedule)
        self.load("jet")
        root.protocol("WM_DELETE_WINDOW", self.close)

    def begin_drag(self, event):
        self.anchor = (event.x, self.yaw.get())

    def drag(self, event):
        self.yaw.set(round(self.anchor[1]+(event.x-self.anchor[0])*1.25))

    def load(self, preset):
        self.tone = float(list(PRESETS).index(preset))
        self.apply(preset.title(), PRESETS[preset])

    def open_file(self):
        file = filedialog.askopenfilename(parent=self.root, filetypes=[("Screenplay", "*.txt")])
        if file:
            try:
                source = Path(file).read_text("utf-8-sig")
                name, look = read_character(source)
                self.apply(name, look)
                self.mood.set(saved_mood(source, name))
            except (ValueError, OSError) as exc:
                messagebox.showerror("Open failed", str(exc))

    def apply(self, name, look):
        self.name.set(name)
        for k, v in asdict(look).items():
            self.fields[k].set(v)
        self.yaw.set(-14)
        self.mood.set("happy")

    def choose(self, key):
        color = colorchooser.askcolor("#"+self.fields[key].get(), parent=self.root)[1]
        if color:
            self.fields[key].set(color[1:])

    def look(self):
        values = {k: v.get() for k, v in self.fields.items()}
        return Look(**{**values, "height": float(values["height"])})

    def schedule(self, *_):
        if self.pending is None:
            self.pending = self.root.after(20, self.refresh)

    def refresh(self):
        self.pending = None
        look = self.look()
        self.status.set("Drag the character to rotate")
        for k, btn in self.buttons.items():
            hexcode = getattr(look, k)
            r, g, b = bytes.fromhex(hexcode)
            btn.configure(text="#"+hexcode.upper(), bg="#"+hexcode,
                          fg=BG if .3*r+.59*g+.11*b>145 else LIGHT)
        self.scene.animate = lambda mesh, t: pose(mesh, look, radians(self.yaw.get()),
                                                 self.mood.get(), color=self.tone)
        frame = self.renderer.draw(0, still=True)
        width = 9*max(27, min(42, (self.root.winfo_screenheight()-160)//16))
        preview = Image.fromarray(frame[:, :, ::-1]).resize((width, width*16//9), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(preview, master=self.root)
        self.preview.configure(image=self.photo)

    def copy(self):
        try:
            line = declaration(self.name.get(), self.look())
        except ValueError as exc:
            return messagebox.showerror("Character name", str(exc))
        self.root.clipboard_clear()
        self.root.clipboard_append(line)
        self.status.set("Cast line copied")

    def save(self):
        try:
            source = preview_script(self.name.get(), self.look(), self.mood.get())
        except ValueError as exc:
            return messagebox.showerror("Character name", str(exc))
        folder = Path("stories")
        try:
            folder.mkdir(exist_ok=True)
            file = filedialog.asksaveasfilename(parent=self.root, initialdir=str(folder.resolve()),
                initialfile=self.name.get()+".txt", defaultextension=".txt",
                filetypes=[("Screenplay", "*.txt")])
            if file:
                Path(file).write_text(source, encoding="utf-8")
                self.status.set("Script saved")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def close(self):
        if self.pending is not None:
            self.root.after_cancel(self.pending)
        self.renderer.ctx.release()
        self.root.destroy()


def open_editor():
    root = tk.Tk()
    Editor(root)
    root.mainloop()
