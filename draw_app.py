# draw_app.py
import tkinter as tk
from tkinter import colorchooser, filedialog, ttk, messagebox
from PIL import Image, ImageDraw

class DrawingApp:
    def __init__(self, root, w=900, h=600, bg="white"):
        self.root = root
        self.root.title("Python Drawing App")
        self.w, self.h = w, h
        self.bg = bg

        self.brush_color = "#111111"
        self.brush_size = 6
        self.eraser_mode = False
        self.last = None  

        
        self.img = Image.new("RGB", (self.w, self.h), self.bg)
        self.drawer = ImageDraw.Draw(self.img)

        # UI
        self._build_ui()

       
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    
        self.root.bind("<Control-s>", lambda e: self._save())
        self.root.bind("<Control-z>", lambda e: self._clear())
        self.root.bind("<Key-e>", lambda e: self._toggle_eraser())
        self.root.bind("<Key-c>", lambda e: self._pick_color())

    def _build_ui(self):
        toolbar = ttk.Frame(self.root, padding=6)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text="Color", command=self._pick_color).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Eraser (E)", command=self._toggle_eraser).pack(side=tk.LEFT, padx=(6,0))
        ttk.Button(toolbar, text="Clear (Ctrl+Z)", command=self._clear).pack(side=tk.LEFT, padx=(6,0))
        ttk.Button(toolbar, text="Save (Ctrl+S)", command=self._save).pack(side=tk.LEFT, padx=(6,0))

        ttk.Label(toolbar, text=" Size ").pack(side=tk.LEFT, padx=(12,0))
        self.size_var = tk.IntVar(value=self.brush_size)
        size_spin = ttk.Spinbox(toolbar, from_=1, to=60, width=4, textvariable=self.size_var, command=self._update_size)
        size_spin.pack(side=tk.LEFT)

        self.mode_lbl = ttk.Label(toolbar, text="Mode: Brush", foreground="#444")
        self.mode_lbl.pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(self.root, bg=self.bg, width=self.w, height=self.h, highlightthickness=0, cursor="tcross")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def _pick_color(self):
        color = colorchooser.askcolor(initialcolor=self.brush_color)[1]
        if color:
            self.brush_color = color
            self.eraser_mode = False
            self._update_mode_label()

    def _toggle_eraser(self):
        self.eraser_mode = not self.eraser_mode
        self._update_mode_label()

    def _update_mode_label(self):
        if self.eraser_mode:
            self.mode_lbl.config(text=f"Mode: Eraser  •  Size {self.brush_size}")
        else:
            self.mode_lbl.config(text=f"Mode: Brush  •  {self.brush_color}  •  Size {self.brush_size}")

    def _update_size(self):
        try:
            v = int(self.size_var.get())
            self.brush_size = max(1, min(60, v))
            self._update_mode_label()
        except ValueError:
            pass

    def _on_press(self, event):
        self.last = (event.x, event.y)
        self._draw_point(event.x, event.y)

    def _on_drag(self, event):
        if self.last is None:
            self.last = (event.x, event.y)
        x0, y0 = self.last
        x1, y1 = event.x, event.y
        color = self.bg if self.eraser_mode else self.brush_color
        width = self.brush_size

        self.canvas.create_line(x0, y0, x1, y1, fill=color, width=width, capstyle=tk.ROUND, smooth=True)
        
        self.drawer.line([x0, y0, x1, y1], fill=color, width=width, joint="curve")

        self.last = (x1, y1)

    def _on_release(self, _):
        self.last = None

    def _draw_point(self, x, y):
       
        r = self.brush_size // 2
        color = self.bg if self.eraser_mode else self.brush_color
        self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline=color)
        self.drawer.ellipse([x-r, y-r, x+r, y+r], fill=color, outline=color)

    def _clear(self):
        if messagebox.askyesno("Clear", "Clear the canvas?"):
            self.canvas.delete("all")
            self.img.paste(self.bg, [0, 0, self.w, self.h])
            self.drawer = ImageDraw.Draw(self.img)

    def _save(self):
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")])
        if path:
            
            self.img.save(path, "PNG")
            messagebox.showinfo("Saved", f"Saved to:\n{path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingApp(root)
    root.mainloop()
