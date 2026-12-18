import pandas as pd
from .schemas import TravelRequest

def _time_minutes(value):
    h, m = map(int, str(value).split(":"))
    return h * 60 + m

def match_rides(request: TravelRequest, rides: pd.DataFrame) -> pd.DataFrame:
    """Hard-filter rides, then rank survivors with a transparent weighted score."""
    candidates = rides.copy()
    candidates = candidates[
        candidates["origin"].str.lower().eq(request.origin.lower()) &
        candidates["destination"].str.lower().eq(request.destination.lower()) &
        (candidates["available_seats"] >= request.min_seats) &
        (candidates["detour_minutes"] <= request.max_detour_minutes) &
        (candidates["pickup_walk_minutes"] <= request.max_walking_minutes)
    ].copy()

    if request.departure_after:
        candidates = candidates[candidates["departure_time"].apply(_time_minutes) >= _time_minutes(request.departure_after)]
    if request.arrive_before:
        candidates = candidates[candidates["arrival_time"].apply(_time_minutes) <= _time_minutes(request.arrive_before)]

    if candidates.empty:
        return candidates.assign(route_score=[], time_score=[], detour_score=[], pickup_score=[], match_score=[], explanation=[])

    # Route score is a synthetic route-compatibility proxy in this MVP.
    candidates["route_score"] = 100 - (candidates["route_deviation_km"].clip(upper=20) / 20 * 100)
    candidates["time_score"] = 100 - (candidates["arrival_slack_minutes"].clip(upper=120) / 120 * 100)
    candidates["detour_score"] = 100 - (candidates["detour_minutes"] / max(request.max_detour_minutes, 1) * 100).clip(upper=100)
    candidates["pickup_score"] = 100 - (candidates["pickup_walk_minutes"] / max(request.max_walking_minutes, 1) * 100).clip(upper=100)
    candidates["match_score"] = (
        0.35*candidates["route_score"] + 0.30*candidates["time_score"] +
        0.20*candidates["detour_score"] + 0.15*candidates["pickup_score"]
    ).round(1)
    candidates["explanation"] = candidates.apply(
        lambda r: f"{r['available_seats']} seat(s) available; {r['pickup_walk_minutes']} min walk; "
                  f"{r['detour_minutes']} min detour; arrives at {r['arrival_time']}.", axis=1)
    return candidates.sort_values("match_score", ascending=False).reset_index(drop=True)
