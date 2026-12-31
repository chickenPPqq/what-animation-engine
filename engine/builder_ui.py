"""Local set editor with a draggable floor plan and GPU shot preview."""
from dataclasses import replace
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from .creator_ui import BG, LIGHT, MINT, MUTED, PANEL, TILE
from .environments.layout import DEFAULTS, ITEMS, LIGHTS, Item
from .renderer import Renderer
from .rooftop import stage
from .screenplay import compile_script


def script(layout):
    return (layout.lines("room")+"\n@cast Jet human jet\n@location room\n"
            "@camera establish\n@pause 2\n@camera wide\n@wave Jet\n")


def read_layout(text):
    # Read only the declarative set data, never external audio or a full timeline.
    lines = [s.strip() for s in text.splitlines()
             if s.strip().lower().startswith(("@set ", "@place "))]
    plan = compile_script("\n".join(lines+["@pause 1"]))
    if len(plan.layouts) != 1:
        raise ValueError("Choose a file containing exactly one set declaration")
    return next(iter(plan.layouts.values()))


class Builder:
    scale = 36
    bounds = (420, 336)

    def __init__(self, root):
        self.root = root
        root.title("WHAT Animation Engine   /   Environment Builder")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.layout = DEFAULTS["classroom"]
        self.selected = None
        self.history = []
        self.dragging = False
        self.light = tk.StringVar(root, self.layout.light)
        self.prop = tk.StringVar(root, "plant")
        self.shot = tk.StringVar(root, "establish")
        self.status = tk.StringVar(root, "Drag an item or click a free spot to place a prop.")
        self.preview = tk.Label(root, bg=BG, bd=0)
        self.preview.grid(row=0, column=0, padx=14, pady=10)
        panel = tk.Frame(root, bg=PANEL, padx=15, pady=10)
        panel.grid(row=0, column=1, padx=(0,14), pady=10, sticky="ns")
        self.title = tk.StringVar(root)
        tk.Label(panel,textvariable=self.title,bg=PANEL,fg=LIGHT,
                 font=("Segoe UI",16,"bold")).pack(anchor="w", pady=(0,6))

        def row():
            line = tk.Frame(panel,bg=PANEL)
            line.pack(fill="x", pady=3)
            return line

        def button(line, label, fn, primary=False):
            tk.Button(line, text=label, bg=MINT if primary else TILE, bd=0, pady=6,
                      fg=BG if primary else LIGHT, font=("Segoe UI",10,"bold"),
                      cursor="hand2",command=fn).pack(side="left",expand=True,fill="x",padx=2)

        presets = row()
        for name in DEFAULTS:
            button(presets,name.title(),lambda k=name: self.set_layout(DEFAULTS[k]))
        controls = row()
        for label, var, values, fn in [
            ("Light", self.light, LIGHTS, self.relight),
            ("Shot", self.shot, ("establish","wide"), self.render),
            ("Prop", self.prop, ITEMS, None),
        ]:
            tk.Label(controls,text=label,fg=MUTED,bg=PANEL).pack(side="left",padx=4)
            combo = ttk.Combobox(controls,textvariable=var,width=9,values=values,state="readonly")
            combo.pack(side="left",expand=True)
            if fn:
                combo.bind("<<ComboboxSelected>>",lambda event, action=fn: action())
        self.map = tk.Canvas(panel,width=self.bounds[0],height=self.bounds[1],
                             bg=BG,highlightthickness=0,cursor="crosshair")
        self.map.pack(pady=5)
        self.map.bind("<Button-1>", self.press)
        self.map.bind("<B1-Motion>", self.move)
        self.map.bind("<ButtonRelease-1>", self.release)
        tk.Label(panel,textvariable=self.status,fg=MUTED,bg=PANEL,
                 font=("Segoe UI",10),wraplength=414).pack(anchor="w")
        edits = row()
        for label,fn in [("Rotate 90°", self.rotate),("Remove",self.remove),
                         ("Clear props", self.clear),("Undo",self.undo)]:
            button(edits,label,fn)
        files = row()
        button(files,"Open set",self.load)
        button(files,"Copy set",self.copy)
        button(files,"Save script",self.save,True)
        self.plan = compile_script(script(self.layout))
        self.renderer = Renderer(stage(self.plan),540)
        self.draw_map()
        self.render()
        root.protocol("WM_DELETE_WINDOW",self.close)
        root.bind("<Control-z>",lambda event:self.undo())
        root.bind("<Delete>",lambda event:self.remove())

    def screen(self,x,z):
        return 210+x*self.scale, 204+z*self.scale

    def coordinates(self,event):
        def snap(v, hi):
            return min(hi,max(-5,round(v*4)/4))
        return snap((event.x-210)/self.scale,5),snap((event.y-204)/self.scale,3)

    def draw_map(self):
        self.title.set(f"{self.layout.theme.title()}   /   {len(self.layout.items)} props")
        c = self.map
        c.delete("all")
        for x in range(-5,6):
            c.create_line(*self.screen(x,-5),*self.screen(x,3),fill=TILE)
        for z in range(-5,4):
            c.create_line(*self.screen(-5,z),*self.screen(5,z),fill=TILE)
        c.create_text(210,11,text="BACK WALL",fill=MUTED)
        c.create_text(210,326,text="CAMERA",fill=MUTED)
        c.create_line(*self.screen(0,-5),*self.screen(0,3),fill="#427E85",dash=(4,6))
        c.create_oval(194,188,226,220,outline=MINT,width=2)
        c.create_text(210,204,text="Jet",fill=MINT)
        for i,item in enumerate(self.layout.items):
            x,z = self.screen(item.x,item.z)
            color = MINT if self.selected==i else "#475F85"
            c.create_rectangle(x-21,z-11,x+21,z+11,fill=color,outline=BG)
            c.create_text(x,z,text=item.kind,fill=BG if self.selected==i else LIGHT,
                          font=("Segoe UI",8,"bold"))
            dx,dz = [(0,12),(22,0),(0,-12),(-22,0)][item.angle//90]
            c.create_oval(x+dx-3,z+dz-3,x+dx+3,z+dz+3,fill=LIGHT,outline=BG)

    def render(self):
        index = 30 if self.shot.get()=="establish" else 66
        frame = self.renderer.draw(index, still=True)
        h = max(32,min(43,(self.root.winfo_screenheight()-125)//16))
        image = Image.fromarray(frame[:,:,::-1]).resize((9*h,16*h), Image.Resampling.LANCZOS)
        self.image = ImageTk.PhotoImage(image,master=self.root)
        self.preview.configure(image=self.image)

    def set_layout(self,layout,selected=None,remember=True):
        if remember and self.layout!=layout:
            self.history = self.history[-39:]+[self.layout]
        self.selected = selected
        self.layout = layout
        self.plan.layouts["room"] = layout
        self.renderer.rebuild_location("room",layout.draw)
        self.light.set(layout.light)
        self.draw_map()
        self.render()
        self.describe()

    def describe(self):
        if self.selected is None:
            self.status.set("Drag an item or click a free spot to place a prop.")
            return
        p = self.layout.items[self.selected]
        self.status.set(f"{p.kind.title()}    X {p.x:g}    Z {p.z:g}    {p.angle}°")

    def press(self,event):
        for i in reversed(range(len(self.layout.items))):
            p = self.layout.items[i]
            x,z = self.screen(p.x,p.z)
            if abs(event.x-x)<=21 and abs(event.y-z)<=11:
                self.selected = i
                self.dragging = True
                self.before_drag = self.layout
                self.draw_map()
                self.describe()
                return
        if len(self.layout.items)>=64:
            self.status.set("Remove a prop before adding another.")
            return
        item = Item(self.prop.get(),*self.coordinates(event))
        self.set_layout(replace(self.layout,items=self.layout.items+(item,)),len(self.layout.items))

    def move(self,event):
        if self.dragging:
            items = list(self.layout.items)
            x,z = self.coordinates(event)
            items[self.selected] = replace(items[self.selected],x=x,z=z)
            self.layout = replace(self.layout,items=tuple(items))
            self.draw_map()
            self.describe()

    def release(self,event):
        if self.dragging:
            self.dragging = False
            changed,self.layout = self.layout,self.before_drag
            if changed != self.layout:
                self.set_layout(changed,self.selected)

    def rotate(self):
        if self.selected is not None:
            items = list(self.layout.items)
            p = items[self.selected]
            items[self.selected] = replace(p,angle=(p.angle+90)%360)
            self.set_layout(replace(self.layout,items=tuple(items)),self.selected)

    def remove(self):
        if self.selected is not None:
            items = list(self.layout.items)
            items.pop(self.selected)
            self.set_layout(replace(self.layout,items=tuple(items)))

    def clear(self):
        self.set_layout(replace(self.layout,items=()))

    def undo(self):
        if self.history:
            self.dragging = False
            self.set_layout(self.history.pop(),remember=False)

    def relight(self):
        self.set_layout(replace(self.layout,light=self.light.get()),self.selected)

    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.layout.lines("room"))
        self.status.set("Set copied. Paste before the first shot and use @location room.")

    def load(self):
        path = filedialog.askopenfilename(parent=self.root,filetypes=[("Screenplay","*.txt")])
        if path:
            try:
                self.set_layout(read_layout(Path(path).read_text("utf-8-sig")))
            except (ValueError,OSError) as e:
                messagebox.showerror("Open failed",str(e))

    def save(self):
        try:
            folder = Path("stories")
            folder.mkdir(exist_ok=True)
            path = filedialog.asksaveasfilename(parent=self.root,initialdir=str(folder.resolve()),
                initialfile=self.layout.theme+"-set.txt",defaultextension=".txt",
                filetypes=[("Screenplay","*.txt")])
            if path:
                Path(path).write_text(script(self.layout),encoding="utf-8")
                self.status.set("Saved a new two-shot script with Jet.")
        except OSError as e:
            messagebox.showerror("Save failed",str(e))

    def close(self):
        self.renderer.ctx.release()
        self.root.destroy()


def open_editor():
    root = tk.Tk()
    Builder(root)
    root.mainloop()
