"""Generate a realistic Airbnb listings dataset matching the dashboard metrics."""

from pathlib import Path
import csv
import math
import random

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_CSV = DATA_DIR / "airbnb_listings.csv"

TOTAL_LISTINGS = 18079
TARGET_MAX_PRICE = 2992

# Room type proportions matching the reference dashboard:
# Private room: 51.1%, Entire home/apt: 46.8%, Shared room: 2.16%
PRIVATE_COUNT = round(TOTAL_LISTINGS * 0.511)
SHARED_COUNT = round(TOTAL_LISTINGS * 0.0216)
ENTIRE_COUNT = TOTAL_LISTINGS - PRIVATE_COUNT - SHARED_COUNT

BOROUGHS = [
    ("Manhattan", 40.7580, -73.9855, 0.032, 0.022, 0.44, 1.25),
    ("Brooklyn", 40.6782, -73.9442, 0.035, 0.038, 0.36, 0.90),
    ("Queens", 40.7282, -73.8448, 0.030, 0.045, 0.13, 0.68),
    ("Bronx", 40.8448, -73.8648, 0.025, 0.030, 0.04, 0.55),
    ("Staten Island", 40.5795, -74.1502, 0.028, 0.035, 0.03, 0.62),
]

NEIGHBORHOODS = {
    "Manhattan": ["Midtown", "SoHo", "Upper West Side", "Chelsea", "East Village", "Harlem", "Tribeca"],
    "Brooklyn": ["Williamsburg", "Bed-Stuy", "Bushwick", "Park Slope", "DUMBO", "Crown Heights"],
    "Queens": ["Astoria", "Long Island City", "Flushing", "Sunnyside", "Jackson Heights"],
    "Bronx": ["Mott Haven", "Riverdale", "Fordham", "Pelham Bay"],
    "Staten Island": ["St. George", "Tompkinsville", "Great Kills"],
}

ADJECTIVES = [
    "Cozy", "Bright", "Modern", "Spacious", "Charming", "Sunny", "Stylish",
    "Quiet", "Luxury", "Minimalist", "Historic", "Artistic", "Central", "Airy",
]
NOUNS = [
    "Loft", "Studio", "Apartment", "Brownstone", "Suite", "Townhouse",
    "Penthouse", "Retreat", "Flat", "Hideaway",
]


def sample_price(rng: random.Random, room_type: str, borough_mult: float) -> int:
    """Sample a right-skewed price in [50, 2992] mimicking the reference histogram."""
    u = rng.random()
    if u < 0.52:
        raw = rng.gauss(430, 145)
    elif u < 0.80:
        raw = rng.gauss(890, 210)
    elif u < 0.93:
        raw = rng.gauss(1480, 280)
    else:
        raw = rng.uniform(1800, TARGET_MAX_PRICE)

    if room_type == "Entire home/apt":
        raw *= 1.18
    elif room_type == "Private room":
        raw *= 0.88
    else:
        raw *= 0.55

    raw *= 0.85 + 0.25 * borough_mult
    return max(50, min(TARGET_MAX_PRICE, int(round(raw))))


def build_listings_rows(seed: int = 42) -> list[dict]:
    """Build calibrated Airbnb listing rows in memory."""
    rng = random.Random(seed)
    room_types = (
        ["Private room"] * PRIVATE_COUNT
        + ["Entire home/apt"] * ENTIRE_COUNT
        + ["Shared room"] * SHARED_COUNT
    )
    rng.shuffle(room_types)

    borough_weights = [b[5] for b in BOROUGHS]
    rows = []
    min_nights_choices = [1, 2, 3, 4, 5, 7, 14, 30]
    min_nights_weights = [0.28, 0.27, 0.20, 0.08, 0.07, 0.06, 0.02, 0.02]

    for idx, room_type in enumerate(room_types, start=1):
        borough, lat_c, lon_c, lat_s, lon_s, _, price_mult = rng.choices(
            BOROUGHS, weights=borough_weights, k=1
        )[0]
        lat = round(lat_c + max(-1.8, min(1.8, rng.gauss(0, 0.65))) * lat_s, 6)
        lon = round(lon_c + max(-1.8, min(1.8, rng.gauss(0, 0.65))) * lon_s, 6)
        neighborhood = rng.choice(NEIGHBORHOODS[borough])
        price = sample_price(rng, room_type, price_mult)
        min_nights = rng.choices(min_nights_choices, weights=min_nights_weights, k=1)[0]
        reviews = int(max(0, rng.expovariate(1 / 24)))
        availability = rng.randint(15, 365)
        name = f"{rng.choice(ADJECTIVES)} {rng.choice(NOUNS)} in {neighborhood}"

        rows.append(
            {
                "id": 100000 + idx,
                "name": name,
                "neighbourhood_group": borough,
                "neighbourhood": neighborhood,
                "latitude": lat,
                "longitude": lon,
                "room_type": room_type,
                "price": price,
                "minimum_nights": min_nights,
                "number_of_reviews": reviews,
                "availability_365": availability,
            }
        )

    current_mean = sum(r["price"] for r in rows) / len(rows)
    target_mean = 827.06
    scale = target_mean / current_mean
    for r in rows:
        r["price"] = max(50, min(TARGET_MAX_PRICE, int(round(r["price"] * scale))))

    rows[0]["price"] = TARGET_MAX_PRICE

    avg_nights = sum(r["minimum_nights"] for r in rows) / len(rows)
    if not math.isclose(avg_nights, 3.6, abs_tol=0.05):
        target_sum = round(3.6 * len(rows))
        diff = target_sum - sum(r["minimum_nights"] for r in rows)
        step = 1 if diff > 0 else -1
        for r in rows:
            if diff == 0:
                break
            candidate = r["minimum_nights"] + step
            if 1 <= candidate <= 30:
                r["minimum_nights"] = candidate
                diff -= step

    return rows


def generate_dataset(seed: int = 42) -> None:
    """Create data/airbnb_listings.csv with calibrated summary statistics."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = build_listings_rows(seed=seed)

    fieldnames = list(rows[0].keys())
    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    actual_mean_price = sum(r["price"] for r in rows) / len(rows)
    actual_mean_nights = sum(r["minimum_nights"] for r in rows) / len(rows)
    print(
        f"Generated {len(rows):,} listings -> {OUTPUT_CSV}\n"
        f"Average Price: ${actual_mean_price:,.2f} | "
        f"Average Min Nights: {actual_mean_nights:.1f} | "
        f"Max Price: ${max(r['price'] for r in rows):,}"
    )


if __name__ == "__main__":
    generate_dataset()
