<div align="center">

# TAC & UPF Mapping

**A telecom network-mapping and fault-analysis prototype using geospatial visualization and Haversine distance calculations.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)

[Setup](#getting-started) · [Architecture](#project-structure) · [Limitations](#limitations-and-responsible-use)

</div>

## Overview

TAC & UPF Mapping is a Flask-based prototype for visualising telecom site and UPF locations, comparing assigned UPFs with nearby alternatives, and highlighting records that match the implemented fault-detection rules. It uses the Haversine formula to estimate straight-line geographic distance between latitude/longitude coordinates.

## Main capabilities

- Displays the mapping interface and state-boundary data in a browser.
- Retrieves SAP/site and UPF coordinate records from MySQL databases configured by the operator.
- Compares the currently assigned UPF with the nearest candidate UPF.
- Applies the project's circle and nearest-UPF checks to identify potential faulty assignments.
- Presents faulty SAP details and distance differences through API endpoints.

## Technology stack

- Python and Flask
- MySQL / MariaDB via `mysql-connector-python`
- HTML, CSS and JavaScript
- State boundary GeoJSON data
- Haversine great-circle distance calculation

## Project structure

```text
tac-upf-mapping/
├── app.py
├── templates/
│   └── index.html
├── static/
│   ├── logo.png
│   └── state_boundaries.json
├── .env.example
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting started

### Prerequisites

- Python 3.10+
- MySQL 8+ or compatible MariaDB
- Git

### 1. Install dependencies

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

### 2. Configure your own database

Copy `.env.example` to `.env` and provide credentials for MySQL databases named `geo_db` and `sap_fault`. The database schemas and records are intentionally **not included** in this public-ready folder. Create or obtain the required schemas and populate them only with data you are authorised to use.

The application reads `DB_HOST`, `DB_USER` and `DB_PASSWORD` from `.env`. Never commit `.env` or operational network data.

Set `RUN_FAULT_DETECTION=1` only when both databases are configured and contain the expected tables/columns. Leave it at `0` to start the web interface without running the detection routine at startup.

### 3. Run the application

```bash
python app.py
```

Open `http://127.0.0.1:5000`. The map page can load independently; the data endpoints require the configured MySQL databases.

## Distance calculation

The Haversine formula estimates great-circle distance between two latitude/longitude coordinates. This is aerial distance, not road distance, fibre-route length, latency, or a complete network-routing metric.

## Demo and data policy

- **Walkthrough:** `<!-- Add video URL -->`
- **Screenshots:** add privacy-safe screenshots under `assets/screenshots/` if desired.

The SQL dumps, telecom records, and spreadsheet datasets from the working archive have been excluded. Do not publish real SAP identifiers, network topology, operational coordinates, fault locations, or customer data. Use synthetic/anonymised examples only, and confirm permission before disclosing schemas or operational rules.

## Limitations and responsible use

- Nearest-UPF comparison uses geographic distance and the implemented circle rules; it does not establish the best engineering assignment by itself.
- Coordinate quality and missing/invalid values affect results.
- Public map tiles require internet access and are subject to the tile provider's usage policy.
- Production deployment requires authentication, role-based access, input validation, query optimisation, audit logging, and appropriate data controls.
- Performance claims should be backed by reproducible benchmarks.
