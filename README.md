# CERN Open Data Collector

A lightweight Python data-collection project that retrieves public dataset metadata from the **CERN Open Data Portal** and converts it into a clean, reusable CSV dataset.

## Problem statement

CERN publishes datasets produced by multiple physics experiments. While these records can be browsed individually through the portal, manually assembling a consistent list of dataset titles, experiments, years, descriptions, and links is time-consuming for small exploratory analyses. Researchers and students may need a simple tabular export to filter available datasets, compare a selected sample, or start reproducible analysis in Python.

**Objective:** Collect a limited sample of public *dataset metadata* through the CERN Open Data API, normalize selected fields, and export them to CSV without downloading large particle-physics files.

## What it does

- Retrieves up to 100 dataset records per run from the public REST API.
- Optionally filters records by keyword or experiment.
- Extracts record identifiers, titles, experiments, years, descriptions, and record URLs.
- Cleans text, handles missing fields, and removes duplicate record identifiers with Pandas.
- Exports the result as CSV and prints summary counts for experiments and years.

## Technologies

**Python · Requests · Pandas · REST API · CSV**

## Getting started

Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the collector:

```bash
python collector.py
```

Optional filters:

```bash
python collector.py --limit 30 --experiment CMS
python collector.py --limit 25 --query Higgs --output higgs_datasets.csv
```

The default output is `cern_datasets.csv` in the project directory.

## Output schema

| Column | Description |
| --- | --- |
| `record_id` | Identifier of the CERN Open Data record |
| `title` | Dataset title |
| `experiment` | Experiment associated with the record |
| `year` | Reported year, when available |
| `description` | Plain-text description or abstract |
| `record_url` | Link to the original portal record |

## Scope and limitations

This project collects **metadata, not collision events or experimental measurements**. It is a small educational data-ingestion and cleaning exercise, not a replacement for the CERN Open Data Portal or a scientific physics analysis. Missing metadata remains missing, and collected samples must not be interpreted as a complete census of CERN data releases. The portal's API structure and fields may change over time.

## Source and attribution

- [CERN Open Data Portal](https://opendata.cern.ch/)
- [Public records API](https://opendata.cern.ch/api/records/)

Dataset ownership, citation requirements, and licences remain with the respective record publishers. Cite original records when reusing their metadata or datasets. Keep API requests small and respect the portal's usage policy.

*Independent educational project; not affiliated with or endorsed by CERN.*
