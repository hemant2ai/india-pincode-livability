# PinCode-Locality-Radar

**Broker-free Indian neighbourhood due-diligence radar.**

Before you pay a 1–2 month security deposit or book an apartment in an Indian city, check real air quality, direct State RERA verification portals, and practical ground-reality notes — with zero broker spin and zero fabricated scores.

## What It Provides

- **Live Air Quality Sync**: Pulls current `US AQI`, `PM2.5`, and `PM10` from the open [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) for 20 major residential & tech hubs across Bengaluru, Mumbai, Pune, Gurugram, Noida, New Delhi, Hyderabad, Chennai, Kolkata, Ahmedabad, and Jaipur.
- **Direct State RERA Links**: One-click links to official State RERA portals (`Karnataka RERA`, `MahaRERA`, `UP-RERA`, `HRERA`, `Telangana RERA`, `TNRERA`, `GujRERA`, `WBRERA`, `Delhi RERA`, `Rajasthan RERA`).
- **Any-Pincode Live Lookup (`index.html`)**: Search any 6-digit Indian pincode or area in the web UI using OpenStreetMap Nominatim + Open-Meteo Air Quality.
- **Zero-Secret Automation**: Pure Python standard library (`sync_localities.py`) + GitHub Actions (`auto-sync.yml`).

## Live Snapshot

<!-- SNAPSHOT:START -->
_Last synced: `2026-12-09T17:19:04Z` | Tracked pincodes: **20**_

| Pincode | Locality | City | US AQI | PM2.5 | RERA Portal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `560038` | Indiranagar | Bengaluru | 87 (Moderate) | 35.6 µg/m³ | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560034` | Koramangala | Bengaluru | 87 (Moderate) | 35.6 µg/m³ | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560066` | Whitefield | Bengaluru | 87 (Moderate) | 35.6 µg/m³ | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560102` | HSR Layout | Bengaluru | 87 (Moderate) | 35.6 µg/m³ | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `400050` | Bandra West | Mumbai | 124 (Unhealthy (Sensitive)) | 54.1 µg/m³ | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400076` | Powai | Mumbai | 124 (Unhealthy (Sensitive)) | 54.1 µg/m³ | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400013` | Lower Parel | Mumbai | 185 (Unhealthy) | 62.4 µg/m³ | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `411057` | Hinjewadi | Pune | 149 (Unhealthy (Sensitive)) | 78.5 µg/m³ | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `411014` | Viman Nagar | Pune | 124 (Unhealthy (Sensitive)) | 59.8 µg/m³ | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `122002` | DLF Phase 1-3 / Cyber City | Gurugram | 149 (Unhealthy (Sensitive)) | 92.2 µg/m³ | [HRERA](https://haryanarera.gov.in/) |
| `122018` | Sohna Road / Sector 49 | Gurugram | 149 (Unhealthy (Sensitive)) | 92.2 µg/m³ | [HRERA](https://haryanarera.gov.in/) |
| `201301` | Sector 15-62 | Noida | 149 (Unhealthy (Sensitive)) | 92.2 µg/m³ | [UP-RERA](https://www.up-rera.in/) |
<!-- SNAPSHOT:END -->

## Local Usage

```bash
python sync_localities.py
python -m unittest discover -s tests -v
```
