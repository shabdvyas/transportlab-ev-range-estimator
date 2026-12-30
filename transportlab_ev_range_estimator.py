"""EV Range Estimator - real-world range with derating factors."""
from dataclasses import dataclass

@dataclass
class EV:
    name: str; battery_kwh: float; rated_range_km: float; soh_pct: float = 95

def usable_kwh(ev, soc_start=90, soc_min=10):
    return ev.battery_kwh * ev.soh_pct/100 * (soc_start-soc_min)/100

def estimate_range(ev, temp_c=25, speed_kmh=60, ac=True, load_kg=150, hill_pct=0):
    factor = 1.0
    if temp_c < 10: factor *= 0.78
    elif temp_c < 20: factor *= 0.90
    elif temp_c > 38: factor *= 0.92
    if speed_kmh > 100: factor *= 0.72
    elif speed_kmh > 80: factor *= 0.85
    elif speed_kmh < 40: factor *= 0.95
    if ac: factor *= 0.93
    factor *= max(0.85, 1 - max(0, load_kg-150)*0.0004)
    factor *= max(0.80, 1 - hill_pct*0.012)
    # scale rated range (full battery, ideal) to usable window
    return round(ev.rated_range_km * (usable_kwh(ev)/ev.battery_kwh) * factor, 1), round(factor,3)

def charging(ev, from_soc, to_soc, charger_kw, price_per_kwh=8):
    kwh = ev.battery_kwh*(to_soc-from_soc)/100
    hours = kwh/(charger_kw*0.9)  # charging efficiency
    return {"kwh": round(kwh,1), "hours": round(hours,2), "cost": round(kwh*price_per_kwh,2)}

if __name__ == "__main__":
    ev = EV("City EV", 40.5, 465, soh_pct=96)
    for temp in (5, 15, 25, 40):
        print(f"{temp}C range:", estimate_range(ev, temp_c=temp), "km")
    print("Highway 110 km/h:", estimate_range(ev, speed_kmh=110))
    rng,_ = estimate_range(ev)
    print("Trip 280 km feasible with 15% reserve:", rng*0.85 >= 280)
    print("DC fast charge 20->80% @60kW:", charging(ev,20,80,60))
    print("Home charge 20->90% @7kW:", charging(ev,20,90,7))
