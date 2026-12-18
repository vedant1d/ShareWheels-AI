import os, json, re
from datetime import datetime
from .schemas import TravelRequest

def demo_extract(text: str) -> TravelRequest:
    """Deterministic demo parser; deliberately limited and transparent."""
    s = text.lower()
    cities = ["liverpool", "manchester", "leeds", "birmingham", "london", "chester", "sheffield"]
    found = [c.title() for c in cities if c in s]
    if len(found) < 2:
        raise ValueError("Please mention both an origin and destination, e.g. Liverpool to Manchester.")
    origin, destination = found[0], found[1]
    arrive = re.search(r"(?:before|by)\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", s)
    arrive_before = None
    if arrive:
        h, m, ap = int(arrive.group(1)), int(arrive.group(2) or 0), arrive.group(3)
        if ap == "pm" and h != 12: h += 12
        if ap == "am" and h == 12: h = 0
        arrive_before = f"{h:02d}:{m:02d}"
    walk = re.search(r"(?:walk|walking)\s+(?:up to\s+)?(\d+)\s*minutes?", s)
    detour = re.search(r"(?:detour|diversion)\s+(?:of\s+)?(?:no more than\s+)?(\d+)\s*minutes?", s)
    seats = re.search(r"(\d+)\s+seats?", s)
    return TravelRequest(
        origin=origin, destination=destination, arrive_before=arrive_before,
        max_walking_minutes=int(walk.group(1)) if walk else 10,
        max_detour_minutes=int(detour.group(1)) if detour else 15,
        min_seats=int(seats.group(1)) if seats else 1
    )

def extract_request(text: str) -> tuple[TravelRequest, str]:
    """Use OpenAI when configured; otherwise use local demo extraction."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return demo_extract(text), "Demo parser (no API key configured)"
    from openai import OpenAI
    client = OpenAI(api_key=key)
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    schema = TravelRequest.model_json_schema()
    response = client.chat.completions.create(
        model=model,
        response_format={"type": "json_object"},
        messages=[
            {"role":"system","content":
             "Extract a shared-mobility journey request into JSON matching this schema. "
             "Do not invent dates or times. Use null for missing optional fields. "
             "If origin or destination is missing, return an empty string for that field. Schema: "
             + json.dumps(schema)},
            {"role":"user","content":text}
        ],
        temperature=0
    )
    data = json.loads(response.choices[0].message.content)
    return TravelRequest.model_validate(data), f"LLM extraction ({model})"
