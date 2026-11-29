"""Mt. Diablo "radians" check (the Z32 map clue).

The June 26, 1970 letter put a crosshair on Mt. Diablo on a Phillips 66 map with "0 is to be set to Mag. N.";
the July 26 postscript says the code "concerns Radians & # inches along the radians". Gareth Penn argued that
crime sites line up on radian angles from Mt. Diablo. This script measures bearings from the summit to each
attack site, the angle between every pair of sites, and magnetic bearings (1970 declination ~16.75 deg E), and
asks how often random sites in the same sector would produce a pair at least as close to 1 radian.

Coordinates are approximate (from public maps of the sites, +-1 km), which is +-1-2 deg of bearing at these
distances. Writes results/radians.json.
"""
import json
import math
import random
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIABLO = (37.8816, -121.9142)
SITES = {  # approximate
    "Lake Herman Rd (Dec 1968)": (38.0947, -122.1468),
    "Blue Rock Springs (Jul 1969)": (38.1310, -122.1955),
    "Lake Berryessa (Sep 1969)": (38.5640, -122.2350),
    "Presidio Heights (Oct 1969)": (37.7893, -122.4561),
    "Kathleen Johns, Hwy 132 (Mar 1970)": (37.6290, -121.2700),
}
DECL = 16.75  # deg east, approx 1970 (zodiackillerfacts estimate 16.5-17)
RAD = math.degrees(1)
MILES_PER_INCH = 6.4  # Phillips 66 "San Francisco and Vicinity" scale, approx


def bearing_dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    dlo = lo2 - lo1
    y = math.sin(dlo) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(dlo)
    brg = (math.degrees(math.atan2(y, x)) + 360) % 360
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return brg, 3958.8 * 2 * math.asin(math.sqrt(h))


def angdiff(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def main(trials=200000, seed=3):
    rows = {}
    for k, v in SITES.items():
        b, d = bearing_dist(DIABLO, v)
        mag = (b - DECL) % 360
        rows[k] = {"true_bearing": round(b, 2), "magnetic_bearing": round(mag, 2),
                   "magnetic_bearing_radians": round(math.radians(mag), 3),
                   "miles": round(d, 2), "map_inches": round(d / MILES_PER_INCH, 2)}
        print(f"{k:<36} true {b:6.1f}  mag {mag:6.1f} ({math.radians(mag):.3f} rad)  {d:5.1f} mi  "
              f"{d / MILES_PER_INCH:4.1f} in")
    pairs = []
    for a, b in combinations(SITES, 2):
        ang = angdiff(rows[a]["true_bearing"], rows[b]["true_bearing"])
        pairs.append({"a": a, "b": b, "angle_deg": round(ang, 2), "off_1rad_deg": round(abs(ang - RAD), 2)})
    pairs.sort(key=lambda p: p["off_1rad_deg"])
    for p in pairs:
        print(f"  {p['angle_deg']:6.1f} deg  (1 rad off by {p['off_1rad_deg']:5.1f})  {p['a']} / {p['b']}")
    best = pairs[0]["off_1rad_deg"]
    # magnetic bearing closest to a whole number of radians
    mags = [r["magnetic_bearing"] for r in rows.values()]
    best_mag = min(min(angdiff(m, math.degrees(k)) for k in range(7)) for m in mags)
    # null: same number of sites with bearings uniform over the observed sector width
    brs = sorted(r["true_bearing"] for r in rows.values())
    lo, hi = brs[0], brs[-1]
    rng = random.Random(seed)
    hit_pair = hit_mag = 0
    for _ in range(trials):
        bs = [rng.uniform(lo - 20, hi + 20) for _ in SITES]
        if min(abs(angdiff(x, y) - RAD) for x, y in combinations(bs, 2)) <= best:
            hit_pair += 1
        if min(min(angdiff(x - DECL, math.degrees(k)) for k in range(7)) for x in bs) <= best_mag:
            hit_mag += 1
    out = {"sites": rows, "pairs": pairs, "closest_pair_off_1rad_deg": best,
           "p_random_sites_pair_this_close": hit_pair / trials,
           "closest_magnetic_bearing_to_whole_radian_deg": round(best_mag, 2),
           "p_random_sites_magnetic_this_close": hit_mag / trials,
           "note": "coordinates approximate (+-1 km); null draws bearings uniformly over the observed sector +-20 deg"}
    print(f"closest pair is {best} deg from 1 rad; random sites do as well {hit_pair / trials:.0%} of the time")
    print(f"closest magnetic bearing to a whole radian: {best_mag:.2f} deg; random {hit_mag / trials:.0%}")
    (ROOT / "results" / "radians.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
