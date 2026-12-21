"""Convert Postman collections from Postman's local YAML format to JSON.

Postman saves collections in the postman/ folder as one YAML file per request.
Newman (Postman's command-line runner, used in CI) only reads the classic
Collection v2.1 JSON format. This script converts the YAML files so the same
collections run in GitHub Actions, without keeping a second copy by hand.

Usage:
    python scripts/postman_yaml_to_json.py "Restful Booker API" "Restful Booker"
    python scripts/postman_yaml_to_json.py "Automation Exercise API" "Automation Exercise"

The first argument is the collection folder name in postman/collections/,
the second the environment name in postman/environments/.

Creates build/postman/<collection-slug>.collection.json and
        build/postman/<collection-slug>.environment.json
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COLLECTIONS_DIR = ROOT / "postman" / "collections"
ENVIRONMENTS_DIR = ROOT / "postman" / "environments"
OUTPUT_DIR = ROOT / "build" / "postman"

SCRIPT_EVENTS = {"beforeRequest": "prerequest", "afterResponse": "test"}


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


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


def convert_body(body):
    """Support the two body types used in this project: form fields and JSON."""
    if not body:
        return None
    if body.get("type") == "urlencoded":
        return {
            "mode": "urlencoded",
            "urlencoded": [
                {"key": k, "value": "" if v is None else str(v), "type": "text"}
                for k, v in (body.get("content") or {}).items()
            ],
        }
    if body.get("type") == "json":
        return {
            "mode": "raw",
            "raw": body.get("content") or "",
            "options": {"raw": {"language": "json"}},
        }
    raise ValueError(f"Unsupported body type: {body.get('type')}")


def convert_request(path):
    data = load_yaml(path)
    request = {
        "method": data["method"],
        "header": [{"key": k, "value": str(v)} for k, v in (data.get("headers") or {}).items()],
        "url": convert_url(data["url"]),
        "description": data.get("description", ""),
    }
    body = convert_body(data.get("body"))
    if body:
        request["body"] = body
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


def count_requests(items):
    return sum(count_requests(i["item"]) if "item" in i else 1 for i in items)


def main(collection_name, environment_name):
    collection_dir = COLLECTIONS_DIR / collection_name
    environment_file = ENVIRONMENTS_DIR / f"{environment_name}.environment.yaml"
    if not collection_dir.is_dir():
        sys.exit(f"Collection folder not found: {collection_dir}")
    if not environment_file.is_file():
        sys.exit(f"Environment file not found: {environment_file}")

    definition = definition_of(collection_dir)
    collection = {
        "info": {
            "name": collection_name,
            "description": definition.get("description", ""),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": convert_folder(collection_dir),
        "variable": [
            {"key": k, "value": "" if v is None else str(v)}
            for k, v in (definition.get("variables") or {}).items()
        ],
    }

    env_data = load_yaml(environment_file)
    environment = {
        "name": env_data.get("name", environment_name),
        "values": [
            {"key": v["key"], "value": str(v.get("value", "")), "enabled": True}
            for v in env_data.get("values", [])
        ],
        "_postman_variable_scope": "environment",
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    name = slug(collection_name)
    (OUTPUT_DIR / f"{name}.collection.json").write_text(json.dumps(collection, indent=2), encoding="utf-8")
    (OUTPUT_DIR / f"{name}.environment.json").write_text(json.dumps(environment, indent=2), encoding="utf-8")

    count = count_requests(collection["item"])
    print(f"Converted {count} requests from '{collection_name}' to {OUTPUT_DIR}/{name}.*.json")
    return 0 if count else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Usage: python scripts/postman_yaml_to_json.py "<collection folder>" "<environment name>"')
    sys.exit(main(sys.argv[1], sys.argv[2]))
