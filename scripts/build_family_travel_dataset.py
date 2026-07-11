#!/usr/bin/env python3
"""Build deterministic CSV and CSVW distributions from the canonical JSON dataset."""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATASETS = ROOT / "datasets"
SOURCE = DATASETS / "family-travel-missions.json"
CSV_PATH = DATASETS / "family-travel-missions.csv"
CSVW_PATH = DATASETS / "family-travel-missions.csv-metadata.json"
DCAT_PATH = DATASETS / "family-travel-missions.dcat.jsonld"
CSV_URL = "https://alice51849.github.io/ios-app-guide/data/family-travel-missions.csv"
LANDING_URL = (
    "https://alice51849.github.io/ios-app-guide/data/family-travel-missions.html"
)

FIELDNAMES = [
    "scenario_id",
    "scenario_name_en",
    "scenario_name_zh_hant",
    "target_id",
    "target_en",
    "target_zh_hant",
    "participation_mode_id",
    "participation_mode_name_en",
    "participation_mode_name_zh_hant",
    "prompt_en",
    "prompt_zh_hant",
    "stationary_required",
    "photo_task_allowed",
    "driver_interaction_allowed",
    "adult_supervision_required",
    "skip_allowed",
    "safety_boundary_en",
    "safety_boundary_zh_hant",
    "official_reference_ids",
]

DESCRIPTIONS = {
    "scenario_id": "Stable kebab-case scenario identifier.",
    "scenario_name_en": "Scenario name in English.",
    "scenario_name_zh_hant": "Scenario name in Traditional Chinese.",
    "target_id": "Stable kebab-case target identifier within the scenario.",
    "target_en": "Observation target in English.",
    "target_zh_hant": "Observation target in Traditional Chinese.",
    "participation_mode_id": "Stable non-age, non-ability participation-mode identifier.",
    "participation_mode_name_en": "Participation-mode name in English.",
    "participation_mode_name_zh_hant": "Participation-mode name in Traditional Chinese.",
    "prompt_en": "Complete prompt in English.",
    "prompt_zh_hant": "Complete prompt in Traditional Chinese.",
    "stationary_required": "Whether the prompt must be used while safely stationary or seated.",
    "photo_task_allowed": "Whether the taxonomy permits a photo task; always false.",
    "driver_interaction_allowed": "Whether a driver may interact with the prompt; always false.",
    "adult_supervision_required": "Whether a supervising adult is required; always true.",
    "skip_allowed": "Whether the participant may always skip the prompt; always true.",
    "safety_boundary_en": "Scenario-specific safety boundary in English.",
    "safety_boundary_zh_hant": "Scenario-specific safety boundary in Traditional Chinese.",
    "official_reference_ids": "Pipe-delimited IDs of relevant official safety references.",
}


def load_dataset() -> dict:
    return json.loads(SOURCE.read_text(encoding="utf-8"))


def rows(dataset: dict) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []
    for scenario in dataset["scenarios"]:
        for target in scenario["targets"]:
            for mode in dataset["participationModes"]:
                output.append(
                    {
                        "scenario_id": scenario["id"],
                        "scenario_name_en": scenario["name"]["en"],
                        "scenario_name_zh_hant": scenario["name"]["zh-Hant"],
                        "target_id": target["id"],
                        "target_en": target["text"]["en"],
                        "target_zh_hant": target["text"]["zh-Hant"],
                        "participation_mode_id": mode["id"],
                        "participation_mode_name_en": mode["name"]["en"],
                        "participation_mode_name_zh_hant": mode["name"]["zh-Hant"],
                        "prompt_en": mode["promptTemplate"]["en"].format(
                            target=target["text"]["en"]
                        ),
                        "prompt_zh_hant": mode["promptTemplate"]["zh-Hant"].format(
                            target=target["text"]["zh-Hant"]
                        ),
                        "stationary_required": str(
                            scenario["stationaryRequired"]
                        ).lower(),
                        "photo_task_allowed": str(
                            scenario["photoTaskAllowed"]
                        ).lower(),
                        "driver_interaction_allowed": str(
                            scenario["driverInteractionAllowed"]
                        ).lower(),
                        "adult_supervision_required": str(
                            scenario["adultSupervisionRequired"]
                        ).lower(),
                        "skip_allowed": str(scenario["skipAllowed"]).lower(),
                        "safety_boundary_en": scenario["safetyBoundary"]["en"],
                        "safety_boundary_zh_hant": scenario["safetyBoundary"]["zh-Hant"],
                        "official_reference_ids": "|".join(
                            scenario["officialReferenceIds"]
                        ),
                    }
                )
    return output


def render_csv(dataset: dict) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDNAMES, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows(dataset))
    return stream.getvalue()


def csvw_metadata(dataset: dict) -> dict:
    boolean_fields = {
        "stationary_required",
        "photo_task_allowed",
        "driver_interaction_allowed",
        "adult_supervision_required",
        "skip_allowed",
    }
    columns = []
    for field in FIELDNAMES:
        column = {
            "name": field,
            "titles": [field, field.replace("_", " ")],
            "dc:description": DESCRIPTIONS[field],
            "datatype": "boolean" if field in boolean_fields else "string",
            "required": True,
        }
        if field == "official_reference_ids":
            column["separator"] = "|"
            column["required"] = False
        elif field.endswith("_en"):
            column["lang"] = "en"
        elif field.endswith("_zh_hant"):
            column["lang"] = "zh-Hant"
        columns.append(column)
    return {
        "@context": "http://www.w3.org/ns/csvw",
        "url": CSV_URL,
        "dc:title": dataset["name"],
        "dc:description": dataset["description"],
        "dc:license": dataset["license"],
        "dc:modified": dataset["dateModified"],
        "dialect": {
            "encoding": "utf-8",
            "header": True,
            "lineTerminators": ["\n"],
        },
        "tableSchema": {
            "columns": columns,
            "primaryKey": [
                "scenario_id",
                "target_id",
                "participation_mode_id",
            ],
        },
    }


def render_csvw(dataset: dict) -> str:
    return json.dumps(csvw_metadata(dataset), ensure_ascii=False, indent=2) + "\n"


def dcat_metadata(dataset: dict) -> dict:
    def language_map(values: dict) -> list[dict[str, str]]:
        return [
            {"@value": values[locale], "@language": locale}
            for locale in dataset["languages"]
        ]

    return {
        "@context": {
            "dcat": "http://www.w3.org/ns/dcat#",
            "dct": "http://purl.org/dc/terms/",
            "schema": "https://schema.org/",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "@id": f"{LANDING_URL}#dataset",
        "@type": "dcat:Dataset",
        "dct:title": language_map(dataset["nameLocalized"]),
        "dct:description": language_map(dataset["descriptionLocalized"]),
        "dct:identifier": dataset["identifier"],
        "dct:publisher": {
            "@type": "schema:Organization",
            "schema:name": dataset["creator"],
        },
        "dct:license": {"@id": dataset["license"]},
        "dct:issued": {
            "@value": dataset["dateCreated"],
            "@type": "xsd:date",
        },
        "dct:modified": {
            "@value": dataset["dateModified"],
            "@type": "xsd:date",
        },
        "dct:language": dataset["languages"],
        "dcat:keyword": dataset["keywords"],
        "dcat:landingPage": {"@id": LANDING_URL},
        "dct:conformsTo": [
            {
                "@id": (
                    "https://alice51849.github.io/ios-app-guide/data/"
                    "family-travel-missions.schema.json"
                )
            },
            {
                "@id": (
                    "https://alice51849.github.io/ios-app-guide/data/"
                    "family-travel-missions.csv-metadata.json"
                )
            },
        ],
        "dct:relation": [
            {"@id": resource["url"]} for resource in dataset["relatedResources"]
        ],
        "dcat:distribution": [
            {
                "@id": (
                    "https://alice51849.github.io/ios-app-guide/data/"
                    "family-travel-missions.json"
                ),
                "@type": "dcat:Distribution",
                "dct:title": "Nested bilingual JSON distribution",
                "dct:format": "JSON",
                "dcat:mediaType": {
                    "@id": (
                        "https://www.iana.org/assignments/media-types/"
                        "application/json"
                    )
                },
                "dcat:downloadURL": {"@id": dataset["identifier"]},
                "dcat:accessURL": {"@id": LANDING_URL},
            },
            {
                "@id": CSV_URL,
                "@type": "dcat:Distribution",
                "dct:title": "Flat UTF-8 CSV distribution",
                "dct:format": "CSV",
                "dcat:mediaType": {
                    "@id": "https://www.iana.org/assignments/media-types/text/csv"
                },
                "dcat:downloadURL": {"@id": CSV_URL},
                "dcat:accessURL": {"@id": LANDING_URL},
            },
        ],
    }


def render_dcat(dataset: dict) -> str:
    return json.dumps(dcat_metadata(dataset), ensure_ascii=False, indent=2) + "\n"


def check_or_write(path: Path, expected: str, check: bool) -> bool:
    if check:
        return path.exists() and path.read_text(encoding="utf-8") == expected
    path.write_text(expected, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if committed generated files differ from canonical JSON.",
    )
    args = parser.parse_args()
    dataset = load_dataset()
    results = [
        check_or_write(CSV_PATH, render_csv(dataset), args.check),
        check_or_write(CSVW_PATH, render_csvw(dataset), args.check),
        check_or_write(DCAT_PATH, render_dcat(dataset), args.check),
    ]
    if not all(results):
        print("Generated family-travel distributions are stale.")
        return 1
    print(f"{'Checked' if args.check else 'Built'} {len(rows(dataset))} CSV records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
