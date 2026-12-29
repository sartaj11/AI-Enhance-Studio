
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk
import threading

from engine.image_enhancer import ImageEnhancer


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "output"

BG = "#10131C"
SIDEBAR = "#171C28"
PANEL = "#1C2332"
PANEL_LIGHT = "#242D40"
ACCENT = "#7867F7"
ACCENT_HOVER = "#9184FF"
TEXT = "#F1F3F9"
MUTED = "#9AA5B8"
SUCCESS = "#35C991"
BORDER = "#30394C"


class AIEnhanceStudio:

    def __init__(self, root):

        self.root = root
        self.root.title("AI Enhance Studio")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 680)
        self.root.configure(bg=BG)

        self.selected_image = None
        self.original_photo = None
        self.enhanced_photo = None
        self.enhancer = None
        self.model_ready = False
        self.processing = False

        OUTPUT_DIR.mkdir(exist_ok=True)

        self.setup_styles()
        self.build_interface()

        self.root.after(500, self.load_model)

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Studio.Horizontal.TProgressbar",
            troughcolor=PANEL_LIGHT,
            background=ACCENT,
            bordercolor=PANEL_LIGHT,
            lightcolor=ACCENT,
            darkcolor=ACCENT
        )

    # --------------------------------------------------
    # MAIN INTERFACE
    # --------------------------------------------------

    def build_interface(self):

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        self.build_sidebar()

        self.main_area = tk.Frame(
            self.root,
            bg=BG
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        self.build_header()
        self.build_workspace()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    def build_sidebar(self):

        sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR,
            width=230
        )

        sidebar.grid(
            row=0,
            column=0,
            sticky="ns"
        )

        sidebar.grid_propagate(False)

        logo = tk.Label(
            sidebar,
            text="✦ AI ENHANCE",
            font=("Segoe UI", 17, "bold"),
            fg=TEXT,
            bg=SIDEBAR
        )

        logo.pack(pady=(30, 5))

        tk.Label(
            sidebar,
            text="STUDIO",
            font=("Segoe UI", 9, "bold"),
            fg=ACCENT,
            bg=SIDEBAR
        ).pack(pady=(0, 35))

        self.nav_button(sidebar, "▦   Dashboard", False)
        self.nav_button(sidebar, "✧   Image Enhancer", True)
        self.nav_button(sidebar, "▷   Video Enhancer", False)
        self.nav_button(sidebar, "⚙   Settings", False)

        bottom = tk.Frame(
            sidebar,
            bg=SIDEBAR
        )

        bottom.pack(side="bottom", fill="x", pady=20)

        tk.Label(
            bottom,
            text="AI ENGINE",
            fg=MUTED,
            bg=SIDEBAR,
            font=("Segoe UI", 9, "bold")
        ).pack(pady=5)

        self.engine_status = tk.Label(
            bottom,
            text="● Initializing...",
            fg="#E5B85C",
            bg=SIDEBAR,
            font=("Segoe UI", 10)
        )

        self.engine_status.pack(pady=5)

        tk.Label(
            bottom,
            text="Version 1.0.0",
            fg=MUTED,
            bg=SIDEBAR,
            font=("Segoe UI", 8)
        ).pack(pady=10)

    def nav_button(self, parent, text, active):

        button = tk.Button(
            parent,
            text=text,
            anchor="w",
            padx=22,
            pady=13,
            relief="flat",
            bd=0,
            bg=PANEL if active else SIDEBAR,
            fg=ACCENT_HOVER if active else MUTED,
            activebackground=PANEL_LIGHT,
            activeforeground=TEXT,
            font=("Segoe UI", 10, "bold" if active else "normal"),
            cursor="hand2"
        )

        button.pack(fill="x", padx=12, pady=4)

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    def build_header(self):

        header = tk.Frame(
            self.main_area,
            bg=BG,
            height=90
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=30,
            pady=(20, 10)
        )

        header.grid_columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="Image Enhancement",
            fg=TEXT,
            bg=BG,
            font=("Segoe UI", 23, "bold")
        ).grid(row=0, column=0, sticky="w")

        tk.Label(
            header,
            text="Restore and upscale your images using AI.",
            fg=MUTED,
            bg=BG,
            font=("Segoe UI", 10)
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.upload_button = tk.Button(
            header,
            text="+  Upload Image",
            command=self.select_image,
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=11,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )

        self.upload_button.grid(
            row=0,
            column=1,
            rowspan=2,
            sticky="e",
            padx=10
        )

    # --------------------------------------------------
    # WORKSPACE
    # --------------------------------------------------

    def build_workspace(self):

        workspace = tk.Frame(
            self.main_area,
            bg=BG
        )

        workspace.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=10
        )

        workspace.grid_rowconfigure(0, weight=1)
        workspace.grid_columnconfigure(0, weight=3)
        workspace.grid_columnconfigure(1, weight=1)

        self.build_preview_area(workspace)
        self.build_control_panel(workspace)

    # --------------------------------------------------
    # IMAGE PREVIEWS
    # --------------------------------------------------

    def build_preview_area(self, parent):

        preview_area = tk.Frame(
            parent,
            bg=BG
        )

        preview_area.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 15)
        )

        preview_area.grid_rowconfigure(1, weight=1)
        preview_area.grid_columnconfigure(0, weight=1)
        preview_area.grid_columnconfigure(1, weight=1)

        tk.Label(
            preview_area,
            text="ORIGINAL IMAGE",
            fg=MUTED,
            bg=BG,
            font=("Segoe UI", 9, "bold")
        ).grid(row=0, column=0, sticky="w", pady=10)

        tk.Label(
            preview_area,
            text="ENHANCED IMAGE",
            fg=MUTED,
            bg=BG,
            font=("Segoe UI", 9, "bold")
        ).grid(row=0, column=1, sticky="w", pady=10)

        self.original_panel = self.create_image_panel(
            preview_area,
            0,
            1,
            "Select an image to begin"
        )

        self.enhanced_panel = self.create_image_panel(
            preview_area,
            1,
            1,
            "Enhanced image will appear here"
        )

    def create_image_panel(self, parent, column, row, placeholder):

        panel = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        panel.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=5,
            pady=5
        )

        panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        label = tk.Label(
            panel,
            text=placeholder,
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 10),
            wraplength=220
        )

        label.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10
        )

        return label

    def show_preview(self, image_path, target, original=False):

        image = Image.open(image_path).convert("RGB")

        image.thumbnail((390, 390), Image.Resampling.LANCZOS)

        photo = ImageTk.PhotoImage(image)

        target.configure(
            image=photo,
            text=""
        )

        if original:
            self.original_photo = photo
        else:
            self.enhanced_photo = photo

    # --------------------------------------------------
    # CONTROL PANEL
    # --------------------------------------------------

    def build_control_panel(self, parent):

        panel = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=BORDER,
            highlightthickness=1,
            width=250
        )

        panel.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        panel.grid_propagate(False)

        tk.Label(
            panel,
            text="Enhancement Settings",
            fg=TEXT,
            bg=PANEL,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=18, pady=(25, 20))

        self.add_setting(
            panel,
            "AI MODEL",
            "Real-ESRGAN x4plus"
        )

        self.add_setting(
            panel,
            "UPSCALE FACTOR",
            "4× Upscaling"
        )

        self.add_setting(
            panel,
            "PROCESSING DEVICE",
            "CPU (FP32)"
        )

        tk.Frame(
            panel,
            bg=BORDER,
            height=1
        ).pack(fill="x", padx=18, pady=20)

        tk.Label(
            panel,
            text="OUTPUT",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=18, pady=5)

        tk.Label(
            panel,
            text="PNG Image",
            fg=TEXT,
            bg=PANEL,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=18, pady=5)

        self.enhance_button = tk.Button(
            panel,
            text="✦  Enhance Image",
            command=self.start_enhancement,
            state="disabled",
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            disabledforeground="#777777",
            relief="flat",
            padx=10,
            pady=13,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )

        self.enhance_button.pack(
            fill="x",
            padx=18,
            pady=(25, 10)
        )

        self.progress = ttk.Progressbar(
            panel,
            style="Studio.Horizontal.TProgressbar",
            mode="indeterminate"
        )

        self.progress.pack(
            fill="x",
            padx=18,
            pady=8
        )

        self.status_label = tk.Label(
            panel,
            text="Waiting for image...",
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 9),
            wraplength=210
        )

        self.status_label.pack(
            anchor="w",
            padx=18,
            pady=8
        )

        self.save_button = tk.Button(
            panel,
            text="Save As...",
            command=self.save_image_as,
            state="disabled",
            bg=PANEL_LIGHT,
            fg=TEXT,
            activebackground=BORDER,
            activeforeground=TEXT,
            disabledforeground="#777777",
            relief="flat",
            pady=10,
            font=("Segoe UI", 9),
            cursor="hand2"
        )

        self.save_button.pack(
            fill="x",
            padx=18,
            pady=8
        )

    def add_setting(self, parent, heading, value):

        tk.Label(
            parent,
            text=heading,
            fg=MUTED,
            bg=PANEL,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=18, pady=(8, 3))

        tk.Label(
            parent,
            text=value,
            fg=TEXT,
            bg=PANEL,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=18, pady=(0, 8))

    # --------------------------------------------------
    # MODEL INITIALIZATION
    # --------------------------------------------------

    def load_model(self):

        self.engine_status.configure(
            text="● Loading AI model...",
            fg="#E5B85C"
        )

        def worker():

            try:
                enhancer = ImageEnhancer(tile=128)

                self.root.after(
                    0,
                    lambda: self.model_loaded(enhancer)
                )

            except Exception as error:

                self.root.after(
                    0,
                    lambda e=str(error): self.model_error(e)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def model_loaded(self, enhancer):

        self.enhancer = enhancer
        self.model_ready = True

        self.engine_status.configure(
            text="● AI Engine Ready",
            fg=SUCCESS
        )

        if self.selected_image and not self.processing:
            self.enhance_button.configure(state="normal")

        self.status_label.configure(
            text="AI engine ready. Select an image."
        )

    def model_error(self, error):

        self.engine_status.configure(
            text="● Engine Error",
            fg="#FF6565"
        )

        self.status_label.configure(
            text="Model initialization failed."
        )

        messagebox.showerror(
            "AI Engine Error",
            error
        )

    # --------------------------------------------------
    # IMAGE SELECTION
    # --------------------------------------------------

    def select_image(self):

        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        try:
            with Image.open(path) as image:
                image.verify()

            self.selected_image = Path(path)

            self.show_preview(
                self.selected_image,
                self.original_panel,
                original=True
            )

            self.enhanced_panel.configure(
                image="",
                text="Ready for enhancement"
            )

            self.enhanced_photo = None
            self.save_button.configure(state="disabled")

            self.status_label.configure(
                text=f"Selected: {self.selected_image.name}"
            )

            if self.model_ready:
                self.enhance_button.configure(state="normal")

        except Exception as error:

            messagebox.showerror(
                "Image Error",
                f"Could not open image:\n{error}"
            )

    # --------------------------------------------------
    # ENHANCEMENT
    # --------------------------------------------------

    def start_enhancement(self):

        if not self.model_ready or self.processing:
            return

        if not self.selected_image:
            messagebox.showwarning(
                "No Image",
                "Please select an image first."
            )
            return

        self.processing = True

        self.enhance_button.configure(
            state="disabled"
        )

        self.upload_button.configure(
            state="disabled"
        )

        self.save_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Enhancing image using AI..."
        )

        self.progress.start(12)

        output_path = (
            OUTPUT_DIR /
            f"{self.selected_image.stem}_enhanced.png"
        )

        def worker():

            try:

                result = self.enhancer.enhance(
                    self.selected_image,
                    output_path
                )

                self.root.after(
                    0,
                    lambda p=result: self.enhancement_complete(p)
                )

            except Exception as error:

                self.root.after(
                    0,
                    lambda e=str(error): self.enhancement_error(e)
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def enhancement_complete(self, output_path):

        self.processing = False

        self.progress.stop()

        self.upload_button.configure(state="normal")

        self.enhance_button.configure(
            state="normal"
        )

        self.show_preview(
            output_path,
            self.enhanced_panel
        )

        self.save_button.configure(
            state="normal"
        )

        self.status_label.configure(
            text="Enhancement completed successfully!"
        )

        messagebox.showinfo(
            "Success",
            f"Enhanced image saved:\n{output_path}"
        )

    def enhancement_error(self, error):

        self.processing = False

        self.progress.stop()

        self.upload_button.configure(state="normal")

        self.enhance_button.configure(
            state="normal" if self.selected_image else "disabled"
        )

        self.status_label.configure(
            text="Enhancement failed."
        )

        messagebox.showerror(
            "Enhancement Error",
            error
        )

    # --------------------------------------------------
    # SAVE IMAGE
    # --------------------------------------------------

    def save_image_as(self):

        source = (
            OUTPUT_DIR /
            f"{self.selected_image.stem}_enhanced.png"
        )

        if not source.exists():
            messagebox.showwarning(
                "Not Available",
                "No enhanced image is available."
            )
            return

        destination = filedialog.asksaveasfilename(
            title="Save Enhanced Image",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg")
            ]
        )

        if destination:

            try:
                with Image.open(source) as image:
                    image.save(destination)

                messagebox.showinfo(
                    "Saved",
                    f"Image saved successfully:\n{destination}"
                )

            except Exception as error:

                messagebox.showerror(
                    "Save Error",
                    str(error)
                )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

def run_app():

    root = tk.Tk()

    app = AIEnhanceStudio(root)

    root.mainloop()


if __name__ == "__main__":
    run_app()
