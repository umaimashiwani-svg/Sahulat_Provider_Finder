# Sahulat Provider Finder 🔍

**Saylani IT FemHack 2026 · AI & Data Science — Python Tool · Basic Batch 16**

A simple Python tool that helps a user find service providers by choosing a
**service** and an **area**. It reads the supplied synthetic hackathon CSV
files, joins them on `service_id`, shows matching provider cards, and lets the
user download the filtered results as a CSV file.

> **Data note:** all providers, services, ratings, prices and areas come from
> the supplied **synthetic** dataset. These are not real provider listings,
> and no provider information is invented by the application.

---

## Table of contents

- [1. Introduction](#1-introduction)
- [2. Problem Statement](#2-problem-statement)
- [3. Project Objectives](#3-project-objectives)
- [4. Main Features](#4-main-features)
- [5. Technologies Used](#5-technologies-used)
- [6. How the Application Works](#6-how-the-application-works)
- [7. Project Folder Structure](#7-project-folder-structure)
- [8. Installation (Windows)](#8-installation-windows)
- [9. Running the Streamlit App](#9-running-the-streamlit-app)
- [10. How Provider Matching Works](#10-how-provider-matching-works)
- [11. Dataset Explanation](#11-dataset-explanation)
- [12. Testing Information](#12-testing-information)
- [13. Limitations and Future Improvements](#13-limitations-and-future-improvements)
- [14. AI Tools Declaration](#14-ai-tools-declaration)
- [15. Author and Project Information](#15-author-and-project-information)

---

## 1. Introduction

Sahulat Provider Finder is a beginner-friendly **Python + Streamlit**
application built for a basic-level hackathon. A user selects a service (for
example, *Plumber*) and an area (for example, *Clifton*), optionally applies
minimum rating and experience filters, and sees the providers that match in
the supplied CSV dataset. The matching rows can then be downloaded as CSV.

The project uses **CSV only** for input data and output export. It does not
use external APIs, paid services, databases or JSON files.

---

## 2. Problem Statement

Information about local service providers is often scattered and hard to
compare. A user needs a quick way to answer: *"Which providers offer the
service I need, in my area, with acceptable rating and experience?"*

This app solves that by combining two supplied CSV tables into one search
screen and showing only records that actually exist in the dataset.

---

## 3. Project Objectives

- Load `providers.csv` and `services.csv` safely, without crashing on bad input.
- Join `providers.service_id` with `services.service_id`.
- Match the selected service name and the **exact area token** from
  `areas_served`.
- Show real values from the dataset: rating, experience, verified status and
  PKR price ranges.
- Provide minimum rating and minimum experience filters.
- Display matching providers as cards and allow the filtered rows to be
  exported as CSV.
- Handle missing files, empty data, invalid selections and no-match searches
  with clear messages.
- Never invent providers, ratings, prices, availability, reviews or bookings.

---

## 4. Main Features

| Feature | What it does |
|---|---|
| 📂 Safe CSV loading | Reads both CSV files and returns a clear status if a file is missing, empty or unreadable |
| 🔗 Service join | Connects providers to services using `service_id` |
| 🔍 Real dropdowns | Service and area choices come from the CSV data; "Type my own..." keeps free-text input |
| 🎯 Exact matching | Service name equality and exact semicolon-separated area tokens |
| ⭐ Optional filters | Minimum rating and minimum years of experience, based on real columns |
| 🧾 Result summary | Shows the number of matches, chosen service and chosen area |
| 🃏 Provider cards | Name, service, verified badge, rating, experience, ID, PKR price range and area chips |
| 📥 CSV export | Downloads the actual filtered rows as `sahulat_matching_providers.csv` |
| ⚠️ Safe messages | Clear states for missing data, invalid input and no results |
| 📱 Responsive design | Card grid adapts to desktop and mobile screens |

---

## 5. Technologies Used

| Technology | Version | Role in this project |
|---|---|---|
| Python | 3.9+ (tested on 3.15) | Main programming language |
| Streamlit | 1.66.1 | Web interface, forms, cards and download button |
| pandas | 3.1.0 | CSV reading, join, filtering and export preparation |
| CSV | — | Input data format and filtered results export |
| Python `unittest` | standard library | Automated tests |
| Streamlit AppTest | included with Streamlit | UI-level checks |

No external APIs, paid services, databases or JSON files are used.

---

## 6. How the Application Works

1. `app.py` starts the Streamlit page and injects one shared CSS block.
2. `data_loader.py` reads `data/providers.csv` and `data/services.csv` safely.
   Problems are reported as statuses instead of crashing the app.
3. `merge_service_details()` joins the two tables on `service_id`, adding
   `service_name`, `min_price_pkr` and `max_price_pkr` to each provider row.
4. Real service names and area tokens are collected from the loaded data to
   build the dropdown options.
5. The user chooses a service and area, optionally sets the two sliders, and
   presses **Search Provider**.
6. `matching.py` filters the joined data by service and exact area token.
7. The rating and experience sliders are applied to those matches.
8. The app shows a summary, provider cards and a results table, and offers a
   CSV download of the filtered rows.

A step-by-step workflow diagram is available in
[`docs/flowchart.md`](docs/flowchart.md).

---

## 7. Project Folder Structure

```text
sahulat_provider_finder/
├── app.py                 # Streamlit screen, CSS, cards, filters, CSV export
├── data_loader.py         # safe CSV loading + service_id join
├── matching.py            # exact service and area-token filtering
├── requirements.txt       # pinned streamlit and pandas versions
├── README.md              # this file
├── data/
│   ├── providers.csv      # supplied synthetic provider dataset
│   └── services.csv       # supplied synthetic service dataset
├── tests/
│   ├── test_workflow.py   # unittest tests using the real CSVs
│   └── test_cases.md      # documented cases with actual results
├── docs/
│   └── flowchart.md       # Mermaid workflow diagram
└── bookings/              # empty — booking is NOT implemented
```

---

## 8. Installation (Windows)

Open PowerShell in the project folder:

```powershell
cd path\to\sahulat_provider_finder
python -m pip install -r requirements.txt
```

`python -m pip` is used because `pip` may not be on PATH. If the packages are
already installed, the install step can be skipped.

---

## 9. Running the Streamlit App

```powershell
python -m streamlit run app.py
```

Then open the local URL shown in the terminal
(normally **http://localhost:8501**). Stop the app with `Ctrl+C`.

**Using the app**

1. In **Find a provider near you**, select a service and an area from the
   dropdowns, or choose "Type my own..." to enter text.
2. Optionally adjust the minimum rating and minimum experience sliders.
3. Date and time fields may be filled in, but they do not affect matching.
4. Press **Search Provider**.
5. Read the summary and provider cards; expand the table if needed.
6. Press **Download matching providers (CSV)** to save the filtered rows.

Example: `Plumber` + `Clifton` returns providers `P0062`, `P0068`, `P0120`,
`P0159` and `P0176`.

---

## 10. How Provider Matching Works

Matching is implemented in `matching.py` and never creates new records.

1. **Service:** the typed or selected service is trimmed and compared
   case-insensitively with `service_name` from `services.csv`. An exact
   `service_id` (for example `S003`) is also accepted. It is an equality
   match, not a substring match.
2. **Area:** `areas_served` is split on `;`. Each token is trimmed and
   compared case-insensitively with the chosen area as a **whole token**.
   For example, `Nazimabad` does not match `North Nazimabad`.
3. **Invalid input:** a blank selection returns no providers, and the UI
   asks the user to choose a service and an area.
4. **Filters:** after matching, only rows with `rating_avg` and
   `years_experience` at or above the slider values are kept.
5. **Missing values:** blank cells are never filled with invented values;
   they are simply not shown on cards.

---

## 11. Dataset Explanation

Both files are **synthetic hackathon data** supplied with the task.

### `data/providers.csv` — 180 rows

| Column | Meaning |
|---|---|
| `provider_id` | Unique provider ID, e.g. `P0001` |
| `provider_name` | Provider name in the dataset |
| `service_id` | Foreign key to `services.csv` |
| `category` | Home Services, Health, Bills & Top-ups or Education |
| `areas_served` | Areas separated by `;`, e.g. `PECHS;Clifton;DHA` |
| `rating_avg` | Rating value (3.21–4.94 in this dataset) |
| `years_experience` | Years of experience (1–18 in this dataset) |
| `verified` | `True` / `False`, shown as a badge |
| `joined_date` | Date string from the dataset |

### `data/services.csv` — 17 rows

| Column | Meaning |
|---|---|
| `service_id` | Unique service ID, e.g. `S003` |
| `category` | Service category |
| `service_name` | Human-readable service name, e.g. `Plumber` |
| `min_price_pkr` | Minimum price in PKR |
| `max_price_pkr` | Maximum price in PKR |

The two tables are connected by `providers.service_id = services.service_id`.
Both CSV files have no missing cells. Prices shown in the UI come only from
`min_price_pkr` and `max_price_pkr`.

---

## 12. Testing Information

Automated tests are in `tests/test_workflow.py` and use the supplied CSVs.

```powershell
python -m unittest discover -s tests -v
```

**Verified result:** 4 tests run, 4 passed, 0 failed.

| Test | Description | Result |
|---|---|---|
| 1 — Normal | `Plumber` + `Clifton` returns the five expected provider IDs | PASS |
| 2 — Invalid input | Blank and unknown service/area inputs return no rows | PASS |
| 3 — Edge case | Missing/empty CSV statuses; `Nazimabad` differs from `North Nazimabad` | PASS |
| 4 — Filters/export | Rating and experience filters plus CSV export contain only real rows | PASS |

Additional verified checks: Streamlit AppTest confirmed the real form shows
the five provider IDs, the invalid-input and no-results messages, and one CSV
download button. A live headless Streamlit smoke test served the page with
HTTP 200. Full descriptions with inputs, expected results and actual results
are in [`tests/test_cases.md`](tests/test_cases.md).

---

## 13. Limitations and Future Improvements

### Current limitations

- **Booking, payments, WhatsApp messaging, live availability, login and
  reviews are not implemented.**
- Date and time inputs are kept from the original design but do not filter
  results.
- No `provider_availability.csv` was supplied on disk, so availability
  matching cannot be implemented without that official file.
- The dataset is synthetic; results describe that dataset only.
- No JSON files are used or created by the application.
- Setting rating/experience sliders above their minimum values can hide
  providers; reset them to see all matches.

### Possible future improvements

- Add availability matching if the official availability CSV is provided.
- Add a booking workflow that saves requests to CSV (not yet designed or
  implemented).
- Add more optional filters based only on available dataset columns.

These are suggestions only; they are **not** current features.

---

## 14. AI Tools Declaration

AI coding assistance (OpenCode) was used to help write, redesign, document
and test this project. All provider, service, rating, price, verified and area
information shown by the app comes only from the supplied CSV files. No
AI-generated provider records or invented data are included.

---

## 15. Author and Project Information

This is a student project submitted for **Saylani IT FemHack 2026**, AI &
Data Science — Python Tool track (Basic Batch 16). No personal author details
are included in this document.

**Main files for reviewers:** `app.py` (interface), `data_loader.py` (CSV
loading and join), `matching.py` (filtering), `tests/` (verification) and
`docs/flowchart.md` (workflow).
