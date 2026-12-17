import os
import sys
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Dependency check & install
def install_and_import(package, import_name=None):
    import importlib
    try:
        return importlib.import_module(import_name or package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return importlib.import_module(import_name or package)

# Ensure required packages are installed
try:
    PIL = install_and_import("Pillow", "PIL")
    pillow_heif = install_and_import("pillow_heif")
    from PIL import Image
    pillow_heif.register_heif_opener()
except Exception as e:
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Dependency Error", f"Failed to load dependencies: {e}")
    except:
        print("Failed to load dependencies:", e)
    sys.exit(1)

class BobConvertApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ConvertCat by Cody Cantrell")
        self.root.geometry("580x470")
        self.root.configure(bg="#20242a")
        self.root.resizable(False, False)

        # Global style variables
        self.bg_color = "#20242a"
        self.fg_color = "#f0f0f0"
        self.accent_color = "#f58220"
        self.entry_bg = "#2d3139"
        self.entry_fg = "#ffffff"
        self.border_color = "#444444"
        self.muted_color = "#999999"
        self.font_family = "Segoe UI"

        # Title banner — full width
        self.title_label = tk.Label(root, text="ConvertCat", fg="white", bg="#f58220",
                                    font=("Impact", 22), anchor="center")
        self.title_label.pack(fill="x", pady=(0, 0))

        # Subtitle
        self.subtitle_label = tk.Label(root, text="by Cody Cantrell", fg=self.muted_color,
                                       bg=self.bg_color, font=("Segoe UI", 9))
        self.subtitle_label.pack(pady=(6, 22))

        # Input folder
        self.create_labeled_entry("Input Folder:", self.browse_input)

        # Output folder
        self.create_labeled_entry("Output Folder:", self.browse_output)

        # JPG subfolder checkbox
        self.use_jpg_subfolder = tk.BooleanVar(value=False)
        self.jpg_checkbox = tk.Checkbutton(
            root,
            text='Create / use "JPG" folder inside input folder',
            variable=self.use_jpg_subfolder,
            command=self.toggle_jpg_subfolder,
            fg=self.muted_color,
            bg=self.bg_color,
            selectcolor=self.bg_color,
            activeforeground=self.fg_color,
            activebackground=self.bg_color,
            font=(self.font_family, 9),
            cursor="hand2",
        )
        self.jpg_checkbox.pack(pady=(0, 5))

        # Convert button
        self.convert_button = tk.Button(
            root,
            text="Convert",
            bg=self.accent_color,
            fg="#ffffff",
            font=("Impact", 15),
            relief="flat",
            activebackground="#c4681a",
            activeforeground="white",
            cursor="hand2",
            command=self.convert_images
        )
        self.convert_button.pack(pady=18, ipadx=30, ipady=9)

        # Custom style for orange progress bar
        style = ttk.Style()
        style.theme_use("clam")  # allows color changes
        style.configure("orange.Horizontal.TProgressbar",
                        troughcolor="#161a1f",
                        bordercolor="#161a1f",
                        background=self.accent_color,
                        lightcolor=self.accent_color,
                        darkcolor=self.accent_color)

        # Progress bar
        self.progress = ttk.Progressbar(root, orient="horizontal", mode="determinate", length=460,
                                        style="orange.Horizontal.TProgressbar")
        self.progress.pack(pady=10)

        # Status label
        self.status_label = tk.Label(
            root,
            text="Waiting for input...",
            fg=self.muted_color,
            bg=self.bg_color,
            font=(self.font_family, 9, "italic")
        )
        self.status_label.pack(pady=5)

    def create_labeled_entry(self, label_text, browse_command):
        frame = tk.Frame(self.root, bg=self.bg_color)
        frame.pack(pady=(0, 12), padx=40, fill="x")
        label = tk.Label(frame, text=label_text, fg=self.muted_color, bg=self.bg_color,
                         font=(self.font_family, 9, "bold"))
        label.pack(anchor="w", pady=(0, 4))
        entry_frame = tk.Frame(frame, bg=self.bg_color)
        entry_frame.pack(fill="x")
        # Bordered container for the entry
        border_frame = tk.Frame(entry_frame, bg=self.border_color, padx=1, pady=1)
        border_frame.pack(side=tk.LEFT, fill="x", expand=True, padx=(0, 8))
        entry = tk.Entry(border_frame, width=45, bg=self.entry_bg, fg=self.entry_fg,
                         insertbackground="white", font=(self.font_family, 10),
                         relief="flat", bd=4,
                         disabledbackground=self.accent_color, disabledforeground="white")
        entry.pack(fill="x", expand=True)
        button = tk.Button(
            entry_frame,
            text="Browse",
            command=browse_command,
            bg=self.accent_color,
            fg="white",
            relief="flat",
            font=(self.font_family, 9, "bold"),
            activebackground="#c4681a",
            activeforeground="white",
            cursor="hand2",
            padx=10,
            pady=4,
        )
        button.pack(side=tk.LEFT)
        if "Input" in label_text:
            self.input_entry = entry
        else:
            self.output_entry = entry

    def toggle_jpg_subfolder(self):
        if self.use_jpg_subfolder.get():
            self.output_entry.config(state="disabled")
            self.jpg_checkbox.config(selectcolor=self.accent_color)
        else:
            self.output_entry.config(state="normal")
            self.jpg_checkbox.config(selectcolor=self.bg_color)

    def browse_input(self):
        folder = filedialog.askdirectory()
        if folder:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, folder)

    def browse_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder)

    def convert_images(self):
        input_folder = self.input_entry.get().strip()

        if not os.path.isdir(input_folder):
            messagebox.showerror("Error", "Invalid input folder")
            return

        if self.use_jpg_subfolder.get():
            output_folder = os.path.join(input_folder, "JPG")
            os.makedirs(output_folder, exist_ok=True)
        else:
            output_folder = self.output_entry.get().strip()
            if not os.path.isdir(output_folder):
                messagebox.showerror("Error", "Invalid output folder")
                return

        heic_files = [f for f in os.listdir(input_folder) if f.lower().endswith(".heic")]
        total = len(heic_files)

        if total == 0:
            messagebox.showinfo("No Files", "No HEIC files found in input folder.")
            return

        self.progress["value"] = 0
        self.progress["maximum"] = total
        converted = 0

        for i, file_name in enumerate(heic_files, start=1):
            input_path = os.path.join(input_folder, file_name)
            output_path = os.path.join(output_folder, os.path.splitext(file_name)[0] + ".jpg")
            try:
                img = Image.open(input_path)
                rgb_img = img.convert("RGB")
                rgb_img.save(output_path, "JPEG")
                converted += 1
            except Exception as e:
                print(f"Failed to convert {file_name}: {e}")

            # Update progress bar and label
            self.progress["value"] = i
            self.status_label.config(text=f"Converting... {i}/{total}")
            self.root.update_idletasks()

        self.status_label.config(text=f"Converted {converted} HEIC files to JPG.")
        messagebox.showinfo("Done", f"Converted {converted} HEIC files to JPG.")

if __name__ == "__main__":
    root = tk.Tk()
    app = BobConvertApp(root)
    try:
        root.mainloop()
    except Exception as e:
        messagebox.showerror("GUI Error", f"GUI failed to start: {e}")
        sys.exit(1)
