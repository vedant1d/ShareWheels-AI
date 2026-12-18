import random
import pandas as pd

CITIES = ["Liverpool", "Manchester", "Leeds", "Birmingham", "London", "Chester", "Sheffield"]

def generate_rides(n=500, seed=42):
    random.seed(seed)
    rows=[]
    for i in range(1,n+1):
        origin = random.choice(CITIES)
        destination = random.choice([c for c in CITIES if c != origin])
        dep = random.randint(6*60, 10*60)
        duration = random.randint(45, 150)
        arr = dep + duration
        rows.append({
            "ride_id": f"SW{i:04d}", "driver": f"Driver {i:03d}",
            "origin": origin, "destination": destination,
            "departure_time": f"{dep//60:02d}:{dep%60:02d}",
            "arrival_time": f"{arr//60:02d}:{arr%60:02d}",
            "available_seats": random.randint(1,4),
            "detour_minutes": random.randint(0,30),
            "pickup_walk_minutes": random.randint(0,20),
            "route_deviation_km": round(random.uniform(0,20),1),
            "arrival_slack_minutes": random.randint(0,120),
            "estimated_cost_gbp": round(random.uniform(4,25),2)
        })
    return pd.DataFrame(rows)
