import os
import sys
import time
import random
import threading
import queue
import psutil

import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Configure CustomTkinter appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TelemetryWorker(threading.Thread):
    def __init__(self, data_queue):
        super().__init__()
        self.data_queue = data_queue
        self.daemon = True
        self.running = True

    def run(self):
        base_cost = 1420.50
        while self.running:
            # Gather real system metrics or simulate cluster state
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory().percent
            
            # Simulate enterprise cluster variations
            nodes_active = random.choice([64, 65, 66, 68])
            requests_sec = random.randint(12400, 18900)
            error_rate = round(random.uniform(0.01, 0.15), 3)
            
            # Cost calculation simulation
            burn_rate = round(base_cost + (cpu * 2.1) + (mem * 1.5), 2)
            
            metric_packet = {
                "timestamp": time.strftime("%H:%M:%S"),
                "cpu": cpu,
                "memory": mem,
                "nodes": nodes_active,
                "requests": requests_sec,
                "errors": error_rate,
                "burn_rate": burn_rate
            }
            
            self.data_queue.put(metric_packet)
            time.sleep(1.0)

    def stop(self):
        self.running = False

class QuantumPulseApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("QuantumPulse Enterprise Telemetry & Infrastructure Cost Analytics")
        self.geometry("1400x850")
        self.minsize(1200, 750)

        # Data storage for charts
        self.max_points = 20
        self.timestamps = []
        self.cpu_data = []
        self.mem_data = []
        self.cost_data = []

        # Queue for thread-safe telemetry updates
        self.telemetry_queue = queue.Queue()
        self.worker = TelemetryWorker(self.telemetry_queue)
        self.is_paused = False

        # Build UI layout
        self._setup_grid()
        self._build_sidebar()
        self._build_header()
        self._build_metrics_grid()
        self._build_charts()

        # Start worker thread and UI loop
        self.worker.start()
        self.after(200, self._process_queue)

    def _setup_grid(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

    def _build_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=("#1a1a1a", "#111111"))
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="QUANTUMPULSE", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 10))

        self.sub_logo = ctk.CTkLabel(self.sidebar_frame, text="Enterprise Telemetry", font=ctk.CTkFont(size=12), text_color="gray"
        )
        self.sub_logo.grid(row=1, column=0, padx=20, pady=(0, 30))

        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text="Live Dashboard", fg_color="#1f538d")
        self.btn_dashboard.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        self.btn_cost = ctk.CTkButton(self.sidebar_frame, text="Cost Analytics", fg_color="transparent", hover_color=("#333333", "#222222"))
        self.btn_cost.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.btn_clusters = ctk.CTkButton(self.sidebar_frame, text="Cluster Nodes", fg_color="transparent", hover_color=("#333333", "#222222"))
        self.btn_clusters.grid(row=4, column=0, padx=20, pady=10, sticky="ew")

        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="System Settings", fg_color="transparent", hover_color=("#333333", "#222222"))
        self.btn_settings.grid(row=5, column=0, padx=20, pady=10, sticky="ew")

        # Status indicator inside sidebar footer
        self.status_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.status_frame.grid(row=7, column=0, padx=20, pady=20, sticky="sew")

        self.status_dot = ctk.CTkLabel(self.status_frame, text="●", text_color="#2ecc71", font=ctk.CTkFont(size=16))
        self.status_dot.pack(side="left", padx=(0, 5))

        self.status_text = ctk.CTkLabel(self.status_frame, text="Cluster Healthy", font=ctk.CTkFont(size=12, weight="bold"), text_color="#2ecc71")
        self.status_text.pack(side="left")

    def _build_header(self):
        self.header_frame = ctk.CTkFrame(self, height=70, corner_radius=0, fg_color=("#242424", "#181818"))
        self.header_frame.grid(row=0, column=1, sticky="nsew")
        self.header_frame.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(self.header_frame, text="Infrastructure & Cost Command Center", font=ctk.CTkFont(size=18, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=30, pady=20, sticky="w")

        # Action controls in header
        self.pause_btn = ctk.CTkButton(self.header_frame, text="Pause Stream", width=110, command=self._toggle_pause, fg_color="#d35400", hover_color="#e67e22")
        self.pause_btn.grid(row=0, column=1, padx=10, pady=20)

        self.export_btn = ctk.CTkButton(self.header_frame, text="Export Report", width=110, command=self._export_report, fg_color="#27ae60", hover_color="#2ecc71")
        self.export_btn.grid(row=0, column=2, padx=20, pady=20)

    def _build_metrics_grid(self):
        self.metrics_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.metrics_frame.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        self.metrics_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.metrics_frame.grid_rowconfigure(1, weight=1)

        # Metric Card 1: Burn Rate
        self.card_cost = self._create_metric_card(self.metrics_frame, 0, "Cloud Burn Rate", "$1,420.50/hr", "+4.2% vs baseline", "#e74c3c")
        # Metric Card 2: Active Nodes
        self.card_nodes = self._create_metric_card(self.metrics_frame, 1, "Active Kubernetes Nodes", "64 Clusters", "100% Operational", "#3498db")
        # Metric Card 3: Request Throughput
        self.card_req = self._create_metric_card(self.metrics_frame, 2, "Edge Requests / Sec", "14,820 req/s", "Optimal Load", "#2ecc71")
        # Metric Card 4: Error Rate
        self.card_err = self._create_metric_card(self.metrics_frame, 3, "API Error Rate", "0.04%", "Within SLA (<0.1%)", "#f1c40f")

    def _create_metric_card(self, parent, col, title, value, subtitle, accent_color):
        card = ctk.CTkFrame(parent, fg_color=("#2b2b2b", "#212121"), corner_radius=10)
        card.grid(row=0, column=col, padx=10, pady=(0, 15), sticky="nsew")

        # Accent line
        accent = ctk.CTkFrame(card, height=4, fg_color=accent_color, corner_radius=2)
        accent.pack(fill="x", padx=0, pady=(0, 10))

        lbl_title = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12, weight="bold"), text_color="gray")
        lbl_title.pack(anchor="w", padx=15, pady=(0, 5))

        val_var = ctk.StringVar(value=value)
        lbl_val = ctk.CTkLabel(card, textvariable=val_var, font=ctk.CTkFont(size=22, weight="bold"))
        lbl_val.pack(anchor="w", padx=15, pady=(0, 5))

        sub_var = ctk.StringVar(value=subtitle)
        lbl_sub = ctk.CTkLabel(card, textvariable=sub_var, font=ctk.CTkFont(size=11), text_color=accent_color)
        lbl_sub.pack(anchor="w", padx=15, pady=(0, 15))

        card.value_var = val_var
        card.sub_var = sub_var
        return card

    def _build_charts(self):
        self.charts_frame = ctk.CTkFrame(self.metrics_frame, fg_color="transparent")
        self.charts_frame.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(10, 0))
        self.charts_frame.grid_columnconfigure((0, 1), weight=1)
        self.charts_frame.grid_rowconfigure(0, weight=1)

        # Matplotlib Dark Theme configuration
        plt.style.use('dark_background')
        
        # Chart 1: Cluster Resource Utilization (CPU & Mem)
        self.fig1, self.ax1 = plt.subplots(figsize=(6, 3.5), dpi=100)
        self.fig1.patch.set_facecolor('#212121')
        self.ax1.set_facecolor('#1a1a1a')
        
        self.ax1.set_title("Cluster Compute Utilization (%)", fontsize=11, color="white", pad=10)
        self.ax1.tick_params(colors='gray', labelsize=9)
        self.ax1.grid(True, color='#333333', linestyle='--', alpha=0.5)
        for spine in self.ax1.spines.values():
            spine.set_color('#333333')

        self.canvas1 = FigureCanvasTkAgg(self.fig1, master=self.charts_frame)
        self.canvas1.get_tk_widget().grid(row=0, column=0, padx=(0, 10), sticky="nsew")

        # Chart 2: Cost Burn Rate
        self.fig2, self.ax2 = plt.subplots(figsize=(6, 3.5), dpi=100)
        self.fig2.patch.set_facecolor('#212121')
        self.ax2.set_facecolor('#1a1a1a')
        
        self.ax2.set_title("Infrastructure Cost Burn Rate ($/hr)", fontsize=11, color="white", pad=10)
        self.ax2.tick_params(colors='gray', labelsize=9)
        self.ax2.grid(True, color='#333333', linestyle='--', alpha=0.5)
        for spine in self.ax2.spines.values():
            spine.set_color('#333333')

        self.canvas2 = FigureCanvasTkAgg(self.fig2, master=self.charts_frame)
        self.canvas2.get_tk_widget().grid(row=0, column=1, padx=(10, 0), sticky="nsew")

        self.fig1.tight_layout()
        self.fig2.tight_layout()

    def _toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.configure(text="Resume Stream", fg_color="#27ae60", hover_color="#2ecc71")
            self.status_dot.configure(text_color="#f39c12")
            self.status_text.configure(text="Stream Paused", text_color="#f39c12")
        else:
            self.pause_btn.configure(text="Pause Stream", fg_color="#d35400", hover_color="#e67e22")
            self.status_dot.configure(text_color="#2ecc71")
            self.status_text.configure(text="Cluster Healthy", text_color="#2ecc71")

    def _export_report(self):
        # Visual notification banner or simulation popup via terminal / label status
        self.title_label.configure(text="Infrastructure & Cost Command Center — Report Exported Successfully!")
        self.after(3000, lambda: self.title_label.configure(text="Infrastructure & Cost Command Center"))

    def _process_queue(self):
        try:
            while True:
                packet = self.telemetry_queue.get_nowait()
                if not self.is_paused:
                    self._update_dashboard(packet)
        except queue.Empty:
            pass
        self.after(200, self._process_queue)

    def _update_dashboard(self, packet):
        # Update Metric Card Labels
        self.card_cost.value_var.set(f"${packet['burn_rate']:,.2f}/hr")
        self.card_nodes.value_var.set(f"{packet['nodes']} Clusters")
        self.card_req.value_var.set(f"{packet['requests']:,} req/s")
        self.card_err.value_var.set(f"{packet['errors']:.2f}%")

        # Append chart data
        self.timestamps.append(packet["timestamp"])
        self.cpu_data.append(packet["cpu"])
        self.mem_data.append(packet["memory"])
        self.cost_data.append(packet["burn_rate"])

        if len(self.timestamps) > self.max_points:
            self.timestamps.pop(0)
            self.cpu_data.pop(0)
            self.mem_data.pop(0)
            self.cost_data.pop(0)

        # Refresh Chart 1
        self.ax1.clear()
        self.ax1.set_facecolor('#1a1a1a')
        self.ax1.set_title("Cluster Compute Utilization (%)", fontsize=11, color="white", pad=10)
        self.ax1.tick_params(colors='gray', labelsize=9)
        self.ax1.grid(True, color='#333333', linestyle='--', alpha=0.5)
        for spine in self.ax1.spines.values():
            spine.set_color('#333333')

        self.ax1.plot(self.timestamps, self.cpu_data, label="CPU %", color="#3498db", linewidth=2, marker="o", markersize=3)
        self.ax1.plot(self.timestamps, self.mem_data, label="Memory %", color="#9b59b6", linewidth=2, marker="s", markersize=3)
        self.ax1.legend(loc="upper left", facecolor="#212121", edgecolor="#333333", labelcolor="white", fontsize=8)
        self.ax1.set_ylim(0, 100)
        self.fig1.autofmt_xdate()
        self.canvas1.draw()

        # Refresh Chart 2
        self.ax2.clear()
        self.ax2.set_facecolor('#1a1a1a')
        self.ax2.set_title("Infrastructure Cost Burn Rate ($/hr)", fontsize=11, color="white", pad=10)
        self.ax2.tick_params(colors='gray', labelsize=9)
        self.ax2.grid(True, color='#333333', linestyle='--', alpha=0.5)
        for spine in self.ax2.spines.values():
            spine.set_color('#333333')

        self.ax2.plot(self.timestamps, self.cost_data, label="Burn Rate ($)", color="#e74c3c", linewidth=2, marker="^", markersize=4)
        self.ax2.fill_between(self.timestamps, self.cost_data, color="#e74c3c", alpha=0.15)
        self.ax2.legend(loc="upper left", facecolor="#212121", edgecolor="#333333", labelcolor="white", fontsize=8)
        self.fig2.autofmt_xdate()
        self.canvas2.draw()

    def destroy(self):
        self.worker.stop()
        super().destroy()

if __name__ == "__main സമീപ":
    app = QuantumPulseApp()
    app.mainloop()
