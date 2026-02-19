import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import pyautogui
import threading
import time
from pynput import mouse, keyboard

class AntiCheatResearchTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Recoil Analysis Tool - Zoom & Speed Edition")
        self.root.geometry("1000x1000")
        
        self.points = [] 
        self.deltas = []
        self.is_shooting = False
        self.is_enabled = False
        self.current_step = 0
        
        # Zoom variabelen
        self.scale = 1.0
        self.orig_img = None
        self.tk_img = None
        
        # --- UI Elementen ---
        self.top_frame = tk.Frame(root)
        self.top_frame.pack(pady=10)

        self.btn_load = tk.Button(self.top_frame, text="1. Laad Afbeelding", command=self.load_image, width=20)
        self.btn_load.grid(row=0, column=0, padx=5)

        self.btn_reset = tk.Button(self.top_frame, text="Reset Punten", command=self.reset_points, width=20, bg="#ffcccc")
        self.btn_reset.grid(row=0, column=1, padx=5)
        
        self.instruction_label = tk.Label(root, text="Scroll = Zoom | Linksklik = Punt zetten | F6 = Aan/Uit")
        self.instruction_label.pack()

        # Canvas Frame
        self.canvas_frame = tk.Frame(root, bd=2, relief="sunken")
        self.canvas_frame.pack(expand=True, fill="both", padx=20, pady=5)
        
        self.canvas = tk.Canvas(self.canvas_frame, cursor="cross", bg="lightgrey")
        self.canvas.pack(expand=True, fill="both")
        
        self.canvas.bind("<Button-1>", self.add_point)
        self.canvas.bind("<MouseWheel>", self.on_zoom)

        # --- INSTELLINGEN FRAME ---
        self.controls_frame = tk.LabelFrame(root, text=" Script Fine-tuning ", padx=10, pady=10)
        self.controls_frame.pack(pady=10, fill="x", padx=20)

        # Slider 1: Kracht
        self.slider_label = tk.Label(self.controls_frame, text="Sensitivity Multiplier (Kracht van de trek):")
        self.slider_label.pack()
        self.sens_scale = tk.Scale(self.controls_frame, from_=0.0, to=10.0, resolution=0.1, orient=tk.HORIZONTAL, length=600)
        self.sens_scale.set(1.0)
        self.sens_scale.pack(pady=5)

        # Slider 2: Snelheid (Fire Rate)
        self.speed_label = tk.Label(self.controls_frame, text="Fire Rate Delay (Seconden tussen schoten - GMod Delay):")
        self.speed_label.pack()
        self.speed_scale = tk.Scale(self.controls_frame, from_=0.01, to=0.5, resolution=0.01, orient=tk.HORIZONTAL, length=600)
        self.speed_scale.set(0.1) # Default match met je GMod SWEP
        self.speed_scale.pack(pady=5)
        
        # Toggle en Status
        self.toggle_btn = tk.Button(root, text="SCRIPT STATUS: UIT (F6)", bg="red", fg="white", font=('Arial', 12, 'bold'), command=self.toggle_script, height=2)
        self.toggle_btn.pack(pady=10, fill="x", padx=20)
        
        self.status_label = tk.Label(root, text="Status: Klaar voor gebruik", font=('Arial', 10, 'italic'))
        self.status_label.pack(pady=5)

        # --- Listeners ---
        self.mouse_listener = mouse.Listener(on_click=self.on_click)
        self.mouse_listener.start()
        self.key_listener = keyboard.Listener(on_press=self.on_key_press)
        self.key_listener.start()
        
        threading.Thread(target=self.recoil_loop, daemon=True).start()

    def reset_points(self):
        self.points = []
        self.deltas = []
        self.redraw_canvas()
        self.status_label.config(text="Punten gereset.")

    def load_image(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            self.orig_img = Image.open(file_path)
            self.points = []
            self.deltas = []
            self.scale = 1.0
            self.redraw_canvas()

    def on_zoom(self, event):
        if not self.orig_img: return
        self.scale *= 1.2 if event.delta > 0 else 0.8
        self.scale = max(0.1, min(self.scale, 10.0))
        self.redraw_canvas()

    def redraw_canvas(self):
        if not self.orig_img: return
        new_w, new_h = int(self.orig_img.width * self.scale), int(self.orig_img.height * self.scale)
        resized = self.orig_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        self.tk_img = ImageTk.PhotoImage(resized)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        for p in self.points:
            sx, sy = p[0] * self.scale, p[1] * self.scale
            self.canvas.create_oval(sx-2, sy-2, sx+2, sy+2, fill="red")

    def add_point(self, event):
        if not self.orig_img: return
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        self.points.append((canvas_x / self.scale, canvas_y / self.scale))
        self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="red", outline="white")
        if len(self.points) > 1:
            p1, p2 = self.points[-2], self.points[-1]
            self.deltas.append((-(p2[0]-p1[0]), -(p2[1]-p1[1])))

    def toggle_script(self):
        self.is_enabled = not self.is_enabled
        self.toggle_btn.config(text=f"SCRIPT STATUS: {'ACTIEF' if self.is_enabled else 'UIT'} (F6)", bg="green" if self.is_enabled else "red")

    def on_key_press(self, key):
        if key == keyboard.Key.f6: self.toggle_script()

    def on_click(self, x, y, button, pressed):
        if button == mouse.Button.left and self.is_enabled:
            self.is_shooting = pressed
            if not pressed: self.current_step = 0

    def recoil_loop(self):
        while True:
            if self.is_shooting and self.is_enabled and self.deltas:
                if self.current_step < len(self.deltas):
                    dx, dy = self.deltas[self.current_step]
                    
                    # Waarden van de GUI sliders
                    mult = self.sens_scale.get()
                    current_delay = self.speed_scale.get()
                    
                    # Bewegingstijd (altijd iets korter dan de delay voor soepele overgang)
                    move_duration = current_delay * 0.4 
                    
                    pyautogui.moveRel(dx * mult, dy * mult, duration=move_duration)
                    
                    self.current_step += 1
                    time.sleep(max(0, current_delay - move_duration))
                else:
                    time.sleep(0.05)
            else:
                time.sleep(0.01)

if __name__ == "__main__":
    pyautogui.FAILSAFE = True
    root = tk.Tk()
    app = AntiCheatResearchTool(root)
    root.mainloop()