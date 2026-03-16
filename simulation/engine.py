import numpy as np

class FlightEngine:
    def __init__(self):
        self.rho0 = 1.225
        self.H = 8500
        self.eta = 0.35
        self.energy = 43e6

    def get_density(self, alt):
        return self.rho0 * np.exp(-max(0, alt) / self.H)

    def get_dynamic_speed(self, t, total_t):
        """Courbe de vitesse lissée (S-Curve)"""
        progress = t / total_t
        if progress <= 0 or progress >= 1:
            return 0.0
        
        target_v = 250
        
        if progress < 0.2:
            ratio = progress / 0.2
            return target_v * (0.5 - 0.5 * np.cos(np.pi * ratio))
        elif progress > 0.8:
            ratio = (1.0 - progress) / 0.2
            return target_v * (0.5 - 0.5 * np.cos(np.pi * ratio))
        else:
            return target_v

    def fuel_burn_rate(self, t, m, params):
        total_t, target_alt, area, cd = params
        progress = min(1.0, max(0.0, t / total_t))
        
        v = self.get_dynamic_speed(t, total_t)
        current_alt = target_alt * np.sin(np.pi * progress)
        
        rho = self.get_density(current_alt)
        drag = 0.5 * rho * cd * area * v**2
        
        thrust_mod = 1.5 if progress < 0.15 else 1.0
        power = (drag * v) * thrust_mod
        
        burn_rate = power / (self.eta * self.energy)
        return burn_rate, current_alt, v

    def rk4_step(self, t, m, dt, params):
        f = lambda _t, _m: self.fuel_burn_rate(_t, _m, params)[0]
        
        k1 = f(t, m)
        k2 = f(t + dt/2, m - k1*dt/2)
        k3 = f(t + dt/2, m - k2*dt/2)
        k4 = f(t + dt, m - k3*dt)
        
        burn_rate = (k1 + 2*k2 + 2*k3 + k4) / 6
        
        _, alt, v = self.fuel_burn_rate(t, m, params)
        return max(0, m - (burn_rate * dt)), burn_rate, alt, v