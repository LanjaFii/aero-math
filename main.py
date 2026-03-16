import customtkinter as ctk
import math
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from simulation.engine import FlightEngine
from ui.components import FuelGauge, SpeedGauge, FlightWorld
import numpy as np

class AeroApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AeroMath Pro - Flight Management System")
        self.geometry("1300x900")
        ctk.set_appearance_mode("dark")
        
        self.engine = FlightEngine()
        self.sim_active = False
        self.is_falling = False
        self.history = {"t": [], "burn": [], "alt": [], "spd": []}
        self.loop_count = 0
        self.time_of_day = 12  # Heure de départ (12 = midi)
        self.time_speed = 0.5   # Vitesse de transition jour/nuit
        
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar plus moderne
        self.sidebar = ctk.CTkFrame(self, width=280, fg_color="#1a1a2e", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Header avec dégradé
        header = ctk.CTkFrame(self.sidebar, fg_color="#16213e", height=80, corner_radius=0)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="✈️ AEROMATH PRO", 
                    font=("Consolas", 22, "bold"), text_color="#4ecdc4").pack(expand=True)
        ctk.CTkLabel(header, text="Flight Management System", 
                    font=("Consolas", 10), text_color="#a5d8ff").pack()
        
        # Paramètres avec meilleur design
        self.inp_mass = self._add_inp("Fuel (kg)", "18000", "⛽")
        self.inp_dist = self._add_inp("Distance (km)", "2500", "📏")
        self.inp_alt = self._add_inp("Cruise Alt (m)", "11000", "⬆️")
        self.inp_area = self._add_inp("Surface (m²)", "40", "📐")
        self.inp_cd = self._add_inp("Drag Coefficient", "0.022", "🌀")

        # Boutons avec icônes
        self.btn_run = ctk.CTkButton(self.sidebar, text="▶ EXECUTE FLIGHT", 
                                     fg_color="#00b4d8", hover_color="#0077b6",
                                     font=("Consolas", 14, "bold"), height=40,
                                     command=self.start_sim)
        self.btn_run.pack(pady=(20, 5), padx=20, fill="x")
        
        self.btn_reset = ctk.CTkButton(self.sidebar, text="⟲ RESET SYSTEM", 
                                       fg_color="#e63946", hover_color="#c1121f",
                                       font=("Consolas", 14, "bold"), height=40,
                                       command=self.reset_sim)
        self.btn_reset.pack(pady=5, padx=20, fill="x")
        
        # Time of day indicator
        self.time_frame = ctk.CTkFrame(self.sidebar, fg_color="#16213e", height=60)
        self.time_frame.pack(fill="x", padx=20, pady=20)
        self.time_frame.pack_propagate(False)
        
        ctk.CTkLabel(self.time_frame, text="🌓 TIME OF DAY", 
                    font=("Consolas", 11), text_color="#a5d8ff").pack(anchor="w", padx=10, pady=(5,0))
        
        self.time_slider = ctk.CTkSlider(self.time_frame, from_=0, to=24, 
                                        command=self._update_time,
                                        fg_color="#2a2a4a", progress_color="#4ecdc4")
        self.time_slider.pack(fill="x", padx=10, pady=5)
        self.time_slider.set(12)
        
        self.time_label = ctk.CTkLabel(self.time_frame, text="12:00", 
                                       font=("Consolas", 14, "bold"), text_color="#4ecdc4")
        self.time_label.pack()

        self.main_panel = ctk.CTkFrame(self, fg_color="#0a0a1a")
        self.main_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        self.world = FlightWorld(self.main_panel)
        self.world.pack(fill="x", pady=10)
        
        self.hud = ctk.CTkFrame(self.main_panel, fg_color="#1a1a2e", height=140)
        self.hud.pack(fill="x", padx=10)
        
        self.gauge = FuelGauge(self.hud)
        self.gauge.pack(side="left", padx=10, pady=10)
        self.speedometer = SpeedGauge(self.hud)
        self.speedometer.pack(side="left", padx=10, pady=10)
        
        self.info_frame = ctk.CTkFrame(self.hud, fg_color="transparent")
        self.info_frame.pack(side="left", padx=20, expand=True, fill="both")
        
        self.time_label_hud = ctk.CTkLabel(self.info_frame, text="⏱️ TIME: 00:00 / 00:00", 
                                          font=("Consolas", 18, "bold"), text_color="white")
        self.time_label_hud.pack(anchor="w", pady=(15,5))
        
        self.status_label = ctk.CTkLabel(self.info_frame, text="⚡ SYSTEM READY", 
                                        font=("Consolas", 16), text_color="#4ecdc4")
        self.status_label.pack(anchor="w", pady=5)
        
        self.alt_speed_label = ctk.CTkLabel(self.info_frame, text="ALT: 0m | SPD: 0m/s", 
                                           font=("Consolas", 14), text_color="#a5d8ff")
        self.alt_speed_label.pack(anchor="w", pady=5)

        self.fig = Figure(figsize=(10, 3.5), dpi=85, facecolor='#0a0a1a')
        self.ax1 = self.fig.add_subplot(131)
        self.ax2 = self.fig.add_subplot(132)
        self.ax3 = self.fig.add_subplot(133)
        
        colors = ['#ff6b6b', '#4ecdc4', '#ffe66d']
        titles = ['FUEL BURN (kg/min)', 'ALTITUDE (m)', 'SPEED (m/s)']
        
        for ax, color, title in zip([self.ax1, self.ax2, self.ax3], colors, titles):
            ax.set_facecolor('#1a1a2e')
            ax.tick_params(colors='#a5d8ff', labelsize=8)
            ax.set_title(title, color='white', fontsize=10, fontweight='bold')
            ax.grid(True, alpha=0.2, color='#4ecdc4')
            for spine in ax.spines.values():
                spine.set_color('#4ecdc4')

        self.canvas_plot = FigureCanvasTkAgg(self.fig, self.main_panel)
        self.canvas_plot.get_tk_widget().pack(fill="both", expand=True, pady=10)

    def _update_time(self, value):
        """Met à jour l'affichage du temps"""
        hours = int(value)
        minutes = int((value - hours) * 60)
        self.time_label.configure(text=f"{hours:02d}:{minutes:02d}")
        if hasattr(self, 'world'):
            self.world.set_time_of_day(value)

    def _add_inp(self, txt, val, icon=""):
        f = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=8)
        
        label_frame = ctk.CTkFrame(f, fg_color="transparent")
        label_frame.pack(side="left")
        
        ctk.CTkLabel(label_frame, text=f"{icon} {txt}", font=("Consolas", 12), 
                    text_color="#a5d8ff").pack(anchor="w")
        
        e = ctk.CTkEntry(f, width=100, border_width=2, border_color="#4ecdc4",
                        fg_color="#16213e", text_color="white", font=("Consolas", 12))
        e.insert(0, val)
        e.pack(side="right")
        return e

    def format_time(self, seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        return f"{h:02d}:{m:02d}"

    def get_status_info(self, prog, fuel_pct, alt, spd):
        if self.is_falling:
            return "💥 MAYDAY - ENGINE FAILURE", "#ff6b6b"
        if prog >= 0.99:
            return "✅ MISSION COMPLETE", "#4ecdc4"
        if fuel_pct < 15:
            return "⚠️ LOW FUEL ALERT", "#ffe66d"
        if alt > float(self.inp_alt.get()) * 0.9:
            return "🛫 CRUISING", "#4ecdc4"
        if prog < 0.2:
            return "🚀 TAKEOFF", "#a5d8ff"
        if prog > 0.8:
            return "🛬 APPROACH", "#ffe66d"
        return "✈️ FLIGHT STABILIZED", "#4ecdc4"

    def start_sim(self):
        if self.sim_active:
            return
        dist_m = float(self.inp_dist.get()) * 1000
        self.total_time = dist_m / 210
        self.initial_fuel = float(self.inp_mass.get())
        self.current_mass = 50000 + self.initial_fuel
        self.params = [self.total_time, float(self.inp_alt.get()), 
                      float(self.inp_area.get()), float(self.inp_cd.get())]
        self.time_elapsed = 0
        self.history = {"t": [], "burn": [], "alt": [], "spd": []}
        self.sim_active = True
        self.is_falling = False
        self.world.set_crash_state(False)
        self.run_loop()

    def reset_sim(self):
        self.sim_active = False
        self.is_falling = False
        self.status_label.configure(text="⚡ SYSTEM READY", text_color="#4ecdc4")
        self.time_label_hud.configure(text="⏱️ TIME: 00:00 / 00:00")
        self.alt_speed_label.configure(text="ALT: 0m | SPD: 0m/s")
        self.world.draw_world(0, 0, crashed=False)
        self.world.set_crash_state(False)
        self.gauge.update_gauge(100)
        self.speedometer.update_gauge(0)

    def run_loop(self):
        if not self.sim_active:
            return

        # Animation plus fluide avec dt variable
        dt = 60
        self.time_elapsed += dt
        
        # Transition jour/nuit progressive
        self.time_of_day += self.time_speed * dt / 3600
        if self.time_of_day >= 24:
            self.time_of_day -= 24
        self.world.set_time_of_day(self.time_of_day)
        
        prog = min(1.0, self.time_elapsed / self.total_time)
        fuel_rem = self.current_mass - 50000
        fuel_pct = max(0, (fuel_rem / self.initial_fuel) * 100)

        if fuel_rem <= 0 and not self.is_falling:
            self.is_falling = True
            self.v_fall, self.vx_fall = 0, getattr(self, 'current_spd', 200)
            self.world.set_crash_state(True)

        if self.is_falling:
            self.v_fall += 9.81 * dt
            self.vx_fall = max(0, self.vx_fall - 0.5 * dt)
            self.current_spd = math.sqrt(self.v_fall**2 + self.vx_fall**2)
            self.current_alt -= self.v_fall * dt
            
            if self.current_alt <= 0:
                self.world.draw_world(prog, 0, crashed=True, x_plane=self.world.x_plane)
                self.sim_active = False
                return
        else:
            self.current_mass, burn_rate, self.current_alt, self.current_spd = self.engine.rk4_step(
                self.time_elapsed, self.current_mass, dt, self.params
            )

        if prog >= 1.0:
            self.current_alt = 0
            self.current_spd = 0
            self.sim_active = False

        # Mise à jour UI optimisée
        self.world.draw_world(prog, self.current_alt / self.params[1])
        self.gauge.update_gauge(fuel_pct)
        self.speedometer.update_gauge(self.current_spd)
        
        time_str = f"⏱️ TIME: {self.format_time(self.time_elapsed)} / {self.format_time(self.total_time)}"
        self.time_label_hud.configure(text=time_str)
        
        msg, color = self.get_status_info(prog, fuel_pct, self.current_alt, self.current_spd)
        self.status_label.configure(text=msg, text_color=color)
        self.alt_speed_label.configure(text=f"ALT: {int(self.current_alt)}m | SPD: {int(self.current_spd)}m/s")

        # Graphiques optimisés
        self.history["t"].append(self.time_elapsed/3600)
        self.history["burn"].append(burn_rate*60 if not self.is_falling else 0)
        self.history["alt"].append(self.current_alt)
        self.history["spd"].append(self.current_spd)
        
        self.loop_count += 1
        if self.loop_count % 10 == 0 or not self.sim_active:
            self._update_graphs()

        self.after(25, self.run_loop)

    def _update_graphs(self):
        """Met à jour les graphiques avec animation fluide"""
        if not self.history["t"]:
            return
            
        self.ax1.clear()
        self.ax2.clear()
        self.ax3.clear()
        
        self.ax1.plot(self.history["t"], self.history["burn"], '#ff6b6b', linewidth=2)
        self.ax2.plot(self.history["t"], self.history["alt"], '#4ecdc4', linewidth=2)
        self.ax3.plot(self.history["t"], self.history["spd"], '#ffe66d', linewidth=2)
        
        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.set_facecolor('#1a1a2e')
            ax.tick_params(colors='#a5d8ff', labelsize=8)
            ax.grid(True, alpha=0.2, color='#4ecdc4')
            for spine in ax.spines.values():
                spine.set_color('#4ecdc4')
        
        self.ax1.set_title("FUEL BURN (kg/min)", color='white', fontsize=10, fontweight='bold')
        self.ax2.set_title("ALTITUDE (m)", color='white', fontsize=10, fontweight='bold')
        self.ax3.set_title("SPEED (m/s)", color='white', fontsize=10, fontweight='bold')
        
        self.fig.tight_layout()
        self.canvas_plot.draw_idle()

if __name__ == "__main__":
    app = AeroApp()
    app.mainloop()