"""
CA Module View - Professional Edition
Modern dark theme for Correspondence Analysis.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

from src.ui.theme import Theme
from src.ui.components import StyledCard, PremiumButton
from src.ui.charts import create_embedded_chart, setup_chart_style
from src.modules.ca.engine import CAEngine
from src.core.context import AppContext

class CAView(tk.Toplevel):
    def __init__(self, parent, context: AppContext):
        super().__init__(parent)
        self.context = context
        self.title("DATA ANALYSIS • CA - Correspondence Analysis")
        self.state("zoomed")
        self.configure(bg=Theme.BG_DARK)
        self.bind('<Escape>', lambda e: self.destroy())
        
        setup_chart_style()
        self._build_ui()

    def _build_ui(self):
        # Premium Header with gradient
        self.header = tk.Frame(self, bg=Theme.BG_MEDIUM, height=80)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        
        # Top accent bar
        accent_bar = tk.Frame(self.header, height=4)
        accent_bar.pack(fill="x", side="top")
        for color in ["#f43f5e", "#ec4899", "#f472b6"]:
            tk.Frame(accent_bar, bg=color).pack(side="left", fill="both", expand=True)

        self.header_content = tk.Frame(self.header, bg=Theme.BG_MEDIUM)
        self.header_content.pack(expand=True, fill="both", padx=30)
        
        # Icon and title
        title_frame = tk.Frame(self.header_content, bg=Theme.BG_MEDIUM)
        title_frame.pack(side="left", fill="y")
        
        tk.Label(title_frame, text="📊", font=(Theme.FONT_FAMILY, 28),
                fg="#f43f5e", bg=Theme.BG_MEDIUM).pack(side="left", padx=(0, 15))
        
        self.title_label = tk.Label(title_frame, text="CA Analysis", 
                font=(Theme.FONT_FAMILY, 24, "bold"),
                fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM)
        self.title_label.pack(side="left")
        
        tk.Label(title_frame, text="  •  Correspondence Analysis (AFC)", 
                font=(Theme.FONT_FAMILY, 12),
                fg=Theme.TEXT_MUTED, bg=Theme.BG_MEDIUM).pack(side="left", padx=(10, 0))

        # Content Area
        self.content_container = tk.Frame(self, bg=Theme.BG_DARK)
        self.content_container.pack(fill="both", expand=True, padx=30, pady=25)

        self._render_dashboard()

    def _render_dashboard(self):
        for widget in self.content_container.winfo_children():
            widget.destroy()
        
        for widget in self.header_content.winfo_children():
            if getattr(widget, 'is_back_btn', False): widget.destroy()

        # Dashboard container
        dashboard_outer = tk.Frame(self.content_container, bg=Theme.BG_GLASS)
        dashboard_outer.pack(expand=True, fill="both")
        
        dashboard = tk.Frame(dashboard_outer, bg=Theme.BG_GLASS)
        dashboard.pack(expand=True, pady=30)

        # Data Controls Section
        tk.Label(dashboard, text="📁 DATA SOURCE", 
                font=(Theme.FONT_FAMILY, 14, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(0, 15))

        controls_frame = tk.Frame(dashboard, bg=Theme.BG_GLASS)
        controls_frame.pack(pady=(0, 30))

        load_btn = PremiumButton(controls_frame, text="📂 Load Table", command=self._on_load,
                  bg_color="#475569", hover_color="#64748b", width=180, height=50, font_size=11)
        load_btn.pack(side="left", padx=10)
        
        demo_btn = PremiumButton(controls_frame, text="🎲 Generate Demo", command=self._on_demo,
                  bg_color="#475569", hover_color="#64748b", width=180, height=50, font_size=11)
        demo_btn.pack(side="left", padx=10)

        # Analysis Section
        tk.Label(dashboard, text="📊 SELECT ANALYSIS TYPE", 
                font=(Theme.FONT_FAMILY, 14, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(20, 20))

        btn_grid = tk.Frame(dashboard, bg=Theme.BG_GLASS)
        btn_grid.pack()

        menu_items = [
            ("📋 Frequencies & Stats", "Contingency Table", "stats", "#f43f5e", "#e11d48"),
            ("🔥 Contingency Heatmap", "Visual Matrix", "heatmap", "#ec4899", "#db2777"),
            ("🎯 Factorial Biplot", "Row & Column Map", "biplot", "#8b5cf6", "#7c3aed"),
            ("📉 Chi² Analysis", "Independence Test", "chi2", "#f59e0b", "#d97706")
        ]

        for i, (text, subtitle, view_id, color, hover) in enumerate(menu_items):
            r, c = divmod(i, 2)
            
            btn_container = tk.Frame(btn_grid, bg=Theme.BG_GLASS)
            btn_container.grid(row=r*2, column=c, rowspan=2, padx=15, pady=12)
            
            btn = PremiumButton(btn_container, text=text, 
                                command=lambda v=view_id: self._switch_view(v),
                                bg_color=color, hover_color=hover, width=250, height=75,
                                font_size=12)
            btn.pack()
            
            tk.Label(btn_container, text=subtitle, font=(Theme.FONT_FAMILY, 9),
                    fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS).pack(pady=(5, 0))

    def _switch_view(self, view_id):
        if not hasattr(self, 'current_df'):
            messagebox.showinfo("Note", "Please load or generate data first.")
            return

        for widget in self.content_container.winfo_children():
            widget.destroy()

        for widget in self.header_content.winfo_children():
            if getattr(widget, 'is_back_btn', False): widget.destroy()

        back_btn = PremiumButton(self.header_content, text="⬅️ Back", 
                                command=self._render_dashboard,
                                bg_color="#475569", hover_color="#64748b", 
                                width=100, height=40, font_size=10)
        back_btn.is_back_btn = True
        back_btn.pack(side="right", pady=10)

        views = {"stats": self._render_stats, "heatmap": self._render_heatmap,
                 "biplot": self._render_biplot, "chi2": self._render_chi2}
        if view_id in views:
            views[view_id]()

    def _on_load(self):
        path = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.csv")])
        if not path: return
        try:
            df = pd.read_csv(path, index_col=0) if path.endswith('.csv') else pd.read_excel(path, index_col=0)
            df = df.select_dtypes(include=[np.number])
            self._update_data(df)
        except Exception as e: 
            messagebox.showerror("Error", str(e))

    def _on_demo(self):
        if not self.context.features:
            messagebox.showerror("Error", "Please load the Master Dataset first to sync features.")
            return
            
        np.random.seed(42)
        n_rows = 8
        n_cols = len(self.context.features)
        
        row_labels = [f"{self.context.individual_prefix}_{i+1}" for i in range(n_rows)]
        data = np.random.randint(1, 11, size=(n_rows, n_cols))
        
        df = pd.DataFrame(data, index=row_labels, columns=self.context.features)
        self._update_data(df)

    def _update_data(self, df):
        self.current_df = df
        engine = CAEngine(df)
        self.results = engine.run()
        self._switch_view("stats")

    def _render_stats(self):
        card = StyledCard(self.content_container, "Frequency Matrix", "📋")
        card.pack(fill="both", expand=True)
        t = tk.Text(card.content, bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE, 
                   font=(Theme.FONT_MONO, 10), relief="flat", padx=15, pady=10)
        content = "FREQUENCY MATRIX\n" + "="*30 + "\n" + self.current_df.to_string() + "\n\n"
        content += f"Chi2: {self.results['chi2']:.4f}\nP-Value: {self.results['p_value']:.4e}\nDOF: {self.results['dof']}"
        t.insert("1.0", content)
        t.config(state="disabled")
        t.pack(fill="both", expand=True, padx=10, pady=10)

    def _render_heatmap(self):
        card = StyledCard(self.content_container, "Contingency Heatmap", "🔥")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        sns.heatmap(self.current_df, annot=True, fmt="d", cmap="PuRd", ax=ax, cbar=False,
                   annot_kws={"color": Theme.TEXT_WHITE})
        ax.tick_params(colors=Theme.TEXT_MUTED)
        canvas.draw()

    def _render_biplot(self):
        card = StyledCard(self.content_container, "Factorial Biplot", "🎯")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        r = self.results
        ax.scatter(r['row_coords'][:,0], r['row_coords'][:,1], c="#06b6d4", label="Rows", s=60)
        ax.scatter(r['col_coords'][:,0], r['col_coords'][:,1], c="#f43f5e", label="Cols", s=60, marker="^")
        for i, txt in enumerate(r['row_names']): 
            ax.annotate(txt, (r['row_coords'][i,0], r['row_coords'][i,1]), color="#06b6d4", fontsize=9)
        for i, txt in enumerate(r['col_names']): 
            ax.annotate(txt, (r['col_coords'][i,0], r['col_coords'][i,1]), color="#f43f5e", fontsize=9)
        ax.axhline(0, color=Theme.TEXT_MUTED, lw=0.5)
        ax.axvline(0, color=Theme.TEXT_MUTED, lw=0.5)
        ax.legend()
        canvas.draw()

    def _render_chi2(self):
        card = StyledCard(self.content_container, "Chi² Independence Analysis", "📉")
        card.pack(fill="both", expand=True)
        t = tk.Text(card.content, bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE,
                   font=(Theme.FONT_MONO, 9), relief="flat", padx=15, pady=10)
        t.insert("1.0", "CONTRIBUTION TO CHI2\n" + "="*30 + "\n" + self.results['res_df'].to_string())
        t.config(state="disabled")
        t.pack(fill="both", expand=True, padx=10, pady=10)
