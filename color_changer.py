from PIL import Image
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
from PIL import ImageTk
import os

class ColorChanger:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Color Changer")
        self.root.geometry("700x600")
        
        self.original_image = None
        self.modified_image = None
        self.input_path = ""
        
        self.setup_ui()
    
    def setup_ui(self):
        # Title
        title = tk.Label(self.root, text="Image Color Changer", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # File selection
        file_frame = tk.Frame(self.root)
        file_frame.pack(pady=10, padx=20, fill="x")
        
        tk.Label(file_frame, text="Select Image:").pack(anchor="w")
        
        button_frame = tk.Frame(file_frame)
        button_frame.pack(fill="x", pady=5)
        
        self.file_label = tk.Label(button_frame, text="No file selected", 
                                  bg="white", relief="sunken", anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        tk.Button(button_frame, text="Browse", command=self.select_file).pack(side="right")
        
        # Color adjustment controls
        controls_frame = tk.Frame(self.root)
        controls_frame.pack(pady=20, padx=20, fill="x")
        
        # Hue shift
        tk.Label(controls_frame, text="Hue Shift:").pack(anchor="w")
        self.hue_var = tk.IntVar(value=0)
        hue_scale = tk.Scale(controls_frame, from_=-180, to=180, orient="horizontal", 
                            variable=self.hue_var, command=self.update_image)
        hue_scale.pack(fill="x", pady=5)
        
        # Saturation
        tk.Label(controls_frame, text="Saturation:").pack(anchor="w")
        self.sat_var = tk.DoubleVar(value=1.0)
        sat_scale = tk.Scale(controls_frame, from_=0.0, to=2.0, resolution=0.1, 
                            orient="horizontal", variable=self.sat_var, command=self.update_image)
        sat_scale.pack(fill="x", pady=5)
        
        # Brightness
        tk.Label(controls_frame, text="Brightness:").pack(anchor="w")
        self.bright_var = tk.DoubleVar(value=1.0)
        bright_scale = tk.Scale(controls_frame, from_=0.1, to=2.0, resolution=0.1, 
                               orient="horizontal", variable=self.bright_var, command=self.update_image)
        bright_scale.pack(fill="x", pady=5)
        
        # Color tint
        tint_frame = tk.Frame(controls_frame)
        tint_frame.pack(fill="x", pady=10)
        
        tk.Label(tint_frame, text="Color Tint:").pack(side="left")
        self.tint_color = (255, 255, 255)
        self.tint_button = tk.Button(tint_frame, text="Choose Color", 
                                    command=self.choose_tint_color, bg="white")
        self.tint_button.pack(side="left", padx=10)
        
        self.tint_var = tk.DoubleVar(value=0.0)
        tint_scale = tk.Scale(tint_frame, from_=0.0, to=1.0, resolution=0.1, 
                             orient="horizontal", variable=self.tint_var, command=self.update_image)
        tint_scale.pack(side="left", fill="x", expand=True, padx=10)
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Reset", command=self.reset_values).pack(side="left", padx=5)
        tk.Button(button_frame, text="Save Image", command=self.save_image, 
                 bg="#4CAF50", fg="white").pack(side="left", padx=5)
        
        # Preview
        preview_frame = tk.Frame(self.root)
        preview_frame.pack(pady=10, fill="both", expand=True)
        
        tk.Label(preview_frame, text="Preview:").pack()
        
        self.preview_label = tk.Label(preview_frame, text="No image loaded", 
                                     bg="lightgray", width=50, height=15)
        self.preview_label.pack(pady=10)
    
    def select_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        
        if file_path:
            self.input_path = file_path
            self.file_label.config(text=os.path.basename(file_path))
            self.load_image()
    
    def load_image(self):
        try:
            self.original_image = Image.open(self.input_path).convert('RGB')
            self.modified_image = self.original_image.copy()
            self.show_preview()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def choose_tint_color(self):
        color = colorchooser.askcolor(title="Choose Tint Color")
        if color[0]:
            self.tint_color = tuple(int(c) for c in color[0])
            self.tint_button.config(bg=color[1])
            self.update_image()
    
    def update_image(self, *args):
        if not self.original_image:
            return
        
        # Start with original image
        img = self.original_image.copy()
        
        # Convert to HSV for hue/saturation adjustments
        import colorsys
        pixels = img.load()
        width, height = img.size
        
        for x in range(width):
            for y in range(height):
                r, g, b = pixels[x, y]
                
                # Convert to HSV
                h, s, v = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
                
                # Apply hue shift
                h = (h + self.hue_var.get()/360.0) % 1.0
                
                # Apply saturation
                s = min(1.0, s * self.sat_var.get())
                
                # Apply brightness
                v = min(1.0, v * self.bright_var.get())
                
                # Convert back to RGB
                r, g, b = colorsys.hsv_to_rgb(h, s, v)
                r, g, b = int(r*255), int(g*255), int(b*255)
                
                # Apply color tint
                tint_strength = self.tint_var.get()
                if tint_strength > 0:
                    tr, tg, tb = self.tint_color
                    r = int(r * (1 - tint_strength) + tr * tint_strength)
                    g = int(g * (1 - tint_strength) + tg * tint_strength)
                    b = int(b * (1 - tint_strength) + tb * tint_strength)
                
                pixels[x, y] = (r, g, b)
        
        self.modified_image = img
        self.show_preview()
    
    def show_preview(self):
        if not self.modified_image:
            return
        
        # Resize for preview
        preview_img = self.modified_image.copy()
        preview_img.thumbnail((400, 300), Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(preview_img)
        
        # Update preview
        self.preview_label.config(image=photo, text="")
        self.preview_label.image = photo
    
    def reset_values(self):
        self.hue_var.set(0)
        self.sat_var.set(1.0)
        self.bright_var.set(1.0)
        self.tint_var.set(0.0)
        self.tint_color = (255, 255, 255)
        self.tint_button.config(bg="white")
        self.update_image()
    
    def save_image(self):
        if not self.modified_image:
            messagebox.showerror("Error", "No image to save!")
            return
        
        output_path = filedialog.asksaveasfilename(
            title="Save Modified Image",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")]
        )
        
        if output_path:
            try:
                self.modified_image.save(output_path)
                messagebox.showinfo("Success", f"Image saved to: {output_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorChanger(root)
    root.mainloop()