"""
PCA Module View - Professional Edition
Modern dark theme with premium button styling.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

from src.ui.theme import Theme
from src.ui.components import StyledCard, PremiumButton
from src.ui.charts import create_embedded_chart, setup_chart_style
from src.modules.pca.engine import PCAEngine
from src.core.context import AppContext

class PCAView(tk.Toplevel):
    def __init__(self, parent, context: AppContext):
        super().__init__(parent)
        self.context = context
        self.title("DATA ANALYSIS • PCA - Principal Component Analysis")
        self.state("zoomed")
        self.configure(bg=Theme.BG_DARK)
        self.bind('<Escape>', lambda e: self.destroy())
        
        if self.context.scaled_data is None:
            messagebox.showerror("Error", "No dataset loaded.")
            self.destroy()
            return
            
        self.engine = PCAEngine(self.context.raw_data, self.context.scaled_data)
        setup_chart_style()
        self._build_ui()
        self._run_analysis()

    def _build_ui(self):
        # Premium Header with gradient accent
        self.header = tk.Frame(self, bg=Theme.BG_MEDIUM, height=80)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        
        # Top accent bar
        accent_bar = tk.Frame(self.header, height=4)
        accent_bar.pack(fill="x", side="top")
        for color in ["#8b5cf6", "#06b6d4", "#22c55e"]:
            tk.Frame(accent_bar, bg=color).pack(side="left", fill="both", expand=True)
        
        self.header_content = tk.Frame(self.header, bg=Theme.BG_MEDIUM)
        self.header_content.pack(expand=True, fill="both", padx=30)
        
        # Icon and title
        title_frame = tk.Frame(self.header_content, bg=Theme.BG_MEDIUM)
        title_frame.pack(side="left", fill="y")
        
        tk.Label(title_frame, text="📈", font=(Theme.FONT_FAMILY, 28),
                fg="#8b5cf6", bg=Theme.BG_MEDIUM).pack(side="left", padx=(0, 15))
        
        tk.Label(title_frame, text="PCA Analysis", 
                font=(Theme.FONT_FAMILY, 24, "bold"),
                fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM).pack(side="left")
        
        tk.Label(title_frame, text="  •  Principal Component Analysis", 
                font=(Theme.FONT_FAMILY, 12),
                fg=Theme.TEXT_MUTED, bg=Theme.BG_MEDIUM).pack(side="left", padx=(10, 0))

        # Content Container
        self.content_container = tk.Frame(self, bg=Theme.BG_DARK)
        self.content_container.pack(fill="both", expand=True, padx=30, pady=25)

        self._render_dashboard()

    def _render_dashboard(self):
        # Clear current content
        for widget in self.content_container.winfo_children():
            widget.destroy()
        
        # Reset header (remove back button if any)
        for widget in self.header_content.winfo_children():
            if getattr(widget, 'is_back_btn', False): widget.destroy()

        # Dashboard container with glass background
        dashboard_outer = tk.Frame(self.content_container, bg=Theme.BG_GLASS)
        dashboard_outer.pack(expand=True, fill="both")
        
        dashboard = tk.Frame(dashboard_outer, bg=Theme.BG_GLASS)
        dashboard.pack(expand=True, pady=40)
        
        # Section title
        tk.Label(dashboard, text="📊 SELECT ANALYSIS TYPE", 
                font=(Theme.FONT_FAMILY, 16, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(0, 30))

        # Button grid
        btn_grid = tk.Frame(dashboard, bg=Theme.BG_GLASS)
        btn_grid.pack()

        menu_items = [
            ("📋 Descriptive Statistics", "Statistics & Summary", "stats", "#8b5cf6", "#7c3aed"),
            ("🔢 Centered-Reduced Matrix", "Z-Score Values", "matrix", "#8b5cf6", "#7c3aed"),
            ("🔥 Correlation Matrix", "Variable Correlations", "corr", "#f43f5e", "#e11d48"),
            ("⚡ Inertia (Scree Plot)", "Variance Analysis", "inertia", "#22c55e", "#16a34a"),
            ("🔄 Circle of Correlations", "Variable Mapping", "circle", "#06b6d4", "#0891b2"),
            ("🎯 Factorial Plan", "Individual Projection", "plan", "#f59e0b", "#d97706"),
            ("✨ Quality of Representation", "COS² Values", "quality", "#8b5cf6", "#7c3aed"),
            ("📈 Individual Contributions", "Contribution %", "contrib", "#8b5cf6", "#7c3aed")
        ]

        # 4 columns grid
        for i, (text, subtitle, view_id, color, hover) in enumerate(menu_items):
            r, c = divmod(i, 4)
            
            btn_container = tk.Frame(btn_grid, bg=Theme.BG_GLASS)
            btn_container.grid(row=r*2, column=c, rowspan=2, padx=12, pady=12)
            
            btn = PremiumButton(btn_container, text=text, 
                                command=lambda v=view_id: self._switch_view(v),
                                bg_color=color, hover_color=hover, width=220, height=75,
                                font_size=11)
            btn.pack()
            
            tk.Label(btn_container, text=subtitle, font=(Theme.FONT_FAMILY, 9),
                    fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS).pack(pady=(5, 0))

    def _run_analysis(self):
        try:
            self.results = self.engine.run()
        except Exception as e:
            messagebox.showerror("Analysis Error", str(e))

    def _switch_view(self, view_id):
        # Clear current content
        for widget in self.content_container.winfo_children():
            widget.destroy()

        # Add Back Button to Header
        for widget in self.header_content.winfo_children():
            if getattr(widget, 'is_back_btn', False): widget.destroy()

        back_btn = PremiumButton(self.header_content, text="⬅️ Back", 
                                command=self._render_dashboard,
                                bg_color="#475569", hover_color="#64748b", 
                                width=100, height=40, font_size=10)
        back_btn.is_back_btn = True
        back_btn.pack(side="right", pady=10)

        # Render selected view
        views = {
            "stats": self._render_stats,
            "matrix": self._render_matrix,
            "corr": self._render_corr,
            "inertia": self._render_inertia,
            "circle": self._render_circle,
            "plan": self._render_plan,
            "quality": self._render_quality,
            "contrib": self._render_contrib
        }
        if view_id in views:
            views[view_id]()

    def _create_text_card(self, parent, title, icon, content, font_size=9):
        card = StyledCard(parent, title, icon)
        txt = tk.Text(card.content, bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE,
                     font=(Theme.FONT_MONO, font_size), relief="flat", wrap="none",
                     padx=15, pady=10, insertbackground=Theme.PRIMARY)
        sy = tk.Scrollbar(card.content, orient="vertical", command=txt.yview)
        sx = tk.Scrollbar(card.content, orient="horizontal", command=txt.xview)
        txt.config(yscrollcommand=sy.set, xscrollcommand=sx.set)
        txt.insert("1.0", content)
        txt.config(state="disabled")
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        txt.pack(side="left", fill="both", expand=True)
        return card

    def _render_stats(self):
        stats_text = "         MEAN & STANDARD DEVIATION\n" + "═" * 50 + "\n\n"
        stats_text += self.results['desc_stats'].T.to_string()
        self._create_text_card(self.content_container, "Descriptive Statistics", "📊", stats_text, 10).pack(fill="both", expand=True)

    def _render_matrix(self):
        labels = self.context.get_individual_labels()
        df_display = self.results['scaled_data'].copy()
        df_display.index = labels
        matrix_text = df_display.round(4).to_string()
        self._create_text_card(self.content_container, "Centered-Reduced Matrix (Z-Scores)", "🔢", matrix_text, 9).pack(fill="both", expand=True)

    def _render_corr(self):
        card = StyledCard(self.content_container, "Correlation Matrix Heatmap", "🔥")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        sns.heatmap(self.results['corr_matrix'], annot=True, cmap='RdYlBu_r', fmt=".2f", ax=ax,
                    linewidths=0.8, cbar_kws={"shrink": 0.8}, annot_kws={"size": 9, "weight": "bold"})
        ax.tick_params(labelsize=9, rotation=45)
        canvas.draw()

    def _render_inertia(self):
        card = StyledCard(self.content_container, "Explained Variance (Scree Plot)", "⚡")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        inertia = self.results['inertia']
        n_comp = min(10, len(inertia))
        bars = ax.bar([f'PC{i+1}' for i in range(n_comp)], inertia[:n_comp], color="#22c55e", alpha=0.9)
        for bar, val in zip(bars, inertia[:n_comp]):
            ax.annotate(f'{val:.1f}%', (bar.get_x() + bar.get_width()/2, bar.get_height()), 
                       ha='center', va='bottom', fontsize=9, color=Theme.TEXT_WHITE)
        ax.set_ylabel("Explained Variance (%)", color=Theme.TEXT_SECONDARY)
        canvas.draw()

    def _render_plan(self):
        card = StyledCard(self.content_container, "Projection of Individuals (PC1 vs PC2)", "🎯")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content, figsize=(10, 7))
        ax.scatter(self.results['components'][:, 0], self.results['components'][:, 1], 
                  c="#8b5cf6", s=80, alpha=0.85, zorder=3)
        labels = self.context.get_individual_labels()
        for i, txt in enumerate(labels):
            ax.annotate(txt, (self.results['components'][i, 0], self.results['components'][i, 1]), 
                       fontsize=8, alpha=0.9, color=Theme.TEXT_WHITE, xytext=(5, 5), textcoords='offset points')
        ax.axhline(0, color=Theme.TEXT_MUTED, linestyle='--', alpha=0.7)
        ax.axvline(0, color=Theme.TEXT_MUTED, linestyle='--', alpha=0.7)
        ax.set_xlabel(f"PC1 ({self.results['inertia'][0]:.1f}%)", color=Theme.TEXT_SECONDARY)
        ax.set_ylabel(f"PC2 ({self.results['inertia'][1]:.1f}%)", color=Theme.TEXT_SECONDARY)
        canvas.draw()

    def _render_circle(self):
        card = StyledCard(self.content_container, "Variables Factor Map", "🔄")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content, figsize=(8, 7))
        loadings = self.results['loadings']
        for i, feat in enumerate(self.results['features']):
            ax.arrow(0, 0, loadings[i, 0], loadings[i, 1], head_width=0.05, head_length=0.04, 
                    fc="#f43f5e", ec="#f43f5e", lw=2)
            ax.text(loadings[i, 0] * 1.15, loadings[i, 1] * 1.15, feat, ha='center', 
                   fontweight='bold', color=Theme.TEXT_WHITE)
        ax.add_artist(plt.Circle((0,0), 1, color="#06b6d4", fill=False, lw=2))
        ax.set_xlim(-1.25, 1.25); ax.set_ylim(-1.25, 1.25)
        ax.set_aspect('equal')
        canvas.draw()

    def _render_quality(self):
        labels = self.context.get_individual_labels()
        data = pd.DataFrame(self.results['cos2'], columns=['PC1', 'PC2'], index=labels).round(4)
        self._create_text_card(self.content_container, "QUALITY OF REPRESENTATION (COS²)", "✨", data.to_string(), 10).pack(fill="both", expand=True)

    def _render_contrib(self):
        labels = self.context.get_individual_labels()
        data = pd.DataFrame(self.results['contrib'], columns=['PC1', 'PC2'], index=labels).round(2)
        self._create_text_card(self.content_container, "CONTRIBUTIONS (%)", "📈", data.to_string(), 10).pack(fill="both", expand=True)
