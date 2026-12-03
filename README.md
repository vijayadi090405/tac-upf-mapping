<div align="center">

# 🗺️ TAC & UPF Mapping

**A geospatial tool for 5G networks. It maps every cell site (SAP) and user-plane function (UPF) across India and flags sites wired to the wrong UPF.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9-199900?style=flat-square&logo=leaflet&logoColor=white)
![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-7EBC6F?style=flat-square&logo=openstreetmap&logoColor=white)

[What it detects](#-what-it-detects) · [Quick start](#-quick-start) · [Database schema](#%EF%B8%8F-database-schema) · [API](#-api)

</div>

---

## 💡 The problem

In a 5G core, each cell site (**SAP**) sends its user traffic through a **UPF**. If a site in one state is assigned to a UPF in another state, or to one far away when a closer one exists in the same state, latency and backhaul costs go up. With thousands of sites, finding these misassignments by hand isn't realistic. This tool computes them and puts them on a map.

## 🔍 What it detects

For every SAP, the app uses the **Haversine formula** to find the nearest UPF and compares it with the UPF the site is actually assigned to:

| Fault | Rule |
|---|---|
| 🔴 **UPF outside state boundary** | The assigned UPF is in a different circle (state) from the SAP |
| 🟠 **Better UPF available in same state** | A closer UPF exists in the SAP's own circle |

Each flagged site records its current distance, suggested distance and **distance saved (km)**.

## ✨ Features

- 🗺️ **Interactive map of India** (Leaflet + OpenStreetMap), limited to India's bounds
- 🧩 **Toggle layers:** UPFs, SAPs, SAP boundaries, UPF boundaries, state boundaries, faulty sites
- 🔎 **Filters** by SAP ID (searchable), circle, UPF name, TAC (5G) and facility ID
- 🎚️ **Distance-saved slider** to show only "better UPF" faults that would save at least *X* km
- 📥 **Download faulty data as CSV**
- 📏 Haversine great-circle distance (Earth radius 6,371 km)

## 🚀 Quick start

**Prerequisites:** Python 3.10+, MySQL 8+ (or MariaDB) and Git.

```bash
git clone https://github.com/vijayadi090405/tac-upf-mapping.git
cd tac-upf-mapping

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env           # Windows PowerShell: Copy-Item .env.example .env
```

Fill in `.env`:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
RUN_FAULT_DETECTION=1          # 1 = recompute faulty SAPs at startup
```

Create the databases (next section), load your data, then:

```bash
python app.py                  # → http://127.0.0.1:5000
```

> [!TIP]
> The map and state boundaries load **without a database**, so you can explore the UI first and connect MySQL later.

## 🗄️ Database schema

The app uses two MySQL databases. The real telecom data isn't included in this repo, so this schema lets you load your own or synthetic data:

```sql
CREATE DATABASE geo_db;
USE geo_db;

CREATE TABLE upf (
  upf_name   VARCHAR(64) PRIMARY KEY,
  latitude   DOUBLE NOT NULL,
  longitude  DOUBLE NOT NULL,
  circle     VARCHAR(64) NOT NULL          -- state / telecom circle
);

CREATE TABLE sap (
  sap_id     VARCHAR(64) PRIMARY KEY,
  latitude   DOUBLE NOT NULL,
  longitude  DOUBLE NOT NULL,
  upf_name   VARCHAR(64) NOT NULL,         -- currently assigned UPF
  circle     VARCHAR(64) NOT NULL,
  tac_5g     VARCHAR(32),
  fac_id     VARCHAR(64)
);

CREATE DATABASE sap_fault;
USE sap_fault;

CREATE TABLE faulty_saps (
  sap_id                  VARCHAR(64),
  sap_lat                 DOUBLE,
  sap_lng                 DOUBLE,
  current_upf             VARCHAR(64),
  suggested_upf           VARCHAR(64),
  reason                  VARCHAR(64),
  circle                  VARCHAR(64),
  tac_5g                  VARCHAR(32),
  current_upf_distance    DOUBLE,
  suggested_upf_distance  DOUBLE,
  difference_distance     DOUBLE
);
```

`faulty_saps` is filled automatically when `RUN_FAULT_DETECTION=1`. Rows with latitude/longitude `0` are ignored.

## 🛰️ API

| Route | Returns |
|---|---|
| `GET /` | Map UI |
| `GET /data` | All SAPs and UPFs with coordinates |
| `GET /state-data` | India state boundaries (GeoJSON) |
| `GET /get_faulty_saps` | Flagged sites with reasons and distances |
| `GET /faulty_diff_range` | Min/max distance saved (drives the slider) |

## ⚙️ How it works

```mermaid
flowchart LR
    G[(geo_db<br/>sap · upf)] --> D[Fault detection<br/>Haversine nearest-UPF]
    D --> F[(sap_fault<br/>faulty_saps)]
    G --> API[Flask API]
    F --> API
    API --> M[Leaflet map<br/>layers · filters · CSV]
```

## 📁 Project structure

```text
tac-upf-mapping/
├── app.py                     # Flask API + fault detection
├── templates/index.html       # Leaflet map UI
├── static/state_boundaries.json
├── requirements.txt
└── .env.example
```

## ⚠️ Notes

- Distances are **straight-line (aerial)**, not fibre-route length or latency.
- Never publish real site IDs, coordinates or network topology. Use synthetic data for demos.
