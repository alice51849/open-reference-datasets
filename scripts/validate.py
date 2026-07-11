#!/usr/bin/env python3
"""Validate structure, safety invariants and generated family-travel distributions."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError


ROOT = Path(__file__).resolve().parents[1]
DATASETS = ROOT / "datasets"
sys.path.insert(0, str(ROOT / "scripts"))

from build_family_travel_dataset import (  # noqa: E402
    CSV_PATH,
    CSVW_PATH,
    DCAT_PATH,
    FIELDNAMES,
    SOURCE,
    render_csv,
    render_csvw,
    render_dcat,
)


SCHEMA_PATH = DATASETS / "family-travel-missions.schema.json"
README_PATH = ROOT / "README.md"
DICTIONARY_PATH = ROOT / "DATA_DICTIONARY.md"
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
EXPECTED_SCENARIOS = 12
EXPECTED_TARGETS = 84
EXPECTED_MODES = 3
EXPECTED_RECORDS = 252


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    require(isinstance(data, dict), f"{path.name} must contain one JSON object")
    return data


def localized(value: object, path: str) -> None:
    require(isinstance(value, dict), f"{path} must be an object")
    require(set(value) == {"en", "zh-Hant"}, f"{path} must contain en and zh-Hant")
    for locale, text in value.items():
        require(isinstance(text, str) and text.strip(), f"{path}.{locale} must be text")


def unique_ids(items: list[dict], path: str) -> set[str]:
    ids: list[str] = []
    for index, item in enumerate(items):
        identifier = item.get("id")
        require(
            isinstance(identifier, str) and ID_PATTERN.fullmatch(identifier) is not None,
            f"{path}[{index}].id must be lowercase kebab-case",
        )
        ids.append(identifier)
    require(len(ids) == len(set(ids)), f"{path} contains duplicate IDs")
    return set(ids)


def validate_dataset(dataset: dict) -> None:
    require(dataset["languages"] == ["en", "zh-Hant"], "languages must use BCP 47 tags")
    localized(dataset["nameLocalized"], "nameLocalized")
    localized(dataset["descriptionLocalized"], "descriptionLocalized")
    localized(dataset["methodology"], "methodology")
    localized(dataset["limitations"], "limitations")

    privacy = dataset["privacyDesign"]
    for field in (
        "accountRequired",
        "personalDataRequested",
        "photoTasksIncluded",
        "locationDataRequested",
        "itineraryDataRequested",
        "completionTrackingIncluded",
    ):
        require(privacy[field] is False, f"privacyDesign.{field} must be false")
    require(
        set(privacy["prohibitedFields"])
        >= {
            "name",
            "age",
            "destination",
            "precise_location",
            "photo",
            "itinerary",
            "completion_record",
        },
        "privacyDesign.prohibitedFields is incomplete",
    )

    resources = dataset["relatedResources"]
    unique_ids(resources, "relatedResources")
    for index, resource in enumerate(resources):
        localized(resource["name"], f"relatedResources[{index}].name")
        require(
            resource["url"].startswith("https://")
            and "apps.apple.com" not in resource["url"],
            "related resources must be HTTPS and must not contain an App Store CTA",
        )

    references = dataset["officialReferences"]
    reference_ids = unique_ids(references, "officialReferences")
    reference_by_id = {reference["id"]: reference for reference in references}
    for index, reference in enumerate(references):
        require(
            reference["url"].startswith("https://"),
            f"officialReferences[{index}].url must use HTTPS",
        )
        require(
            isinstance(reference["supports"], list) and reference["supports"],
            f"officialReferences[{index}].supports must not be empty",
        )

    modes = dataset["participationModes"]
    require(len(modes) == EXPECTED_MODES, f"expected {EXPECTED_MODES} modes")
    unique_ids(modes, "participationModes")
    for index, mode in enumerate(modes):
        localized(mode["name"], f"participationModes[{index}].name")
        localized(mode["promptTemplate"], f"participationModes[{index}].promptTemplate")
        require(mode["ageBand"] is None, "participation modes must not use age bands")
        require(mode["abilityLevel"] is None, "participation modes must not use levels")
        for locale, template in mode["promptTemplate"].items():
            require(
                template.count("{target}") == 1,
                f"participationModes[{index}].promptTemplate.{locale} needs one target",
            )

    scenarios = dataset["scenarios"]
    require(len(scenarios) == EXPECTED_SCENARIOS, f"expected {EXPECTED_SCENARIOS} scenarios")
    scenario_ids = unique_ids(scenarios, "scenarios")
    target_count = 0
    flat_keys: set[tuple[str, str, str]] = set()
    for scenario_index, scenario in enumerate(scenarios):
        path = f"scenarios[{scenario_index}]"
        localized(scenario["name"], f"{path}.name")
        localized(scenario["safetyBoundary"], f"{path}.safetyBoundary")
        require(scenario["stationaryRequired"] is True, f"{path} must require stationary use")
        require(scenario["photoTaskAllowed"] is False, f"{path} must prohibit photo tasks")
        require(
            scenario["driverInteractionAllowed"] is False,
            f"{path} must prohibit driver interaction",
        )
        require(
            scenario["adultSupervisionRequired"] is True,
            f"{path} must require adult supervision",
        )
        require(scenario["skipAllowed"] is True, f"{path} must remain skippable")
        unknown_refs = set(scenario["officialReferenceIds"]) - reference_ids
        require(not unknown_refs, f"{path} has unknown references: {sorted(unknown_refs)}")

        targets = scenario["targets"]
        require(len(targets) == 7, f"{path} must contain seven targets")
        target_ids = unique_ids(targets, f"{path}.targets")
        target_count += len(targets)
        for target_index, target in enumerate(targets):
            localized(target["text"], f"{path}.targets[{target_index}].text")
            for mode in modes:
                key = (scenario["id"], target["id"], mode["id"])
                require(key not in flat_keys, f"duplicate flat key: {key}")
                flat_keys.add(key)
        require(len(target_ids) == 7, f"{path} target IDs must be unique")

    require(target_count == EXPECTED_TARGETS, f"expected {EXPECTED_TARGETS} targets")
    require(len(flat_keys) == EXPECTED_RECORDS, f"expected {EXPECTED_RECORDS} flat records")
    require(dataset["scope"]["scenarioCount"] == len(scenarios), "scenario count drift")
    require(dataset["scope"]["targetCount"] == target_count, "target count drift")
    require(dataset["scope"]["participationModeCount"] == len(modes), "mode count drift")
    require(dataset["scope"]["flatRecordCount"] == len(flat_keys), "record count drift")

    for reference_id, reference in reference_by_id.items():
        for scenario_id in reference["supports"]:
            require(scenario_id in scenario_ids, f"{reference_id} supports unknown {scenario_id}")
            scenario = next(item for item in scenarios if item["id"] == scenario_id)
            require(
                reference_id in scenario["officialReferenceIds"],
                f"{reference_id} and {scenario_id} must reference each other",
            )
    for scenario in scenarios:
        for reference_id in scenario["officialReferenceIds"]:
            require(
                scenario["id"] in reference_by_id[reference_id]["supports"],
                f"{scenario['id']} and {reference_id} must reference each other",
            )

    road = next(item for item in scenarios if item["id"] == "road-trip")
    require(
        "driver never" in road["safetyBoundary"]["en"].lower()
        and "駕駛絕不" in road["safetyBoundary"]["zh-Hant"],
        "road-trip boundary must explicitly exclude the driver",
    )
    airport = next(item for item in scenarios if item["id"] == "airport")
    require(
        "never ask for photos" in airport["safetyBoundary"]["en"].lower(),
        "airport boundary must explicitly prohibit photos",
    )


def validate_schema(schema: dict, dataset: dict) -> None:
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as error:
        raise ValueError(f"invalid JSON Schema: {error.message}") from error
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(dataset), key=lambda error: list(error.path))
    if errors:
        first = errors[0]
        location = ".".join(str(part) for part in first.absolute_path) or "<root>"
        raise ValueError(f"JSON Schema rejected {location}: {first.message}")
    require(
        schema["$schema"] == "https://json-schema.org/draft/2020-12/schema",
        "schema must use JSON Schema 2020-12",
    )
    require(
        schema["$id"]
        == "https://alice51849.github.io/ios-app-guide/data/family-travel-missions.schema.json",
        "schema canonical ID is incorrect",
    )
    require(
        schema["properties"]["scenarios"]["minItems"] == EXPECTED_SCENARIOS
        and schema["properties"]["scenarios"]["maxItems"] == EXPECTED_SCENARIOS,
        "schema scenario cardinality is incorrect",
    )
    scenario = schema["$defs"]["scenario"]["properties"]
    require(scenario["photoTaskAllowed"]["const"] is False, "schema must prohibit photo tasks")
    require(
        scenario["driverInteractionAllowed"]["const"] is False,
        "schema must prohibit driver interaction",
    )


def validate_distributions(dataset: dict) -> None:
    require(CSV_PATH.read_text(encoding="utf-8") == render_csv(dataset), "CSV is stale")
    require(CSVW_PATH.read_text(encoding="utf-8") == render_csvw(dataset), "CSVW is stale")
    require(DCAT_PATH.read_text(encoding="utf-8") == render_dcat(dataset), "DCAT is stale")
    rows = list(csv.DictReader(io.StringIO(CSV_PATH.read_text(encoding="utf-8"))))
    require(len(rows) == EXPECTED_RECORDS, "CSV record count is incorrect")
    require(list(rows[0]) == FIELDNAMES, "CSV columns are incorrect")
    keys = {
        (row["scenario_id"], row["target_id"], row["participation_mode_id"])
        for row in rows
    }
    require(len(keys) == EXPECTED_RECORDS, "CSV primary key is not unique")
    require(
        all(row["photo_task_allowed"] == "false" for row in rows),
        "CSV must prohibit photo tasks",
    )
    require(
        all(row["driver_interaction_allowed"] == "false" for row in rows),
        "CSV must prohibit driver interaction",
    )
    for field in (
        "stationary_required",
        "photo_task_allowed",
        "driver_interaction_allowed",
        "adult_supervision_required",
        "skip_allowed",
    ):
        require(
            all(row[field] in {"true", "false"} for row in rows),
            f"CSV {field} values are not valid xsd:boolean lexical forms",
        )

    csvw = load_json(CSVW_PATH)
    columns = [column["name"] for column in csvw["tableSchema"]["columns"]]
    require(columns == FIELDNAMES, "CSVW columns do not match CSV")
    require(
        all(column["name"] in column["titles"] for column in csvw["tableSchema"]["columns"]),
        "CSVW titles must include the literal CSV header",
    )
    require(
        all(
            "dc:description" in column and "description" not in column
            for column in csvw["tableSchema"]["columns"]
        ),
        "CSVW descriptions must use a JSON-LD common property",
    )
    require(
        csvw["tableSchema"]["primaryKey"]
        == ["scenario_id", "target_id", "participation_mode_id"],
        "CSVW primary key is incorrect",
    )
    dcat = load_json(DCAT_PATH)
    require(dcat["@type"] == "dcat:Dataset", "DCAT root type is incorrect")
    require(len(dcat["dcat:distribution"]) == 2, "DCAT distributions are incomplete")
    require(
        {item["dcat:mediaType"]["@id"] for item in dcat["dcat:distribution"]}
        == {
            "https://www.iana.org/assignments/media-types/application/json",
            "https://www.iana.org/assignments/media-types/text/csv",
        },
        "DCAT media types are incorrect",
    )


def validate_documentation() -> None:
    readme = README_PATH.read_text(encoding="utf-8")
    dictionary = DICTIONARY_PATH.read_text(encoding="utf-8")
    for filename in (
        "family-travel-missions.json",
        "family-travel-missions.csv",
        "family-travel-missions.schema.json",
        "family-travel-missions.csv-metadata.json",
        "family-travel-missions.dcat.jsonld",
    ):
        require(filename in readme, f"README does not link {filename}")
    require("252 records" in dictionary, "data dictionary record count is missing")
    require("driver interaction" in dictionary.lower(), "data dictionary safety note is missing")


def check_url(url: str) -> None:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "open-reference-datasets-link-check/1.0 (+https://github.com/alice51849/open-reference-datasets)"
        },
    )
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                require(response.status < 400, f"{url} returned HTTP {response.status}")
                return
        except urllib.error.HTTPError as error:
            if error.code in {403, 405, 429}:
                return
            last_error = error
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
        if attempt < 2:
            time.sleep(2**attempt)
    raise ValueError(f"unreachable URL {url}: {last_error}")


def validate_links(dataset: dict) -> None:
    urls = {
        item["url"]
        for key in ("relatedResources", "officialReferences")
        for item in dataset[key]
    }
    for url in sorted(urls):
        check_url(url)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--links", action="store_true", help="Check external reference URLs.")
    args = parser.parse_args()
    dataset = load_json(SOURCE)
    schema = load_json(SCHEMA_PATH)
    validate_dataset(dataset)
    validate_schema(schema, dataset)
    validate_distributions(dataset)
    validate_documentation()
    if args.links:
        validate_links(dataset)
    print(
        f"Validated {EXPECTED_SCENARIOS} scenarios, {EXPECTED_TARGETS} targets and "
        f"{EXPECTED_RECORDS} CSV records."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, TypeError, ValueError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
