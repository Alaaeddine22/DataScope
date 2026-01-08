"""
Cybersecurity Module View - Professional Edition
Modern dark theme for anomaly detection.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
from src.ui.theme import Theme
from src.ui.components import StyledCard, PremiumButton
from src.ui.charts import create_embedded_chart, setup_chart_style
from src.modules.cybersecurity.engine import SecurityEngine
from src.core.context import AppContext
from src.data.loaders import load_excel_dataset

class SecurityView(tk.Toplevel):
    def __init__(self, parent, context: AppContext):
        super().__init__(parent)
        self.context = context
        self.title("CYBER-SECURITY - Anomaly Detection")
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
        for color in ["#f59e0b", "#f97316", "#ef4444"]:
            tk.Frame(accent_bar, bg=color).pack(side="left", fill="both", expand=True)
        
        self.header_content = tk.Frame(self.header, bg=Theme.BG_MEDIUM)
        self.header_content.pack(expand=True, fill="both", padx=30)
        
        # Icon and title
        title_frame = tk.Frame(self.header_content, bg=Theme.BG_MEDIUM)
        title_frame.pack(side="left", fill="y")
        
        tk.Label(title_frame, text="🛡️", font=(Theme.FONT_FAMILY, 28),
                fg="#f59e0b", bg=Theme.BG_MEDIUM).pack(side="left", padx=(0, 15))
        
        self.title_label = tk.Label(title_frame, text="Cybersecurity", 
                font=(Theme.FONT_FAMILY, 24, "bold"),
                fg=Theme.TEXT_WHITE, bg=Theme.BG_MEDIUM)
        self.title_label.pack(side="left")
        
        tk.Label(title_frame, text="  •  Anomaly Detection System", 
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

        # Data Import Section
        tk.Label(dashboard, text="📁 IMPORT SECURITY DATA", 
                font=(Theme.FONT_FAMILY, 14, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(0, 10))
        
        tk.Label(dashboard, text="Import security data for analysis",
                 font=(Theme.FONT_FAMILY, 10), bg=Theme.BG_GLASS, fg=Theme.TEXT_MUTED).pack(pady=(0, 15))

        self.load_btn = PremiumButton(dashboard, text="📁 LOAD DATASET", 
                                      command=self._handle_import,
                                      bg_color="#f59e0b", hover_color="#d97706",
                                      width=280, height=60, font_size=13)
        self.load_btn.pack(pady=10)
        
        status_text = f"✅ {len(self.engine.data)} Stations loaded" if hasattr(self, 'engine') else "Status: Waiting for data"
        self.status_label = tk.Label(dashboard, text=status_text, 
                                    font=(Theme.FONT_FAMILY, 10, "bold" if hasattr(self, 'engine') else "normal"),
                                    bg=Theme.BG_GLASS, fg="#22c55e" if hasattr(self, 'engine') else Theme.TEXT_MUTED)
        self.status_label.pack(pady=(5, 30))

        # Analysis Section
        tk.Label(dashboard, text="🔍 SELECT ANALYSIS TYPE", 
                font=(Theme.FONT_FAMILY, 14, "bold"),
                fg=Theme.PRIMARY_LIGHT, bg=Theme.BG_GLASS).pack(pady=(10, 20))

        btn_grid = tk.Frame(dashboard, bg=Theme.BG_GLASS)
        btn_grid.pack()
        
        menu_items = [
            ("🌲 Isolation Forest", "Global Anomalies", "iso", "#f43f5e", "#e11d48"),
            ("📍 LOF Algorithm", "Local Outliers", "lof", "#f97316", "#ea580c"),
            ("⚠️ Risk Profile", "Interpretation", "risk", "#f59e0b", "#d97706"),
            ("🛡️ Security Protocol", "Guidelines", "protocol", "#8b5cf6", "#7c3aed")
        ]

        is_disabled = not hasattr(self, 'res')

        for i, (text, subtitle, view_id, color, hover) in enumerate(menu_items):
            r, c = divmod(i, 2)
            
            btn_container = tk.Frame(btn_grid, bg=Theme.BG_GLASS)
            btn_container.grid(row=r*2, column=c, rowspan=2, padx=15, pady=12)
            
            btn = PremiumButton(btn_container, text=text, 
                                command=lambda v=view_id: self._switch_view(v),
                                bg_color=color, hover_color=hover, width=250, height=75,
                                font_size=12, disabled=is_disabled)
            btn.pack()
            
            tk.Label(btn_container, text=subtitle, font=(Theme.FONT_FAMILY, 9),
                    fg=Theme.TEXT_MUTED, bg=Theme.BG_GLASS).pack(pady=(5, 0))

    def _handle_import(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not file_path: return
        
        try:
            raw_df, _ = load_excel_dataset(file_path)
            self.engine = SecurityEngine(raw_df)
            self.res = self.engine.run_scan()
            self._render_dashboard()
        except Exception as e:
            messagebox.showerror("Import Error", f"Unable to load file: {str(e)}")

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

        views = {"iso": self._render_iso_full, "lof": self._render_lof_full,
                 "risk": self._render_risk_full, "protocol": self._render_protocol_full}
        if view_id in views:
            views[view_id]()

    def _render_iso_full(self):
        card = StyledCard(self.content_container, "Isolation Forest Results", "🌲")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        r = self.res
        colors = ["#f43f5e" if x == -1 else "#06b6d4" for x in r['y_iso']]
        ax.scatter(r['X_pca'][:,0], r['X_pca'][:,1], c=colors, s=80, alpha=0.9, edgecolor='white')
        
        for i, txt in enumerate(r['labels']):
            is_anomaly = r['y_iso'][i] == -1
            ax.annotate(txt, (r['X_pca'][i, 0], r['X_pca'][i, 1]), 
                        color="#f43f5e" if is_anomaly else Theme.TEXT_MUTED, 
                        fontweight='bold' if is_anomaly else 'normal', 
                        fontsize=7, alpha=0.9 if is_anomaly else 0.5)

        ax.set_title(f"Visualizing {r['iso_count']} Detected Global Anomalies", color=Theme.TEXT_WHITE)
        canvas.draw()

    def _render_lof_full(self):
        card = StyledCard(self.content_container, "LOF (Local Outlier Factor) Results", "📍")
        card.pack(fill="both", expand=True)
        fig, ax, canvas = create_embedded_chart(card.content)
        r = self.res
        colors = ["#f59e0b" if x == -1 else "#06b6d4" for x in r['y_lof']]
        ax.scatter(r['X_pca'][:,0], r['X_pca'][:,1], c=colors, s=80, alpha=0.9, edgecolor='white')
        
        for i, txt in enumerate(r['labels']):
            is_outlier = r['y_lof'][i] == -1
            ax.annotate(txt, (r['X_pca'][i, 0], r['X_pca'][i, 1]), 
                        color="#f59e0b" if is_outlier else Theme.TEXT_MUTED, 
                        fontweight='bold' if is_outlier else 'normal', 
                        fontsize=7, alpha=0.9 if is_outlier else 0.5)

        ax.set_title(f"Visualizing {r['lof_count']} Density-based Outliers", color=Theme.TEXT_WHITE)
        canvas.draw()

    def _render_risk_full(self):
        card = StyledCard(self.content_container, "Risk Interpretation & Solutions", "⚠️")
        card.pack(fill="both", expand=True)
        r = self.res
        t = tk.Text(card.content, bg=Theme.BG_CARD, fg=Theme.TEXT_WHITE,
                   font=(Theme.FONT_MONO, 11), relief="flat", padx=25, pady=20)
        content = "🚨 CRITICAL RISK ANALYSIS REPORT\n" + "═"*45 + "\n\n"
        
        if r['high_risk_ids']:
            content += "The following stations present high security risks (Algorithmic Consensus):\n\n"
            for rid in r['high_risk_ids']:
                content += f"  ❌ {rid} -> HIGH PRIORITY INVESTIGATION\n"
        else:
            content += "  ✅ No high-risk anomalies detected by algorithmic consensus.\n"
            
        content += "\n\n🛡️ RECOMMENDED MITIGATION STRATEGIES:\n"
        content += "• Inspect network access logs for stations flagged as anomalies.\n"
        content += "• Update firewall configuration and station-specific security rules.\n"
        content += "• Temporarily isolate suspicious platforms or IoT devices.\n"
        content += "• Execute a complete vulnerability audit on target station networks.\n"
        
        t.insert("1.0", content)
        t.config(state="disabled")
        t.pack(fill="both", expand=True)

    def _render_protocol_full(self):
        card = StyledCard(self.content_container, "Cybersecurity Standard Protocol", "🛡️")
        card.pack(fill="both", expand=True)
        protocol = """
1. 🔍 INVESTIGATION PHASE
   - Cross-reference flagged Station IDs with physical activity logs.
   - Analyze specific indicator spikes (Suspect Attempts, Connection Speed).

2. 🔐 LOCKDOWN PHASE
   - Flagged stations should be isolated from the main production network.
   - Initiate multi-factor authentication for all platform access roles.

3. 📊 MONITORING PHASE
   - Increase LOF sensitivity for real-time traffic monitoring.
   - Compare behavioral drift over 24-hour cycles.

💡 PRO TIP: 
   Always validate the vulnerability score before deploying new station software.
"""
        tk.Label(card.content, text=protocol, font=(Theme.FONT_MONO, 11), 
                 justify="left", bg=Theme.BG_GLASS, fg=Theme.TEXT_WHITE,
                 padx=40, pady=30, anchor="nw").pack(fill="both", expand=True)
