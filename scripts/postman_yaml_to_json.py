"""Convert the Postman collection from Postman's local YAML format to JSON.

Postman saves collections in the postman/ folder as one YAML file per request.
Newman (Postman's command-line runner, used in CI) only reads the classic
Collection v2.1 JSON format. This script converts the YAML files so the same
collection runs in GitHub Actions, without keeping a second copy by hand.

Usage:
    python scripts/postman_yaml_to_json.py
Creates:
    build/postman/collection.json
    build/postman/environment.json
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COLLECTION_DIR = ROOT / "postman" / "collections" / "Automation Exercise API"
ENVIRONMENT_FILE = ROOT / "postman" / "environments" / "Automation Exercise.environment.yaml"
OUTPUT_DIR = ROOT / "build" / "postman"

SCRIPT_EVENTS = {"beforeRequest": "prerequest", "afterResponse": "test"}


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def definition_of(folder):
    path = folder / ".resources" / "definition.yaml"
    return load_yaml(path) if path.exists() else {}


def convert_url(raw):
    """Split '{{baseUrl}}/api/path?a=b' into Postman's URL object."""
    base, _, query = raw.partition("?")
    host, _, path = base.partition("/")
    url = {"raw": raw, "host": [host], "path": [p for p in path.split("/") if p]}
    if query:
        url["query"] = [
            {"key": k, "value": v}
            for k, _, v in (pair.partition("=") for pair in query.split("&"))
        ]
    return url


def convert_request(path):
    data = load_yaml(path)
    request = {
        "method": data["method"],
        "header": [],
        "url": convert_url(data["url"]),
        "description": data.get("description", ""),
    }
    body = data.get("body")
    if body and body.get("type") == "urlencoded":
        request["body"] = {
            "mode": "urlencoded",
            "urlencoded": [
                {"key": k, "value": "" if v is None else str(v), "type": "text"}
                for k, v in (body.get("content") or {}).items()
            ],
        }
    item = {"name": path.name.replace(".request.yaml", ""), "request": request}
    events = [
        {
            "listen": SCRIPT_EVENTS[script["type"]],
            "script": {"type": "text/javascript", "exec": script["code"].split("\n")},
        }
        for script in data.get("scripts", [])
        if script.get("type") in SCRIPT_EVENTS
    ]
    if events:
        item["event"] = events
    return data.get("order", 0), item


def convert_folder(folder):
    entries = [convert_request(p) for p in folder.glob("*.request.yaml")]
    for sub in folder.iterdir():
        if sub.is_dir() and not sub.name.startswith("."):
            definition = definition_of(sub)
            entries.append((
                definition.get("order", 0),
                {
                    "name": sub.name,
                    "description": definition.get("description", ""),
                    "item": convert_folder(sub),
                },
            ))
    return [item for _, item in sorted(entries, key=lambda e: e[0])]


def main():
    definition = definition_of(COLLECTION_DIR)
    collection = {
        "info": {
            "name": COLLECTION_DIR.name,
            "description": definition.get("description", ""),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": convert_folder(COLLECTION_DIR),
        "variable": [
            {"key": k, "value": "" if v is None else str(v)}
            for k, v in (definition.get("variables") or {}).items()
        ],
    }

    env_data = load_yaml(ENVIRONMENT_FILE)
    environment = {
        "name": env_data.get("name", "environment"),
        "values": [
            {"key": v["key"], "value": str(v.get("value", "")), "enabled": True}
            for v in env_data.get("values", [])
        ],
        "_postman_variable_scope": "environment",
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "collection.json").write_text(json.dumps(collection, indent=2), encoding="utf-8")
    (OUTPUT_DIR / "environment.json").write_text(json.dumps(environment, indent=2), encoding="utf-8")

    count = sum(len(folder["item"]) for folder in collection["item"])
    print(f"Converted {count} requests to {OUTPUT_DIR}")
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
