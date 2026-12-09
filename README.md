# PinCode-Locality-Radar

> **Known Limits, Data Licenses & Disclaimer (Read Before Use)**
> - **Data Sources & Licenses**: Air-quality metrics (`US AQI`, `PM2.5`, `PM10`) come from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) (`CC BY 4.0`, modelled/interpolated CAMS & regional data — not a hyper-local CPCB ground sensor). Interactive browser geocoding uses [OpenStreetMap Nominatim](https://nominatim.org/) (`ODbL`). RERA links point directly to official State RERA portals.
> - **One PIN = Multiple Micro-Localities**: An Indian 6-digit PIN code can span several square kilometres with wide variation in road noise, water supply, and flooding risk. Readings reflect the representative coordinate listed in `data/localities.json`, not every street in the PIN.
> - **Change Detection**: Every sync compares `us_aqi` against the previous snapshot (`prev_us_aqi`, `aqi_delta`) and flags sudden spikes (`aqi_delta >= +25`).
> - **Accuracy**: Seed coordinates and State RERA URLs are manually verified (`100%` of 20 tracked localities). Ground notes are qualitative starting checklists, not real-estate advice.

## Live Snapshot

<!-- SNAPSHOT:START -->
_Last synced: `2026-12-09T17:40:43Z` | Tracked pincodes: **20**_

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
