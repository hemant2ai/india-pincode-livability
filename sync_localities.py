#!/usr/bin/env python3
"""Sync live air-quality metrics, CPCB NAQI estimates, AQI deltas, and verified
State RERA links for Indian urban pincodes.
"""

from __future__ import annotations

import csv
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
JSON_OUT = DATA_DIR / "localities.json"
CSV_OUT = ROOT / "india_localities.csv"
README_PATH = ROOT / "README.md"

OPEN_METEO_AQI_URL = (
    "https://air-quality-api.open-meteo.com/v1/air-quality"
    "?latitude={lat}&longitude={lon}&current=pm10,pm2_5,us_aqi"
)

# Verified official State RERA portal directory.
RERA_PORTALS: dict[str, dict[str, str]] = {
    "Karnataka": {"name": "Karnataka RERA", "url": "https://rera.karnataka.gov.in/"},
    "Maharashtra": {"name": "MahaRERA", "url": "https://maharera.maharashtra.gov.in/"},
    "Delhi": {"name": "Delhi RERA", "url": "https://rera.delhi.gov.in/"},
    "Uttar Pradesh": {"name": "UP-RERA", "url": "https://www.up-rera.in/"},
    "Haryana": {"name": "HRERA", "url": "https://haryanarera.gov.in/"},
    "Telangana": {"name": "Telangana RERA", "url": "https://rera.telangana.gov.in/"},
    "Tamil Nadu": {"name": "TNRERA", "url": "https://rera.tn.gov.in/"},
    "West Bengal": {"name": "WBRERA", "url": "https://rera.wb.gov.in/"},
    "Gujarat": {"name": "GujRERA", "url": "https://gujrera.gujarat.gov.in/"},
    "Rajasthan": {"name": "Rajasthan RERA", "url": "https://rera.rajasthan.gov.in/"},
    "Kerala": {"name": "K-RERA", "url": "https://rera.kerala.gov.in/"},
    "Madhya Pradesh": {"name": "MP RERA", "url": "https://rera.mp.gov.in/"},
    "Chandigarh": {"name": "Chandigarh RERA", "url": "https://rera.chd.gov.in/"},
}

# 40 curated Indian residential & tech-hub localities with verified coordinates & pincodes.
SEED_LOCALITIES: list[dict[str, Any]] = [
    {"pincode": "560038", "locality": "Indiranagar", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9784, "lon": 77.6408, "tags": ["Metro Access"], "notes": "Metro Purple Line; high walkability"},
    {"pincode": "560034", "locality": "Koramangala", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9352, "lon": 77.6245, "tags": ["Flood Watch"], "notes": "Startup hub; check low-lying blocks for monsoon drainage"},
    {"pincode": "560066", "locality": "Whitefield", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9698, "lon": 77.7500, "tags": ["Metro Access", "Water Risk"], "notes": "ITPL/Metro Purple Line; verify Cauvery vs borewell water supply"},
    {"pincode": "560102", "locality": "HSR Layout", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9121, "lon": 77.6446, "tags": ["Metro Access"], "notes": "Planned sectors; strong startup & PG ecosystem"},
    {"pincode": "560037", "locality": "Marathahalli", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9592, "lon": 77.6974, "tags": ["Water Risk", "Flood Watch"], "notes": "ORR tech corridor; check tanker dependency & junction traffic"},
    {"pincode": "560103", "locality": "Bellandur", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9255, "lon": 77.6762, "tags": ["Water Risk", "Flood Watch"], "notes": "EcoSpace/ORR; verify lake-buffer & monsoon basement drainage"},
    {"pincode": "560048", "locality": "Mahadevapura", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9918, "lon": 77.6871, "tags": ["Metro Access", "Water Risk"], "notes": "Bagmane/Whitefield corridor; check society water source"},
    {"pincode": "560078", "locality": "JP Nagar", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9063, "lon": 77.5857, "tags": ["Metro Access"], "notes": "Green Line Metro; established residential phases"},
    {"pincode": "400050", "locality": "Bandra West", "city": "Mumbai", "state": "Maharashtra", "lat": 19.0596, "lon": 72.8295, "tags": ["Rail Access"], "notes": "Western Line access; coastal humidity & older society redevelopment"},
    {"pincode": "400076", "locality": "Powai", "city": "Mumbai", "state": "Maharashtra", "lat": 19.1176, "lon": 72.9060, "tags": ["Metro Access"], "notes": "JVLR & IIT Bombay corridor; lake-adjacent microclimate"},
    {"pincode": "400013", "locality": "Lower Parel", "city": "Mumbai", "state": "Maharashtra", "lat": 18.9977, "lon": 72.8376, "tags": ["Flood Watch", "Rail Access"], "notes": "High-rise commercial/residential; check monsoon waterlogging on arterial roads"},
    {"pincode": "400053", "locality": "Andheri West", "city": "Mumbai", "state": "Maharashtra", "lat": 19.1363, "lon": 72.8277, "tags": ["Metro Access", "Flood Watch"], "notes": "Metro Line 1 & 2A; check subway waterlogging during heavy rain"},
    {"pincode": "400601", "locality": "Thane West (Ghodbunder)", "city": "Thane", "state": "Maharashtra", "lat": 19.2183, "lon": 72.9781, "tags": ["Metro Access"], "notes": "Upcoming Metro Line 4; compare society OC & water supply"},
    {"pincode": "400703", "locality": "Vashi", "city": "Navi Mumbai", "state": "Maharashtra", "lat": 19.0745, "lon": 72.9978, "tags": ["Rail Access"], "notes": "Planned CIDCO nodes; Harbour Line access"},
    {"pincode": "411057", "locality": "Hinjewadi", "city": "Pune", "state": "Maharashtra", "lat": 18.5913, "lon": 73.7389, "tags": ["Metro Access", "Water Risk"], "notes": "IT Park phases 1-3; verify municipal vs tanker water"},
    {"pincode": "411014", "locality": "Viman Nagar", "city": "Pune", "state": "Maharashtra", "lat": 18.5679, "lon": 73.9143, "tags": ["Metro Access"], "notes": "Airport & EON IT Park proximity"},
    {"pincode": "411045", "locality": "Baner", "city": "Pune", "state": "Maharashtra", "lat": 18.5590, "lon": 73.7868, "tags": ["Metro Access"], "notes": "Balewadi High Street corridor; check Metro Line 3 work"},
    {"pincode": "411028", "locality": "Magarpatta / Hadapsar", "city": "Pune", "state": "Maharashtra", "lat": 18.5158, "lon": 73.9272, "tags": ["Water Risk"], "notes": "Integrated townships; verify society maintenance & water"},
    {"pincode": "122002", "locality": "DLF Phase 1-3 / Cyber City", "city": "Gurugram", "state": "Haryana", "lat": 28.4950, "lon": 77.0895, "tags": ["Metro Access"], "notes": "Rapid Metro; check winter AQI & society power backup"},
    {"pincode": "122018", "locality": "Sohna Road / Sector 49", "city": "Gurugram", "state": "Haryana", "lat": 28.4125, "lon": 77.0422, "tags": ["Water Risk"], "notes": "Gated townships; verify HRERA registration & water tanker dependency"},
    {"pincode": "122009", "locality": "Golf Course Extension", "city": "Gurugram", "state": "Haryana", "lat": 28.4195, "lon": 77.0938, "tags": ["Water Risk", "Flood Watch"], "notes": "High-rise corridor; check storm-water drainage & DG backup"},
    {"pincode": "201301", "locality": "Sector 15-62", "city": "Noida", "state": "Uttar Pradesh", "lat": 28.5855, "lon": 77.3100, "tags": ["Metro Access"], "notes": "Blue/Aqua Metro; verify UP-RERA & registry status"},
    {"pincode": "201304", "locality": "Noida Expressway (Sec 137)", "city": "Noida", "state": "Uttar Pradesh", "lat": 28.5082, "lon": 77.4106, "tags": ["Metro Access"], "notes": "Aqua Line Metro; confirm builder OC & registry status on UP-RERA"},
    {"pincode": "110016", "locality": "Hauz Khas", "city": "New Delhi", "state": "Delhi", "lat": 28.5494, "lon": 77.2001, "tags": ["Metro Access"], "notes": "Yellow/Magenta Metro; park-facing blocks have lower noise"},
    {"pincode": "110075", "locality": "Dwarka", "city": "New Delhi", "state": "Delhi", "lat": 28.5921, "lon": 77.0460, "tags": ["Metro Access"], "notes": "Blue/Airport Express Metro; DDA & CGHS societies"},
    {"pincode": "500081", "locality": "Madhapur / HITEC City", "city": "Hyderabad", "state": "Telangana", "lat": 17.4486, "lon": 78.3908, "tags": ["Metro Access"], "notes": "Blue Metro Line; major IT corridor"},
    {"pincode": "500032", "locality": "Gachibowli", "city": "Hyderabad", "state": "Telangana", "lat": 17.4401, "lon": 78.3489, "tags": ["Water Risk"], "notes": "Financial District proximity; verify Telangana RERA & HMWS&SB water"},
    {"pincode": "500084", "locality": "Kondapur", "city": "Hyderabad", "state": "Telangana", "lat": 17.4622, "lon": 78.3568, "tags": ["Water Risk"], "notes": "Near HITEC City; check summer borewell levels"},
    {"pincode": "500033", "locality": "Jubilee Hills", "city": "Hyderabad", "state": "Telangana", "lat": 17.4326, "lon": 78.4071, "tags": ["Metro Access"], "notes": "Blue Metro; hilly terrain & low-density residential"},
    {"pincode": "600042", "locality": "Velachery", "city": "Chennai", "state": "Tamil Nadu", "lat": 12.9815, "lon": 80.2180, "tags": ["Flood Watch", "Rail Access"], "notes": "MRTS access; check street elevation & November monsoon drainage"},
    {"pincode": "600119", "locality": "Sholinganallur (OMR)", "city": "Chennai", "state": "Tamil Nadu", "lat": 12.9010, "lon": 80.2279, "tags": ["Water Risk", "Flood Watch"], "notes": "OMR IT corridor; verify groundwater TDS & flood history"},
    {"pincode": "600020", "locality": "Adyar", "city": "Chennai", "state": "Tamil Nadu", "lat": 13.0012, "lon": 80.2565, "tags": ["Rail Access"], "notes": "Established residential area; check coastal humidity"},
    {"pincode": "700091", "locality": "Salt Lake Sector V", "city": "Kolkata", "state": "West Bengal", "lat": 22.5726, "lon": 88.4339, "tags": ["Metro Access"], "notes": "East-West Metro; IT & planned residential blocks"},
    {"pincode": "700156", "locality": "New Town (Action Area I-II)", "city": "Kolkata", "state": "West Bengal", "lat": 22.5867, "lon": 88.4748, "tags": ["Metro Access"], "notes": "Planned HIDCO township; check Orange Line Metro status"},
    {"pincode": "380015", "locality": "Satellite / Prahlad Nagar", "city": "Ahmedabad", "state": "Gujarat", "lat": 23.0258, "lon": 72.5078, "tags": ["Metro Access"], "notes": "SG Highway & BRTS access; verify GujRERA"},
    {"pincode": "380054", "locality": "Thaltej", "city": "Ahmedabad", "state": "Gujarat", "lat": 23.0497, "lon": 72.5015, "tags": ["Metro Access"], "notes": "Blue Metro terminus; family-oriented societies"},
    {"pincode": "302017", "locality": "Malviya Nagar", "city": "Jaipur", "state": "Rajasthan", "lat": 26.8549, "lon": 75.8243, "tags": ["Water Risk"], "notes": "Airport & JLN Marg proximity; verify Rajasthan RERA"},
    {"pincode": "682030", "locality": "Kakkanad (Infopark)", "city": "Kochi", "state": "Kerala", "lat": 10.0159, "lon": 76.3419, "tags": ["Metro Access", "Flood Watch"], "notes": "Infopark/SmartCity hub; verify K-RERA & monsoon drainage"},
    {"pincode": "160017", "locality": "Sector 17 / Central", "city": "Chandigarh", "state": "Chandigarh", "lat": 30.7398, "lon": 76.7827, "tags": [], "notes": "Planned sectors; high greenery & municipal water"},
    {"pincode": "452010", "locality": "Vijay Nagar", "city": "Indore", "state": "Madhya Pradesh", "lat": 22.7533, "lon": 75.8937, "tags": ["Metro Access"], "notes": "BRTS & Super Corridor access; verify MP RERA"},
]


def classify_aqi(us_aqi: float | int | None) -> str:
    """Return standard US AQI category label."""
    if us_aqi is None:
        return "Unknown"
    val = float(us_aqi)
    if val <= 50:
        return "Good"
    if val <= 100:
        return "Moderate"
    if val <= 150:
        return "Unhealthy (Sensitive)"
    if val <= 200:
        return "Unhealthy"
    if val <= 300:
        return "Very Unhealthy"
    return "Hazardous"


def _sub_index(conc: float, breakpoints: list[tuple[float, float, float, float]]) -> float:
    for c_lo, c_hi, i_lo, i_hi in breakpoints:
        if conc <= c_hi:
            return ((i_hi - i_lo) / (c_hi - c_lo)) * (conc - c_lo) + i_lo
    return 500.0


def estimate_cpcb_naqi(pm2_5: float | None, pm10: float | None) -> tuple[int | None, str]:
    """Estimate India CPCB NAQI sub-index from current PM2.5 and PM10 readings."""
    pm25_bp = [(0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200), (90, 120, 201, 300), (120, 250, 301, 400), (250, 500, 401, 500)]
    pm10_bp = [(0, 50, 0, 50), (50, 100, 51, 100), (100, 250, 101, 200), (250, 350, 201, 300), (350, 430, 301, 400), (430, 600, 401, 500)]
    indices: list[float] = []
    if pm2_5 is not None:
        indices.append(_sub_index(float(pm2_5), pm25_bp))
    if pm10 is not None:
        indices.append(_sub_index(float(pm10), pm10_bp))
    if not indices:
        return None, "Unknown"
    naqi = round(max(indices))
    if naqi <= 50:
        cat = "Good"
    elif naqi <= 100:
        cat = "Satisfactory"
    elif naqi <= 200:
        cat = "Moderate"
    elif naqi <= 300:
        cat = "Poor"
    elif naqi <= 400:
        cat = "Very Poor"
    else:
        cat = "Severe"
    return naqi, cat


def fetch_aqi(lat: float, lon: float, timeout: int = 12) -> dict[str, Any]:
    """Fetch current PM2.5, PM10, and US AQI from Open-Meteo Air Quality API."""
    url = OPEN_METEO_AQI_URL.format(lat=lat, lon=lon)
    req = urllib.request.Request(url, headers={"User-Agent": "india-pincode-livability/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    current = payload.get("current") or {}
    return {
        "us_aqi": current.get("us_aqi"),
        "pm2_5": current.get("pm2_5"),
        "pm10": current.get("pm10"),
        "aqi_time": current.get("time"),
    }


def build_locality_record(
    seed: dict[str, Any],
    aqi_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine locality metadata, RERA portal reference, CPCB NAQI estimate, and live AQI."""
    aqi = aqi_data or {}
    us_aqi = aqi.get("us_aqi")
    pm2_5 = aqi.get("pm2_5")
    pm10 = aqi.get("pm10")
    cpcb_naqi, cpcb_cat = estimate_cpcb_naqi(pm2_5, pm10)
    rera = RERA_PORTALS.get(seed["state"], {"name": "State RERA", "url": ""})
    return {
        "pincode": seed["pincode"],
        "locality": seed["locality"],
        "city": seed["city"],
        "state": seed["state"],
        "lat": seed["lat"],
        "lon": seed["lon"],
        "us_aqi": us_aqi,
        "aqi_category": classify_aqi(us_aqi),
        "cpcb_naqi_est": cpcb_naqi,
        "cpcb_category": cpcb_cat,
        "pm2_5": pm2_5,
        "pm10": pm10,
        "aqi_time": aqi.get("aqi_time") or "",
        "tags": seed.get("tags", []),
        "rera_portal": rera["name"],
        "rera_url": rera["url"],
        "notes": seed["notes"],
    }


def apply_aqi_deltas(
    records: list[dict[str, Any]],
    prev_by_pin: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Compute AQI change vs previous sync to flag sudden air-quality spikes."""
    for rec in records:
        prev = prev_by_pin.get(rec["pincode"], {})
        prev_aqi = prev.get("us_aqi")
        cur_aqi = rec.get("us_aqi")
        if prev_aqi is not None and cur_aqi is not None:
            delta = round(float(cur_aqi) - float(prev_aqi), 1)
            rec["prev_us_aqi"] = prev_aqi
            rec["aqi_delta"] = delta
            rec["aqi_spike"] = delta >= 25
        else:
            rec["prev_us_aqi"] = prev_aqi
            rec["aqi_delta"] = None
            rec["aqi_spike"] = False
    return records


def load_previous_localities() -> dict[str, dict[str, Any]]:
    """Load previous locality snapshot by pincode for change detection."""
    if not JSON_OUT.exists():
        return {}
    try:
        data = json.loads(JSON_OUT.read_text(encoding="utf-8"))
        return {r["pincode"]: r for r in data.get("localities", []) if r.get("pincode")}
    except (json.JSONDecodeError, OSError):
        return {}


def write_outputs(records: list[dict[str, Any]], generated_at: str) -> None:
    """Persist JSON, CSV, and README live snapshot."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    prev_by_pin = load_previous_localities()
    apply_aqi_deltas(records, prev_by_pin)
    spikes = [r for r in records if r.get("aqi_spike")]

    payload = {
        "generated_at": generated_at,
        "source": "Open-Meteo Air Quality API (CC BY 4.0) + Official State RERA Portals",
        "model_note": "Regional CAMS/Open-Meteo grid (11-40 km); neighbouring pincodes in the same city may share grid values.",
        "count": len(records),
        "aqi_spikes_detected": len(spikes),
        "rera_portals": RERA_PORTALS,
        "localities": records,
    }
    JSON_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    fieldnames = [
        "pincode",
        "locality",
        "city",
        "state",
        "lat",
        "lon",
        "us_aqi",
        "prev_us_aqi",
        "aqi_delta",
        "aqi_spike",
        "aqi_category",
        "cpcb_naqi_est",
        "cpcb_category",
        "pm2_5",
        "pm10",
        "aqi_time",
        "tags",
        "rera_portal",
        "rera_url",
        "notes",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            row = dict(r)
            row["tags"] = "; ".join(r.get("tags", []))
            writer.writerow(row)

    update_readme(records, generated_at)


def update_readme(records: list[dict[str, Any]], generated_at: str) -> None:
    """Inject updated snapshot table between marker comments in README.md."""
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- SNAPSHOT:START -->"
    end_marker = "<!-- SNAPSHOT:END -->"
    if start_marker not in text or end_marker not in text:
        return

    lines = [
        f"_Last synced: `{generated_at}` | Tracked pincodes: **{len(records)}**_",
        "",
        "| Pincode | Locality | City | US AQI | CPCB NAQI (est.) | RERA Portal |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in records[:15]:
        aqi_str = f"{r['us_aqi']} ({r['aqi_category']})" if r["us_aqi"] is not None else "Unavailable"
        naqi_str = f"{r['cpcb_naqi_est']} ({r['cpcb_category']})" if r["cpcb_naqi_est"] is not None else "—"
        rera_link = f"[{r['rera_portal']}]({r['rera_url']})" if r["rera_url"] else r["rera_portal"]
        lines.append(
            f"| `{r['pincode']}` | {r['locality']} | {r['city']} | {aqi_str} | {naqi_str} | {rera_link} |"
        )

    block = f"{start_marker}\n" + "\n".join(lines) + f"\n{end_marker}"
    before = text.split(start_marker, 1)[0]
    after = text.split(end_marker, 1)[1]
    README_PATH.write_text(before + block + after, encoding="utf-8")


def main() -> int:
    records: list[dict[str, Any]] = []
    live_ok = 0
    for seed in SEED_LOCALITIES:
        try:
            aqi_data = fetch_aqi(seed["lat"], seed["lon"])
            if aqi_data.get("us_aqi") is not None:
                live_ok += 1
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            aqi_data = {}
        records.append(build_locality_record(seed, aqi_data))

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_outputs(records, generated_at)
    print(f"Synced {len(records)} Indian localities ({live_ok} with live AQI readings)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
