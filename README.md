# india-pincode-livability

[![CI](https://github.com/hemant2ai/india-pincode-livability/actions/workflows/ci.yml/badge.svg)](https://github.com/hemant2ai/india-pincode-livability/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why Use This Instead of Broker Portals?

Property portals highlight glossy amenities while hiding air quality, summer tanker dependency, monsoon waterlogging, and RERA verification. This tool combines **live AQI + CPCB NAQI estimates**, **AQI spike detection** across syncs, **direct State RERA portal links**, and a browser-saved due-diligence checklist — with zero broker spin.

**Broker-free Indian neighbourhood check by pincode: live AQI, CPCB NAQI estimates, water/flood notes, and State RERA links.**

> **Known Limits, Data Licenses & Disclaimer (Read Before Use)**
> - **Data Sources & Licenses**: Air-quality metrics (`US AQI`, `PM2.5`, `PM10`) come from the [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) (`CC BY 4.0`, modelled/interpolated CAMS & regional data — not a hyper-local CPCB ground sensor). Interactive browser geocoding uses [OpenStreetMap Nominatim](https://nominatim.org/) (`ODbL`). RERA links point directly to official State RERA portals.
> - **One PIN = Multiple Micro-Localities**: An Indian 6-digit PIN code can span several square kilometres with wide variation in road noise, water supply, and flooding risk. Readings reflect the representative coordinate listed in `data/localities.json`, not every street in the PIN.
> - **Change Detection**: Every sync compares `us_aqi` against the previous snapshot (`prev_us_aqi`, `aqi_delta`) and flags sudden spikes (`aqi_delta >= +25`).
> - **Accuracy**: Seed coordinates and State RERA URLs are manually verified (`100%` of 20 tracked localities). Ground notes are qualitative starting checklists, not real-estate advice.

## Live Snapshot

<!-- SNAPSHOT:START -->
_Last synced: `2026-12-09T18:11:23Z` | Tracked pincodes: **40**_

| Pincode | Locality | City | US AQI | CPCB NAQI (est.) | RERA Portal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `560038` | Indiranagar | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560034` | Koramangala | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560066` | Whitefield | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560102` | HSR Layout | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560037` | Marathahalli | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560103` | Bellandur | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560048` | Mahadevapura | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `560078` | JP Nagar | Bengaluru | 87 (Moderate) | 61 (Satisfactory) | [Karnataka RERA](https://rera.karnataka.gov.in/) |
| `400050` | Bandra West | Mumbai | 104 (Unhealthy (Sensitive)) | 94 (Satisfactory) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400076` | Powai | Mumbai | 104 (Unhealthy (Sensitive)) | 94 (Satisfactory) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400013` | Lower Parel | Mumbai | 149 (Unhealthy (Sensitive)) | 123 (Moderate) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400053` | Andheri West | Mumbai | 104 (Unhealthy (Sensitive)) | 94 (Satisfactory) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400601` | Thane West (Ghodbunder) | Thane | 104 (Unhealthy (Sensitive)) | 94 (Satisfactory) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `400703` | Vashi | Navi Mumbai | 104 (Unhealthy (Sensitive)) | 94 (Satisfactory) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
| `411057` | Hinjewadi | Pune | 150 (Unhealthy (Sensitive)) | 189 (Moderate) | [MahaRERA](https://maharera.maharashtra.gov.in/) |
<!-- SNAPSHOT:END -->

## Local Usage

```bash
python sync_localities.py
python -m unittest discover -s tests -v
```
