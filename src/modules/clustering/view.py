"""
Clustering Module View - Professional Edition
Modern dark theme with premium styling.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA

from src.ui.theme import Theme
from src.ui.components import StyledCard, PremiumButton, ModernSlider
from src.ui.charts import create_embedded_chart, setup_chart_style
from src.modules.clustering.engine import ClusteringEngine
from src.core.context import AppContext

class ClusteringView(tk.Toplevel):
    def __init__(self, parent, context: AppContext):
        super().__init__(parent)
        self.context = context
        self.title("AI ANALYTICS • CLUSTERING - Machine Learning Forecast")
        self.state("zoomed")
        self.configure(bg=Theme.BG_DARK)
        self.bind('<Escape>', lambda e: self.destroy())
        
        self.engine = ClusteringEngine(self.context.scaled_data)
        setup_chart_style()
        self._build_ui()
        self._run_analysis()

    def _build_ui(self):
        # Premium Header with gradient
        self.header = tk.Frame(self, bg=Theme.BG_MEDIUM, height=80)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        
        # Top accent bar
        accent_bar = tk.Frame(self.header, height=4)
        accent_bar.pack(fill="x", side="top")
        for color in ["#06b6d4", "#22c55e", "#10b981"]:
            tk.Frame(accent_bar, bg=color).pack(side="left", fill="both", expand=True)
        
        self.header_content = tk.Frame(self.header, bg=Theme.BG_MEDIUM)
        self.header_content.pack(expand=True, fill="both", padx=30)
        
        # Icon and title
        title_frame = tk.Frame(self.header_content, bg=Theme.BG_MEDIUM)
        title_frame.pack(side="left", fill="y")
        
        tk.Label(title_frame, text="🤖", font=(Theme.FONT_FAMILY, 28),
                fg="#06b6d4", bg=Theme.BG_MEDIUM).pack(side="left", padx=(0, 15))
        
        self.title_label = tk.Label(title_frame, text="AI Clustering", 
                font=(Theme.FONT_FAMILY, 24, "bold"),
                fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM)
        self.title_label.pack(side="left")
        
        tk.Label(title_frame, text="  •  Machine Learning & Forecasting", 
                font=(Theme.FONT_FAMILY, 12),
                fg=Theme.TEXT_MUTED, bg=Theme.BG_MEDIUM).pack(side="left", padx=(10, 0))

        # Content Area
        self.content_container = tk.Frame(self, bg=Theme.BG_DARK)
        self.content_container.pack(fill="both", expand=True, padx=30, pady=25)

        self._render_dashboard()

    def _run_analysis(self):
        try:
            self.results = self.engine.run_clustering_flow()
        except Exception as e:
            messagebox.showerror("ML Error", str(e))

    def _render_dashboard(self):
        for widget in self.content_container.winfo_children():
            widget.destroy()
        
        for widget in self.header_content.winfo_children():
            if getattr(widget, 'is_back_btn', False): widget.destroy()

        # Dashboard container
        dashboard_outer = tk.Frame(self.content_container, bg=Theme.BG_GLASS)
        dashboard_outer.pack(expand=True, fill="both")
        
        dashboard = tk.Frame(dashboard_outer, bg=Theme.BG_GLASS)
        dashboard.pack(expand=True, pady=40)
        
        tk.Label(dashboard, text="🎯 SELECT ANALYSIS TYPE", 
                font=(Theme.FONT_FAMILY, 16, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(0, 30))

        btn_grid = tk.Frame(dashboard, bg=Theme.BG_GLASS)
        btn_grid.pack()

        menu_items = [
            ("🎨 Cluster Visualization", "Interactive PCA View", "viz", "#06b6d4", "#0891b2"),
            ("📊 Cluster Distribution", "Pie Chart Analysis", "dist", "#22c55e", "#16a34a"),
            ("🚀 AI Performance", "Model Metrics", "perf", "#8b5cf6", "#7c3aed"),
            ("🔮 Predict Individual", "New Data Prediction", "pred", "#f59e0b", "#d97706")
        ]

        for i, (text, subtitle, view_id, color, hover) in enumerate(menu_items):
            r, c = divmod(i, 2)
            
            btn_container = tk.Frame(btn_grid, bg=Theme.BG_GLASS)
            btn_container.grid(row=r*2, column=c, rowspan=2, padx=15, pady=15)
            
            btn = PremiumButton(btn_container, text=text, 
                                command=lambda v=view_id: self._switch_view(v),
                                bg_color=color, hover_color=hover, width=280, height=85,
                                font_size=13)
            btn.pack()
            
            tk.Label(btn_container, text=subtitle, font=(Theme.FONT_FAMILY, 9),
                    fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS).pack(pady=(5, 0))

    def _switch_view(self, view_id):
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

        views = {"viz": self._render_viz, "dist": self._render_dist, 
                 "perf": self._render_perf, "pred": self._render_pred}
        if view_id in views:
            views[view_id]()

    def _render_viz(self):
        card = StyledCard(self.content_container, "Cluster Visualization (PCA)", "🎨")
        card.pack(fill="both", expand=True)

        controls = tk.Frame(card.content, bg=Theme.BG_GLASS)
        controls.pack(fill="x", padx=20, pady=(10, 10))

        tk.Label(controls, text="Number of clusters (K):", font=(Theme.FONT_FAMILY, 10, "bold"),
                 bg=Theme.BG_GLASS, fg=Theme.TEXT_WHITE).pack(side="left", padx=(0, 10))

        self.cluster_slider = ModernSlider(controls, min_val=2, max_val=10, 
                                          initial_val=self.results.get('n_clusters', 4),
                                          callback=self._on_slider_change)
        self.cluster_slider.pack(side="left", fill="x", expand=True)

        self.viz_fig, self.viz_ax, self.viz_canvas = create_embedded_chart(card.content)
        self._update_viz_chart()

    def _on_slider_change(self, val):
        try:
            k = int(val)
            self.results = self.engine.run_clustering_flow(n_clusters=k)
            self._update_viz_chart()
        except Exception as e:
            print(f"Slider update error: {e}")

    def _update_viz_chart(self):
        self.viz_ax.clear()
        r = self.results
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(self.context.scaled_data)
        
        colors = ['#22c55e', '#06b6d4', '#f59e0b', '#f43f5e', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316', '#84cc16', '#a855f7']
        k_colors = colors[:r['n_clusters']]
        
        self.viz_ax.scatter(X_pca[:, 0], X_pca[:, 1], c=[k_colors[c] for c in r['labels']], s=70, edgecolor='white', alpha=0.8)
        
        labels = self.context.get_individual_labels()
        for i, txt in enumerate(labels):
            self.viz_ax.annotate(txt, (X_pca[i, 0], X_pca[i, 1]), fontsize=7, alpha=0.8, 
                                color=Theme.TEXT_WHITE, xytext=(4, 4), textcoords='offset points')

        for i, color in enumerate(k_colors):
            self.viz_ax.scatter([],[], c=color, label=f"Cluster {i}")
        
        self.viz_ax.legend(loc='upper right', fontsize=8)
        self.viz_ax.set_title(f"Clustering with K={r['n_clusters']}", fontsize=10, fontweight='bold', color=Theme.TEXT_WHITE)
        self.viz_canvas.draw()

    def _render_dist(self):
        card = StyledCard(self.content_container, "Cluster Distribution", "📊")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        dist = self.results['distribution']
        colors = ['#22c55e', '#06b6d4', '#f59e0b', '#f43f5e', '#8b5cf6', '#ec4899'][:len(dist)]
        ax.pie(dist, labels=[f'Cluster {i}' for i in dist.index], autopct='%1.1f%%', colors=colors, 
               startangle=90, wedgeprops={'edgecolor': Theme.BG_DARK}, textprops={'color': Theme.TEXT_WHITE})
        canvas.draw()

    def _render_perf(self):
        card = StyledCard(self.content_container, "Model Performance", "📈")
        card.pack(fill="both", expand=True)
        txt = tk.Text(card.content, bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE, 
                     font=(Theme.FONT_MONO, 10), relief="flat", padx=15, pady=10)
        txt.insert("1.0", f"Accuracy: {self.results['accuracy']*100:.2f}%\n\nREPORT:\n{self.results['report']}")
        txt.config(state="disabled")
        txt.pack(fill="both", expand=True)

    def _render_pred(self):
        card = StyledCard(self.content_container, "Predict New Individual", "🔮")
        card.pack(fill="both", expand=True)
        
        canvas = tk.Canvas(card.content, bg=Theme.BG_GLASS, highlightthickness=0)
        sb = tk.Scrollbar(card.content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        wrapper = tk.Frame(canvas, bg=Theme.BG_GLASS)
        window_id = canvas.create_window((0,0), window=wrapper, anchor="n")
        
        def _on_canvas_configure(event):
            width = min(event.width - 40, 600)
            canvas.itemconfig(window_id, width=width)
            canvas.coords(window_id, event.width // 2, 20)
            canvas.configure(scrollregion=canvas.bbox("all"))

        canvas.bind("<Configure>", _on_canvas_configure)

        form = tk.Frame(wrapper, bg=Theme.BG_GLASS)
        form.pack(fill="x", padx=20, pady=20)

        self.entries = {}
        for feat in self.context.features:
            f = tk.Frame(form, bg=Theme.BG_GLASS)
            f.pack(fill="x", pady=5)
            tk.Label(f, text=feat, width=25, anchor="w", font=(Theme.FONT_FAMILY, 10, "bold"), 
                    bg=Theme.BG_GLASS, fg=Theme.TEXT_WHITE).pack(side="left")
            e = tk.Entry(f, font=(Theme.FONT_FAMILY, 10), relief="flat", bd=0,
                        bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE, insertbackground=Theme.PRIMARY)
            e.pack(side="left", fill="x", expand=True, ipady=8, ipadx=8)
            self.entries[feat] = e

        btn_frame = tk.Frame(form, bg=Theme.BG_GLASS)
        btn_frame.pack(fill="x", pady=25)

        predict_btn = PremiumButton(btn_frame, text="🚀  Predict Cluster", command=self._on_predict,
                  bg_color="#22c55e", hover_color="#16a34a", height=50, font_size=12)
        predict_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

        clear_btn = PremiumButton(btn_frame, text="🧹", command=self._clear_pred,
                  bg_color="#475569", hover_color="#64748b", width=60, height=50, font_size=12)
        clear_btn.pack(side="left")

        self.res_card = tk.Frame(form, bg=Theme.BG_GLASS, highlightthickness=0)
        self.res_card.pack(fill="x", pady=(0, 20))
        
        self.res_inner = tk.Frame(self.res_card, bg=Theme.BG_GLASS, padx=20, pady=15)
        self.res_inner.pack(fill="x")
        
        self.res_icon = tk.Label(self.res_inner, text="", font=(Theme.FONT_FAMILY, 24), bg=Theme.BG_GLASS)
        self.res_icon.pack(side="left", padx=(0, 15))
        
        self.res_text = tk.Label(self.res_inner, text="", font=(Theme.FONT_FAMILY, 11), 
                                bg=Theme.BG_GLASS, fg=Theme.TEXT_WHITE, justify="left", anchor="w")
        self.res_text.pack(side="left", fill="x")

    def _clear_pred(self):
        for e in self.entries.values():
            e.delete(0, tk.END)
        self.res_inner.config(bg=Theme.BG_GLASS)
        self.res_icon.config(text="", bg=Theme.BG_GLASS)
        self.res_text.config(text="", bg=Theme.BG_GLASS)

    def _on_predict(self):
        try:
            vals = [float(self.entries[f].get()) for f in self.context.features]
            pred = self.engine.predict(vals)
            
            colors = ['#22c55e', '#06b6d4', '#f59e0b', '#f43f5e', '#8b5cf6', '#ec4899']
            cluster_color = colors[pred % len(colors)]
            
            self.res_inner.config(bg=cluster_color)
            self.res_icon.config(text="🏷️", bg=cluster_color, fg="white")
            self.res_text.config(text=f"PREDICTION COMPLETED\nThis individual belongs to: Cluster {pred}", 
                                bg=cluster_color, fg="white", font=(Theme.FONT_FAMILY, 10, "bold"))
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for all fields.")
