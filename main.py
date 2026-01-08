"""
Datasignalisation Professional V2 - Main Entry Point
Modern glassmorphism design with premium styling.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, font as tkfont
from typing import List, Tuple

from src.core.context import AppContext
from src.core.exceptions import DataScopeError
from src.data.loaders import load_excel_dataset
from src.ui.theme import Theme
from src.ui.components import PremiumButton
from src.modules.pca.view import PCAView
from src.modules.clustering.view import ClusteringView
from src.modules.ca.view import CAView
from src.modules.cybersecurity.view import SecurityView

class DataScopeApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.context = AppContext()
        self.root.title("Datasignalisation Professional V2")
        self.root.state('zoomed')
        self.root.configure(bg=Theme.BG_DARK)
        self.root.bind('<Escape>', lambda e: self.root.state('normal'))
        
        self.module_buttons: List[Tuple[PremiumButton, str, str]] = []
        self._build_ui()

    def _build_ui(self):
        self._build_header()
        self._build_main_card()
        self._build_footer()

    def _build_header(self):
        # Premium gradient-style header
        header = tk.Frame(self.root, bg=Theme.BG_MEDIUM, height=140)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        # Top accent line (gradient effect)
        accent_bar = tk.Frame(header, height=5)
        accent_bar.pack(fill="x", side="top")
        colors = ["#8b5cf6", "#06b6d4", "#22c55e", "#f59e0b"]
        for color in colors:
            tk.Frame(accent_bar, bg=color).pack(side="left", fill="both", expand=True)
        
        inner_header = tk.Frame(header, bg=Theme.BG_MEDIUM)
        inner_header.pack(expand=True, fill="both", pady=15)
        
        # Left side - Icon and Title
        left_frame = tk.Frame(inner_header, bg=Theme.BG_MEDIUM)
        left_frame.pack(side="left", padx=40)
        
        title_row = tk.Frame(left_frame, bg=Theme.BG_MEDIUM)
        title_row.pack(anchor="w")
        
        tk.Label(title_row, text="🔬", font=(Theme.FONT_FAMILY, 38),
                 fg=Theme.PRIMARY, bg=Theme.BG_MEDIUM).pack(side="left", padx=(0, 15))
        
        text_frame = tk.Frame(title_row, bg=Theme.BG_MEDIUM)
        text_frame.pack(side="left")
        
        tk.Label(text_frame, text="Datasignalisation", font=(Theme.FONT_FAMILY, 32, "bold"),
                 fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM).pack(anchor="w")
        tk.Label(text_frame, text="Enterprise Data Analysis & Security Suite",
                 font=(Theme.FONT_FAMILY, 12), fg=Theme.TEXT_MUTED,
                 bg=Theme.BG_MEDIUM).pack(anchor="w")
        
        # Bottom glow line
        tk.Frame(header, height=2, bg=Theme.PRIMARY).pack(side="bottom", fill="x")

    def _build_main_card(self):
        # Main container
        outer = tk.Frame(self.root, bg=Theme.BG_DARK)
        outer.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Two-column layout
        main_content = tk.Frame(outer, bg=Theme.BG_DARK)
        main_content.pack(fill="both", expand=True)
        main_content.grid_columnconfigure(0, weight=1)
        main_content.grid_columnconfigure(1, weight=2)
        main_content.grid_rowconfigure(0, weight=1)
        
        # LEFT PANEL - Dataset Loading
        left_panel = tk.Frame(main_content, bg=Theme.BG_GLASS, padx=2, pady=2)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        left_inner = tk.Frame(left_panel, bg=Theme.BG_GLASS)
        left_inner.pack(fill="both", expand=True, padx=25, pady=25)
        
        # Section title
        tk.Label(left_inner, text="📁 DATASET", font=(Theme.FONT_FAMILY, 14, "bold"),
                 fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(anchor="w", pady=(0, 20))
        
        # Load button
        self.btn_load = PremiumButton(left_inner, text="📂  Load Excel File", 
                                     command=self._on_load_click, bg_color="#22c55e", 
                                     hover_color="#16a34a", height=70, font_size=14)
        self.btn_load.pack(fill="x", pady=(0, 15))
        
        # Status
        self.status_lbl = tk.Label(left_inner, text="No data loaded",
                                  fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS, 
                                  font=(Theme.FONT_FAMILY, 10))
        self.status_lbl.pack(pady=(0, 25))

        # Prefix entry
        tk.Label(left_inner, text="Individual Prefix:", font=(Theme.FONT_FAMILY, 10),
                 fg=Theme.TEXT_SECONDARY, bg=Theme.BG_GLASS).pack(anchor="w", pady=(0, 5))
        
        self.entry_prefix = tk.Entry(left_inner, font=(Theme.FONT_FAMILY, 11), width=20,
                                    relief="flat", bd=0, fg=Theme.TEXT_WHITE, bg=Theme.BG_CARD,
                                    insertbackground=Theme.PRIMARY)
        self.entry_prefix.insert(0, "Individual")
        self.entry_prefix.pack(fill="x", ipady=10, ipadx=10)
        self.entry_prefix.bind("<KeyRelease>", self._update_prefix)
        
        # RIGHT PANEL - Analysis Modules
        right_panel = tk.Frame(main_content, bg=Theme.BG_GLASS)
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        right_inner = tk.Frame(right_panel, bg=Theme.BG_GLASS)
        right_inner.pack(fill="both", expand=True, padx=30, pady=25)
        
        # Section title
        tk.Label(right_inner, text="🧩 ANALYSIS MODULES", font=(Theme.FONT_FAMILY, 14, "bold"),
                 fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(anchor="w", pady=(0, 20))
        
        # Modules in 2x2 grid
        btn_frame = tk.Frame(right_inner, bg=Theme.BG_GLASS)
        btn_frame.pack(fill="both", expand=True)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        btn_frame.grid_rowconfigure(0, weight=1)
        btn_frame.grid_rowconfigure(1, weight=1)
        
        modules = [
            ("📈  PCA Analysis", "Principal Component Analysis", 
             lambda: PCAView(self.root, self.context), "#8b5cf6", "#7c3aed"),
            ("🤖  AI Clustering", "Machine Learning & Forecasting", 
             lambda: ClusteringView(self.root, self.context), "#06b6d4", "#0891b2"),
            ("📊  CA Analysis", "Correspondence Analysis (AFC)", 
             lambda: CAView(self.root, self.context), "#f43f5e", "#e11d48"),
            ("🛡️  Security", "Cybersecurity Analysis", 
             lambda: SecurityView(self.root, self.context), "#f59e0b", "#d97706")
        ]
        
        for idx, (title, subtitle, command, color, hover) in enumerate(modules):
            row, col = divmod(idx, 2)
            
            btn_container = tk.Frame(btn_frame, bg=Theme.BG_GLASS)
            btn_container.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
            
            # Create button with title
            btn = PremiumButton(btn_container, text=title, command=command,
                               bg_color=color, hover_color=hover, height=90,
                               font_size=15, disabled=True)
            btn.pack(fill="both", expand=True)
            
            # Subtitle label below button
            tk.Label(btn_container, text=subtitle, font=(Theme.FONT_FAMILY, 9),
                    fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS).pack(pady=(5, 0))
            
            self.module_buttons.append((btn, color, hover))

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=Theme.BG_MEDIUM, height=90)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        
        # Top accent line
        tk.Frame(footer, height=2, bg=Theme.PRIMARY).pack(fill="x")
        
        credits = tk.Frame(footer, bg=Theme.BG_MEDIUM)
        credits.pack(expand=True, fill="both", padx=40, pady=12)
        
        # Left: Developer
        s_frame = tk.Frame(credits, bg=Theme.BG_MEDIUM)
        s_frame.pack(side="left")
        tk.Label(s_frame, text="DEVELOPED BY", font=(Theme.FONT_FAMILY, 8, "bold"),
                 fg=Theme.TEXT_MUTED, bg=Theme.BG_MEDIUM).pack(anchor="w")
        tk.Label(s_frame, text="Khassali Alaaeddine", font=(Theme.FONT_FAMILY, 13, "bold"),
                 fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_MEDIUM).pack(anchor="w")
        
        # Center: Version
        c_frame = tk.Frame(credits, bg=Theme.BG_MEDIUM)
        c_frame.pack(expand=True)
        tk.Label(c_frame, text="© 2025 Datasignalisation  •  v2.0 Professional",
                 font=(Theme.FONT_FAMILY, 9), fg=Theme.TEXT_MUTED, 
                 bg=Theme.BG_MEDIUM).pack()
        
        # Right: Professor
        p_frame = tk.Frame(credits, bg=Theme.BG_MEDIUM)
        p_frame.pack(side="right")
        tk.Label(p_frame, text="SUPERVISED BY", font=(Theme.FONT_FAMILY, 8, "bold"),
                 fg=Theme.TEXT_MUTED, bg=Theme.BG_MEDIUM).pack(anchor="e")
        tk.Label(p_frame, text="DR. EL MKHALET MOUNA", font=(Theme.FONT_FAMILY, 13, "bold"),
                 fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM).pack(anchor="e")

    def _update_prefix(self, event=None):
        prefix = self.entry_prefix.get().strip()
        if prefix: self.context.set_individual_prefix(prefix)

    def _on_load_click(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if not filepath: return
        try:
            raw_df, scaled_df = load_excel_dataset(filepath)
            self.context.set_data(raw_df, scaled_df)
            self.status_lbl.config(text=f"✓ {len(raw_df)} records loaded", fg=Theme.SUCCESS,
                                  font=(Theme.FONT_FAMILY, 10, "bold"))
            for btn, color, hover in self.module_buttons: btn.enable(color, hover)
        except DataScopeError as e:
            messagebox.showerror("System Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = DataScopeApp(root)
    root.mainloop()
