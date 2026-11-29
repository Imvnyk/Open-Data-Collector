import argparse
import re
from html import unescape
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://opendata.cern.ch/api/records/"


def plain_text(value):
    if isinstance(value, list):
        value = " ".join(str(item) for item in value)
    if isinstance(value, dict):
        value = value.get("value") or value.get("name") or str(value)
    value = unescape(str(value or ""))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value)).strip()


def experiment_name(value):
    if isinstance(value, list):
        return ", ".join(filter(None, (experiment_name(item) for item in value)))
    if isinstance(value, dict):
        return plain_text(value.get("name") or value.get("value") or value.get("experiment"))
    return plain_text(value)


def fetch_records(limit, query, experiment):
    params = {"type": "Dataset", "size": limit}
    if query:
        params["q"] = query
    if experiment:
        params["experiment"] = experiment
    response = requests.get(
        API_URL,
        params=params,
        headers={"Accept": "application/json", "User-Agent": "CERNOpenDataEducationalCollector/1.0"},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    hits = payload.get("hits", [])
    if isinstance(hits, dict):
        hits = hits.get("hits", [])
    if not isinstance(hits, list):
        raise ValueError("Unexpected CERN Open Data API response format")
    return hits


def transform(records):
    rows = []
    for record in records:
        metadata = record.get("metadata") or {}
        identifier = record.get("id") or record.get("recid")
        links = record.get("links") or {}
        rows.append(
            {
                "record_id": identifier,
                "title": plain_text(metadata.get("title")),
                "experiment": experiment_name(metadata.get("experiment")),
                "year": plain_text(
                    metadata.get("year")
                    or metadata.get("date_published")
                    or metadata.get("publication_date")
                    or metadata.get("date_created")
                )[:4],
                "description": plain_text(
                    metadata.get("description") or metadata.get("abstract")
                ),
                "record_url": links.get("html")
                or (f"https://opendata.cern.ch/record/{identifier}" if identifier else ""),
            }
        )
    columns = ["record_id", "title", "experiment", "year", "description", "record_url"]
    frame = pd.DataFrame(rows, columns=columns)
    frame = frame.drop_duplicates(subset=["record_id"])
    frame["year"] = pd.to_numeric(frame["year"], errors="coerce").astype("Int64")
    return frame


def main():
    parser = argparse.ArgumentParser(description="Collect public CERN dataset metadata into a CSV file")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--query", default="")
    parser.add_argument("--experiment", default="")
    parser.add_argument("--output", default="cern_datasets.csv")
    args = parser.parse_args()

    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")

    try:
        records = fetch_records(args.limit, args.query, args.experiment)
        frame = transform(records)
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output, index=False, encoding="utf-8")
        print(f"Collected {len(frame)} dataset records into {output}")
        if not frame.empty:
            print("\nExperiments in this sample:")
            print(frame["experiment"].replace("", "Unknown").value_counts().to_string())
            print("\nPublication years in this sample:")
            print(frame["year"].value_counts(dropna=False).sort_index().to_string())
    except (requests.RequestException, ValueError) as exc:
        raise SystemExit(f"Collection failed: {exc}") from exc


if __name__ == "__main__":
    main()
