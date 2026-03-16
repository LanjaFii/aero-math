import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class FlightPlotter:
    def __init__(self, master):
        self.figure, self.ax = plt.subplots(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master)
        
    def update_plot(self, time_array, fuel_rates):
        self.ax.clear()
        self.ax.plot(time_array / 60, fuel_rates * 60, color='#1f538d', lw=2)
        self.ax.set_title("Débit de Carburant en fonction du Temps")
        self.ax.set_xlabel("Temps (min)")
        self.ax.set_ylabel("Consommation (kg/min)")
        self.ax.grid(True, linestyle='--', alpha=0.6)
        self.canvas.draw()