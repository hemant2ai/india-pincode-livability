#!/usr/bin/env python3
"""Sync live air-quality metrics and verified RERA links for Indian urban pincodes."""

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

# Verified official State RERA portal directory (no scraped claims, direct official portals).
RERA_PORTALS: dict[str, dict[str, str]] = {
    "Karnataka": {
        "name": "Karnataka RERA",
        "url": "https://rera.karnataka.gov.in/",
    },
    "Maharashtra": {
        "name": "MahaRERA",
        "url": "https://maharera.maharashtra.gov.in/",
    },
    "Delhi": {
        "name": "Delhi RERA",
        "url": "https://rera.delhi.gov.in/",
    },
    "Uttar Pradesh": {
        "name": "UP-RERA",
        "url": "https://www.up-rera.in/",
    },
    "Haryana": {
        "name": "HRERA",
        "url": "https://haryanarera.gov.in/",
    },
    "Telangana": {
        "name": "Telangana RERA",
        "url": "https://rera.telangana.gov.in/",
    },
    "Tamil Nadu": {
        "name": "TNRERA",
        "url": "https://rera.tn.gov.in/",
    },
    "West Bengal": {
        "name": "WBRERA",
        "url": "https://rera.wb.gov.in/",
    },
    "Gujarat": {
        "name": "GujRERA",
        "url": "https://gujrera.gujarat.gov.in/",
    },
    "Rajasthan": {
        "name": "Rajasthan RERA",
        "url": "https://rera.rajasthan.gov.in/",
    },
}

# Curated Indian residential & tech-hub localities with verified coordinates & pincodes.
SEED_LOCALITIES: list[dict[str, Any]] = [
    {"pincode": "560038", "locality": "Indiranagar", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9784, "lon": 77.6408, "notes": "Metro Purple Line; high walkability"},
    {"pincode": "560034", "locality": "Koramangala", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9352, "lon": 77.6245, "notes": "Startup hub; check low-lying blocks for monsoon drainage"},
    {"pincode": "560066", "locality": "Whitefield", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9698, "lon": 77.7500, "notes": "ITPL/Metro Purple Line; verify Cauvery vs borewell water supply"},
    {"pincode": "560102", "locality": "HSR Layout", "city": "Bengaluru", "state": "Karnataka", "lat": 12.9121, "lon": 77.6446, "notes": "Planned sectors; strong startup & PG ecosystem"},
    {"pincode": "400050", "locality": "Bandra West", "city": "Mumbai", "state": "Maharashtra", "lat": 19.0596, "lon": 72.8295, "notes": "Western Line access; coastal humidity & older society redevelopment"},
    {"pincode": "400076", "locality": "Powai", "city": "Mumbai", "state": "Maharashtra", "lat": 19.1176, "lon": 72.9060, "notes": "JVLR & IIT Bombay corridor; lake-adjacent microclimate"},
    {"pincode": "400013", "locality": "Lower Parel", "city": "Mumbai", "state": "Maharashtra", "lat": 18.9977, "lon": 72.8376, "notes": "High-rise commercial/residential; check monsoon waterlogging on arterial roads"},
    {"pincode": "411057", "locality": "Hinjewadi", "city": "Pune", "state": "Maharashtra", "lat": 18.5913, "lon": 73.7389, "notes": "IT Park phases 1-3; Metro Line 3 corridor"},
    {"pincode": "411014", "locality": "Viman Nagar", "city": "Pune", "state": "Maharashtra", "lat": 18.5679, "lon": 73.9143, "notes": "Airport & EON IT Park proximity"},
    {"pincode": "122002", "locality": "DLF Phase 1-3 / Cyber City", "city": "Gurugram", "state": "Haryana", "lat": 28.4950, "lon": 77.0895, "notes": "Rapid Metro; check winter AQI & society power backup"},
    {"pincode": "122018", "locality": "Sohna Road / Sector 49", "city": "Gurugram", "state": "Haryana", "lat": 28.4125, "lon": 77.0422, "notes": "Gated townships; verify HRERA registration & water tanker dependency"},
    {"pincode": "201301", "locality": "Sector 15-62", "city": "Noida", "state": "Uttar Pradesh", "lat": 28.5855, "lon": 77.3100, "notes": "Blue/Aqua Metro; verify UP-RERA & registry status"},
    {"pincode": "110016", "locality": "Hauz Khas", "city": "New Delhi", "state": "Delhi", "lat": 28.5494, "lon": 77.2001, "notes": "Yellow/Magenta Metro; park-facing blocks have lower noise"},
    {"pincode": "500081", "locality": "Madhapur / HITEC City", "city": "Hyderabad", "state": "Telangana", "lat": 17.4486, "lon": 78.3908, "notes": "Blue Metro Line; major IT corridor"},
    {"pincode": "500032", "locality": "Gachibowli", "city": "Hyderabad", "state": "Telangana", "lat": 17.4401, "lon": 78.3489, "notes": "Financial District proximity; verify Telangana RERA & HMWS&SB water"},
    {"pincode": "600042", "locality": "Velachery", "city": "Chennai", "state": "Tamil Nadu", "lat": 12.9815, "lon": 80.2180, "notes": "MRTS access; check street elevation & November monsoon drainage"},
    {"pincode": "600119", "locality": "Sholinganallur (OMR)", "city": "Chennai", "state": "Tamil Nadu", "lat": 12.9010, "lon": 80.2279, "notes": "OMR IT corridor; verify groundwater TDS & flood history"},
    {"pincode": "700091", "locality": "Salt Lake Sector V", "city": "Kolkata", "state": "West Bengal", "lat": 22.5726, "lon": 88.4339, "notes": "East-West Metro; IT & planned residential blocks"},
    {"pincode": "380015", "locality": "Satellite / Prahlad Nagar", "city": "Ahmedabad", "state": "Gujarat", "lat": 23.0258, "lon": 72.5078, "notes": "SG Highway & BRTS access; verify GujRERA"},
    {"pincode": "302017", "locality": "Malviya Nagar", "city": "Jaipur", "state": "Rajasthan", "lat": 26.8549, "lon": 75.8243, "notes": "Airport & JLN Marg proximity; verify Rajasthan RERA"},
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


def fetch_aqi(lat: float, lon: float, timeout: int = 12) -> dict[str, Any]:
    """Fetch current PM2.5, PM10, and US AQI from Open-Meteo Air Quality API."""
    url = OPEN_METEO_AQI_URL.format(lat=lat, lon=lon)
    req = urllib.request.Request(url, headers={"User-Agent": "PinCode-Locality-Radar/1.0"})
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
    """Combine locality metadata, RERA portal reference, and live AQI reading."""
    aqi = aqi_data or {}
    us_aqi = aqi.get("us_aqi")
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
        "pm2_5": aqi.get("pm2_5"),
        "pm10": aqi.get("pm10"),
        "aqi_time": aqi.get("aqi_time") or "",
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
        "count": len(records),
        "aqi_spikes_detected": len(spikes),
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
        "pm2_5",
        "pm10",
        "aqi_time",
        "rera_portal",
        "rera_url",
        "notes",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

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
        "| Pincode | Locality | City | US AQI | PM2.5 | RERA Portal |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in records[:12]:
        aqi_str = f"{r['us_aqi']} ({r['aqi_category']})" if r["us_aqi"] is not None else "Unavailable"
        pm25_str = f"{r['pm2_5']} µg/m³" if r["pm2_5"] is not None else "—"
        rera_link = f"[{r['rera_portal']}]({r['rera_url']})" if r["rera_url"] else r["rera_portal"]
        lines.append(
            f"| `{r['pincode']}` | {r['locality']} | {r['city']} | {aqi_str} | {pm25_str} | {rera_link} |"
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
