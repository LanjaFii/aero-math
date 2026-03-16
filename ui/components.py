import customtkinter as ctk
import math
import random

class FuelGauge(ctk.CTkCanvas):
    def __init__(self, master, **kwargs):
        super().__init__(master, width=150, height=110, bg="#1a1a2e", highlightthickness=0, **kwargs)
        self.last_percent = 100
        
    def update_gauge(self, percent):
        if abs(percent - self.last_percent) < 0.5 and percent != 100:
            return
            
        self.last_percent = percent
        self.delete("all")
        
        # Demi-cercle de fond
        self.create_arc(15, 20, 135, 140, start=0, extent=180, 
                       outline="#2a2a4a", width=12, style="arc")
        
        # Jauge de carburant
        color = "#4ecdc4" if percent > 40 else ("#ffe66d" if percent > 15 else "#ff6b6b")
        self.create_arc(15, 20, 135, 140, start=180, extent=-1.8*percent, 
                       outline=color, width=12, style="arc")
        
        # Aiguille
        angle = math.radians(180 - (percent * 1.8))
        x = 75 + 45 * math.cos(angle)
        y = 80 - 45 * math.sin(angle)
        self.create_line(75, 80, x, y, fill="#ecf0f1", width=4, capstyle="round")
        self.create_oval(70, 75, 80, 85, fill="#bdc3c7", outline="")
        
        # Texte
        self.create_text(75, 55, text=f"{int(percent)}%", fill="white", 
                        font=("Consolas", 14, "bold"))
        self.create_text(75, 95, text="FUEL", fill="#a5d8ff", 
                        font=("Consolas", 10, "bold"))

class SpeedGauge(ctk.CTkCanvas):
    def __init__(self, master, max_speed=400, **kwargs):
        super().__init__(master, width=150, height=110, bg="#1a1a2e", highlightthickness=0, **kwargs)
        self.max_speed = max_speed
        self.last_speed = 0
        
    def update_gauge(self, speed):
        if abs(speed - self.last_speed) < 1:
            return
            
        self.last_speed = speed
        self.delete("all")
        
        # Demi-cercle de fond
        self.create_arc(15, 20, 135, 140, start=0, extent=180, 
                       outline="#2a2a4a", width=12, style="arc")
        
        # Jauge de vitesse
        percent = min(100, max(0, (speed / self.max_speed) * 100))
        self.create_arc(15, 20, 135, 140, start=180, extent=-1.8*percent, 
                       outline="#4ecdc4", width=12, style="arc")
        
        # Aiguille
        angle = math.radians(180 - (percent * 1.8))
        x = 75 + 45 * math.cos(angle)
        y = 80 - 45 * math.sin(angle)
        self.create_line(75, 80, x, y, fill="#ecf0f1", width=4, capstyle="round")
        self.create_oval(70, 75, 80, 85, fill="#bdc3c7", outline="")
        
        # Texte
        speed_text = f"{int(speed)}"
        self.create_text(75, 55, text=speed_text, fill="white", 
                        font=("Consolas", 14, "bold"))
        self.create_text(75, 95, text="AIRSPEED", fill="#a5d8ff", 
                        font=("Consolas", 10, "bold"))

class FlightWorld(ctk.CTkCanvas):
    def __init__(self, master, **kwargs):
        super().__init__(master, height=250, bg="#0a0a1a", highlightthickness=0, **kwargs)
        self.paris_buildings = self._generate_city(True)
        self.ny_buildings = self._generate_city(False)
        self.time_of_day = 12
        self.crashed = False
        self.x_plane = 100
        self.crash_particles = []
        
        # Couleurs pour le ciel
        self.sky_colors = {
            0: "#0a0a1a",    # Nuit
            6: "#4a2c4a",    # Aube
            12: "#7ec8e0",   # Midi
            18: "#b86f5a",   # Crépuscule
            24: "#0a0a1a"    # Nuit
        }

    def _generate_city(self, is_left):
        """Génère des buildings avec superposition"""
        buildings = []
        base_x = 30 if is_left else 1100
        
        # Créer plusieurs rangées pour la profondeur
        for row in range(3):  # 3 rangées de buildings
            for i in range(8):
                x = base_x + i * 25 + row * 10
                # Plus on est loin (row élevé), plus le building est petit
                height = random.randint(30, 60) - row * 10
                width = random.randint(15, 25) - row * 3
                
                if height > 10 and width > 8:
                    colors = ["#2c3e50", "#34495e", "#1a2634", "#2a3b4c", "#3498db", "#2980b9"]
                    main_color = random.choice(colors)
                    
                    buildings.append({
                        'x': x,
                        'height': height,
                        'width': width,
                        'color': main_color,
                        'row': row,  # Pour la superposition
                        'windows': self._generate_windows(height, width)
                    })
        return buildings

    def _generate_windows(self, height, width):
        windows = []
        num_floors = max(1, height // 10)
        num_windows_per_floor = max(1, width // 6)
        
        for floor in range(num_floors):
            for w in range(num_windows_per_floor):
                wx = 3 + w * 5
                wy = 3 + floor * 8
                windows.append((wx, wy))
        return windows

    def set_time_of_day(self, time):
        self.time_of_day = time
        self._update_sky_color()

    def set_crash_state(self, crashed):
        self.crashed = crashed
        if crashed:
            # Générer des particules d'explosion
            self.crash_particles = []
            for _ in range(12):
                self.crash_particles.append({
                    'x': self.x_plane,
                    'y': self.winfo_height() - 60,
                    'vx': random.uniform(-5, 5),
                    'vy': random.uniform(-10, -2),
                    'life': 1.0
                })

    def _get_sky_color(self):
        times = sorted(self.sky_colors.keys())
        
        if self.time_of_day <= times[0] or self.time_of_day >= times[-1]:
            return self.sky_colors[times[0]]
        
        for i in range(len(times)-1):
            if times[i] <= self.time_of_day <= times[i+1]:
                t1, t2 = times[i], times[i+1]
                c1 = self._hex_to_rgb(self.sky_colors[t1])
                c2 = self._hex_to_rgb(self.sky_colors[t2])
                
                ratio = (self.time_of_day - t1) / (t2 - t1)
                r = int(c1[0] + (c2[0] - c1[0]) * ratio)
                g = int(c1[1] + (c2[1] - c1[1]) * ratio)
                b = int(c1[2] + (c2[2] - c1[2]) * ratio)
                
                return f"#{r:02x}{g:02x}{b:02x}"
        
        return self.sky_colors[12]

    def _hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def _update_sky_color(self):
        self.configure(bg=self._get_sky_color())

    def draw_world(self, progress, alt_ratio, crashed=False, x_plane=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 100:
            w = 1000
        
        ground_y = h - 30
        self.x_plane = x_plane if x_plane else 100 + (progress * (w-200))
        plane_y = ground_y - (alt_ratio * (h-80)) - 20
        
        self.delete("all")
        
        # Ciel
        sky_color = self._get_sky_color()
        self.configure(bg=sky_color)
        
        # Soleil ou lune
        self._draw_celestial_body(w, h)
        
        # Sol
        self.create_rectangle(0, ground_y-5, w, h, fill="#2d5a27", outline="")
        self.create_line(20, ground_y, w-20, ground_y, fill="#ecf0f1", width=3)
        self.create_text(80, ground_y + 10, text="PARIS", fill="#a5d8ff", font=("Consolas", 10, "bold"))
        self.create_text(w-80, ground_y + 10, text="NEW YORK", fill="#a5d8ff", font=("Consolas", 10, "bold"))
        
        # Trier les buildings par rangée (les plus loin d'abord)
        all_buildings = []
        for b in self.paris_buildings:
            if b['x'] < w/2:
                all_buildings.append((b, 'paris'))
        for b in self.ny_buildings:
            real_x = w - (1200 - b['x'])
            if real_x > w/2:
                b_copy = b.copy()
                b_copy['x'] = real_x
                all_buildings.append((b_copy, 'ny'))
        
        # Trier par rangée pour la superposition
        all_buildings.sort(key=lambda x: x[0]['row'])
        
        # Dessiner les buildings
        for building, _ in all_buildings:
            self._draw_building(building['x'], ground_y, building['height'], 
                              building['width'], building['color'], building['windows'])
        
        # Avion ou crash
        if crashed or self.crashed:
            self._draw_crash(plane_x=self.x_plane, plane_y=plane_y, ground_y=ground_y)
        else:
            self._draw_plane(self.x_plane, plane_y)
            
            # Traînée de l'avion
            if plane_y < ground_y - 50:
                self.create_line(self.x_plane-25, plane_y, self.x_plane-45, plane_y-5, 
                               fill="#ecf0f1", width=2, dash=(3,3))

    def _draw_celestial_body(self, w, h):
        if 6 <= self.time_of_day <= 18:
            # Soleil
            x = 50 + (w - 100) * (self.time_of_day - 6) / 12
            y = 40 + 15 * math.sin((self.time_of_day - 12) * math.pi / 12)
            
            self.create_oval(x-15, y-15, x+15, y+15, fill="#ffe66d", outline="")
            for i in range(8):
                angle = i * math.pi / 4
                x2 = x + 25 * math.cos(angle)
                y2 = y + 25 * math.sin(angle)
                self.create_line(x, y, x2, y2, fill="#ffe66d", width=2)
        else:
            # Lune
            if self.time_of_day > 18:
                x = 50 + (w - 100) * (self.time_of_day - 18) / 6
            else:
                x = 50 + (w - 100) * (self.time_of_day + 6) / 6
            y = 40
            
            self.create_oval(x-10, y-10, x+10, y+10, fill="#ecf0f1", outline="#bdc3c7")
            
            if self.time_of_day < 6 or self.time_of_day > 19:
                for _ in range(15):
                    star_x = random.randint(20, w-20)
                    star_y = random.randint(20, h//3)
                    self.create_oval(star_x, star_y, star_x+2, star_y+2, fill="white", outline="")

    def _draw_building(self, x, ground_y, height, width, color, windows):
        # Corps
        self.create_rectangle(x, ground_y-height, x+width, ground_y, 
                            fill=color, outline="#1a1a2e", width=1)
        
        # Fenêtres
        for wx, wy in windows:
            win_x = x + wx
            win_y = ground_y - height + wy
            
            if self.time_of_day < 6 or self.time_of_day > 18:
                win_color = "#ffe66d"
            else:
                win_color = "#2a2a4a"
            
            if win_y < ground_y - 2:
                self.create_rectangle(win_x, win_y, win_x+4, win_y+4, 
                                    fill=win_color, outline="")

    def _draw_plane(self, x, y):
        """Dessin simple de l'avion comme demandé"""
        # Corps de l'avion
        self.create_polygon(x-20, y, x+10, y-5, x+20, y, x+10, y+5, 
                          fill="white", outline="#bdc3c7", width=2)
        
        # Aile/Queue
        self.create_polygon(x-5, y, x-15, y-15, x, y, 
                          fill="#bdc3c7", outline="#95a5a6", width=1)

    def _draw_crash(self, plane_x, plane_y, ground_y):
        """Animation de crash améliorée"""
        # Avion qui tombe
        if plane_y < ground_y - 10:
            # Avion en piqué
            self.create_polygon(plane_x-20, plane_y+5, plane_x+10, plane_y, 
                              plane_x+20, plane_y+5, plane_x+10, plane_y+10, 
                              fill="#ff6b6b", outline="#c1121f", width=2)
            self.create_polygon(plane_x-5, plane_y+5, plane_x-15, plane_y+20, 
                              plane_x, plane_y+5, fill="#ff6b6b", outline="")
            
            # Traînée de fumée
            for i in range(3):
                self.create_oval(plane_x-30-i*10, plane_y+10+i*5, 
                               plane_x-20-i*5, plane_y+20+i*10, 
                               fill="#7f8c8d", outline="")
        
        # Explosion au sol
        explosion_x = plane_x
        explosion_y = ground_y - 10
        
        # Cercle d'explosion
        self.create_oval(explosion_x-40, explosion_y-40, explosion_x+40, explosion_y+40, 
                       fill="#ff6b6b", outline="")
        self.create_oval(explosion_x-25, explosion_y-25, explosion_x+25, explosion_y+25, 
                       fill="#ffe66d", outline="")
        self.create_oval(explosion_x-10, explosion_y-10, explosion_x+10, explosion_y+10, 
                       fill="#ff9f1c", outline="")
        
        # Particules
        for i in range(8):
            angle = i * math.pi / 4
            dx = 30 * math.cos(angle)
            dy = 30 * math.sin(angle)
            self.create_line(explosion_x, explosion_y, explosion_x+dx, explosion_y+dy, 
                           fill="#ff6b6b", width=3)
        
        # Fumée
        for i in range(4):
            self.create_oval(explosion_x-20+i*5, explosion_y-50-i*8, 
                           explosion_x+20-i*5, explosion_y-30-i*8, 
                           fill="#7f8c8d", outline="")
        
        # Texte CRASH
        self.create_text(explosion_x, explosion_y-70, text="💥 CRASH 💥", 
                       fill="#ff6b6b", font=("Arial", 20, "bold"))