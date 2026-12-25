"""Smoke tests for the response mapping engine.

Run with: python -m backend.tests.plugins.test_response_map
"""

from __future__ import annotations

import json
import sys
import time

from backend.plugins.core.options import coerce_options
from backend.plugins.core.response_map import (
    MappingError,
    build_ports,
    fields_from_options,
    normalise_fields,
    resolve_fields,
    run_js_transform,
)

SAMPLE = {
    "station": "north",
    "data": {
        "readings": [
            {"temp": 21.5, "humidity": 40, "ok": True},
            {"temp": 23.0, "humidity": 44, "ok": True},
            {"temp": 26.5, "humidity": 51, "ok": False},
        ],
        "meta": {"updated": "2026-11-08T10:00:00Z", "count": 3},
    },
    "tags": ["a", "b", "c"],
}

PASSED: list[str] = []
FAILED: list[str] = []


def check(name: str, actual, expected) -> None:
    if actual == expected:
        PASSED.append(name)
        print(f"  ok   {name}")
    else:
        FAILED.append(name)
        print(f"  FAIL {name}\n       expected: {expected!r}\n       actual:   {actual!r}")


def check_raises(name: str, fn, contains: str) -> None:
    try:
        fn()
    except MappingError as exc:
        if contains.lower() in str(exc).lower():
            PASSED.append(name)
            print(f"  ok   {name}")
        else:
            FAILED.append(name)
            print(f"  FAIL {name}\n       expected message containing {contains!r}\n       got: {exc}")
    except Exception as exc:  # noqa: BLE001
        FAILED.append(name)
        print(f"  FAIL {name}\n       wrong exception type {type(exc).__name__}: {exc}")
    else:
        FAILED.append(name)
        print(f"  FAIL {name}\n       did not raise")


def test_scalar_and_nested() -> None:
    print("\nscalar + nested paths")
    fields = normalise_fields([
        {"name": "station", "path": "station", "type": "text"},
        {"name": "updated", "path": "data.meta.updated", "type": "text"},
        {"name": "first_temp", "path": "data.readings[0].temp", "type": "number"},
    ])
    ports, errors = resolve_fields(SAMPLE, fields)
    check("nested text", ports["station"], "north")
    check("deep text", ports["updated"], "2026-11-08T10:00:00Z")
    check("indexed number", ports["first_temp"], 21.5)
    check("no errors", errors, {})


def test_array_fanout() -> None:
    print("\narray fan-out")
    fields = normalise_fields([
        {"name": "series", "path": "data.readings[*].temp", "type": "array"},
        {"name": "hottest", "path": "data.readings[*].temp", "type": "number", "reduce": "max"},
        {"name": "coldest", "path": "data.readings[*].temp", "type": "number", "reduce": "min"},
        {"name": "total", "path": "data.readings[*].temp", "type": "number", "reduce": "sum"},
        {"name": "mean", "path": "data.readings[*].temp", "type": "number", "reduce": "average"},
        {"name": "how_many", "path": "data.readings[*]", "type": "integer", "reduce": "count"},
        {"name": "tags_joined", "path": "tags[*]", "type": "text", "reduce": "join"},
        {"name": "tags", "path": "tags[*]", "type": "array"},
    ])
    ports, errors = resolve_fields(SAMPLE, fields)
    check("series stays an array", ports["series"], [21.5, 23.0, 26.5])
    check("reduce max", ports["hottest"], 26.5)
    check("reduce min", ports["coldest"], 21.5)
    check("reduce sum", ports["total"], 71.0)
    check("reduce average", ports["mean"], 71.0 / 3)
    check("reduce count", ports["how_many"], 3)
    check("reduce join", ports["tags_joined"], "a, b, c")
    check("plain array", ports["tags"], ["a", "b", "c"])
    check("no errors", errors, {})


def test_map_step() -> None:
    print("\nper-item map step")
    fields = normalise_fields([
        {"name": "temps", "path": "data.readings[*]", "map": "temp", "type": "array"},
        {"name": "humid", "path": "data.readings[*]", "map": "humidity", "type": "number", "reduce": "max"},
    ])
    ports, errors = resolve_fields(SAMPLE, fields)
    check("map to series", ports["temps"], [21.5, 23.0, 26.5])
    check("map then reduce", ports["humid"], 51)
    check("no errors", errors, {})


def test_type_coercion() -> None:
    print("\ntype coercion")
    fields = normalise_fields([
        {"name": "count_text", "path": "data.meta.count", "type": "text"},
        {"name": "count_int", "path": "data.meta.count", "type": "integer"},
        {"name": "ok_flag", "path": "data.readings[0].ok", "type": "boolean"},
        {"name": "whole", "path": "data.readings[0].temp", "type": "integer"},
    ])
    ports, errors = resolve_fields(SAMPLE, fields)
    check("number to text", ports["count_text"], "3")
    check("number to integer", ports["count_int"], 3)
    check("bool passthrough", ports["ok_flag"], True)
    check("fractional to integer errors", "whole" in errors, True)
    check("good ports survive bad one", ports["count_int"], 3)


def test_validation() -> None:
    fields = normalise_fields([{"name": "text", "type": "string"}, {"name": "nothing", "type": "null"}])
    check("older JSON tree mappings are readable", [field["type"] for field in fields], ["text", "json"])
    print("\nvalidation")
    check_raises("duplicate names", lambda: normalise_fields([
        {"name": "a", "path": "x"}, {"name": "a", "path": "y"},
    ]), "both named")
    check_raises("bad port name", lambda: normalise_fields([
        {"name": "has space", "path": "x"},
    ]), "not a valid port name")
    check_raises("unknown type", lambda: normalise_fields([
        {"name": "a", "path": "x", "type": "floaty"},
    ]), "unknown type")
    check_raises("unknown reduce", lambda: normalise_fields([
        {"name": "a", "path": "x", "reduce": "median"},
    ]), "unknown reduce")
    # resolve_fields collects per-field errors rather than raising, so one bad
    # field cannot blank a whole source. Assert on the collected errors.
    _, errors = resolve_fields(
        SAMPLE, normalise_fields([{"name": "a", "path": "nope.deeper", "type": "json"}])
    )
    check("missing path segment reported", "not found" in errors.get("a", "").lower(), True)

    _, errors = resolve_fields(
        SAMPLE, normalise_fields([{"name": "a", "path": "station", "type": "number", "reduce": "sum"}])
    )
    check("reduce on scalar reported", "instead of an array" in errors.get("a", ""), True)

    _, errors = resolve_fields(
        SAMPLE, normalise_fields([{"name": "a", "path": "station", "type": "array"}])
    )
    check("array type on scalar reported", "declared as an array" in errors.get("a", ""), True)

    # And each of those still raises when resolved directly.
    from backend.plugins.core.response_map import resolve_field

    check_raises("reduce on scalar raises directly", lambda: resolve_field(
        SAMPLE, normalise_fields([{"name": "a", "path": "station", "type": "number", "reduce": "sum"}])[0]
    ), "instead of an array")


def test_legacy_compat() -> None:
    print("\nlegacy json_path/transform compatibility")
    legacy = {"json_path": "data.readings[0].temp", "transform": "number"}
    fields = fields_from_options(legacy)
    check("legacy becomes one field", len(fields), 1)
    check("legacy field name", fields[0]["name"], "selected_value")
    check("legacy field type", fields[0]["type"], "number")
    ports, errors = resolve_fields(SAMPLE, fields)
    check("legacy resolves", ports["selected_value"], 21.5)
    check("legacy no errors", errors, {})

    legacy_sum = {"json_path": "data.readings[*].temp", "transform": "sum"}
    ports, _ = resolve_fields(SAMPLE, fields_from_options(legacy_sum))
    check("legacy sum", ports["selected_value"], 71.0)

    check("empty legacy yields no fields", fields_from_options({}), [])

    # A source saved with a whole-response path and raw transform publishes the
    # entire body, which is what it did before the upgrade.
    ports, _ = resolve_fields(SAMPLE, fields_from_options({"json_path": "", "transform": "raw"}))
    check("whole response legacy", ports, {})


def test_js_transform() -> None:
    print("\ncustom JavaScript")
    result = run_js_transform(
        "function transform(r){ return { hottest: Math.max(...r.data.readings.map(x => x.temp)),"
        " names: r.tags.map(t => t.toUpperCase()), station: r.station }; }",
        SAMPLE,
    )
    check("js max", result["hottest"], 26.5)
    check("js map", result["names"], ["A", "B", "C"])
    check("js passthrough", result["station"], "north")

    result = run_js_transform("function transform(r){ return r.tags.length }", SAMPLE)
    check("js scalar wrapped", result, {"value": 3})

    check_raises("js syntax error", lambda: run_js_transform("function transform( {", SAMPLE), "")
    check_raises("js missing function", lambda: run_js_transform("var x = 1;", SAMPLE), "transform(response)")
    check_raises("js returns nothing", lambda: run_js_transform("function transform(r){}", SAMPLE), "returned nothing")
    check_raises("js throws", lambda: run_js_transform(
        "function transform(r){ throw new Error('bad data'); }", SAMPLE), "bad data")

    print("  ... infinite loop (must interrupt, not hang)")
    started = time.monotonic()
    check_raises("js infinite loop interrupts", lambda: run_js_transform(
        "function transform(r){ while(true){} }", SAMPLE), "did not finish")
    elapsed = time.monotonic() - started
    check("interrupt is prompt", elapsed < 5, True)
    print(f"       interrupted after {elapsed:.2f}s")


def test_build_ports() -> None:
    print("\nbuild_ports (fields + js together)")
    options = {
        "fields": [
            {"name": "station", "path": "station", "type": "text"},
            {"name": "hottest", "path": "data.readings[*].temp", "type": "number", "reduce": "max"},
        ],
        "js_transform": "function transform(r){ return { tag_count: r.tags.length }; }",
    }
    ports, errors = build_ports(SAMPLE, options)
    check("field port", ports["station"], "north")
    check("reduced port", ports["hottest"], 26.5)
    check("js port", ports["tag_count"], 3)
    check("no errors", errors, {})

    from backend.plugins import get_device_definition

    names = {"example": "user_names"}
    renamed_options = coerce_options(get_device_definition("http_json_source").options_schema, {"js_output_names": names})
    code = "function transform(r){ return { example: r.tags }; }"
    ports, errors = build_ports(SAMPLE, {**options, "js_transform": code, **renamed_options})
    check("custom JS output name replaces the return key", ports, {"station": "north", "hottest": 26.5, "user_names": SAMPLE["tags"]})
    check("renamed output has no errors", errors, {})

    code = "function transform(r){ return { example: r.tags, user_names: [] }; }"
    ports, errors = build_ports(SAMPLE, {**options, "js_transform": code, "js_output_names": names})
    check("duplicate names keep mapped ports", ports, {"station": "north", "hottest": 26.5})
    check("duplicate JS output name is reported", "user_names" in errors.get("__transform__", ""), True)

    ports, errors = build_ports(SAMPLE, {"js_transform": "function transform(r){ throw new Error('nope'); }"})
    check("js failure recorded", "__transform__" in errors, True)
    check("js failure does not crash", ports, {})


def test_option_coercion() -> None:
    """Options reach the plugin as the types it declared, not as form strings."""
    schema = [
        {"name": "retries", "type": "integer"},
        {"name": "scale", "type": "number"},
        {"name": "verbose", "type": "boolean"},
        {"name": "cities", "type": "text_list"},
        {"name": "thresholds", "type": "number_list"},
        {"name": "features", "type": "multiselect"},
        {"name": "extra", "type": "json"},
    ]
    coerced = coerce_options(schema, {
        "retries": "7", "scale": "2.25", "verbose": "true",
        "cities": "Berlin", "thresholds": ["1", "2.5"],
        "features": "wind", "extra": '{"a": 1}',
    })
    check("integer coerced", coerced["retries"], 7)
    check("number coerced", coerced["scale"], 2.25)
    check("boolean coerced", coerced["verbose"], True)
    check("text_list wraps a single value", coerced["cities"], ["Berlin"])
    check("number_list coerced", coerced["thresholds"], [1.0, 2.5])
    check("multiselect wraps a single value", coerced["features"], ["wind"])
    check("json parsed", coerced["extra"], {"a": 1})


def test_option_coercion_errors() -> None:
    """An unconvertible value names the field instead of failing in the plugin."""
    for label, schema, options in [
        ("bad integer", [{"name": "n", "type": "integer"}], {"n": "abc"}),
        ("bad number", [{"name": "n", "type": "number"}], {"n": "abc"}),
        ("bad boolean", [{"name": "b", "type": "boolean"}], {"b": "maybe"}),
        ("bad json", [{"name": "j", "type": "json"}], {"j": "{oops"}),
    ]:
        try:
            coerce_options(schema, options)
        except ValueError as exc:
            check(f"{label} names the field", "n" in str(exc) or "b" in str(exc) or "j" in str(exc), True)
        else:
            check(f"{label} rejected", False, True)


def test_option_coercion_leaves_undeclared_keys() -> None:
    """Keys the schema does not declare survive, e.g. the HTTP source's fields."""
    coerced = coerce_options([{"name": "url", "type": "text"}],
                             {"url": "http://x", "fields": [{"name": "a"}]})
    check("undeclared key kept", coerced["fields"], [{"name": "a"}])


def test_configured_outputs() -> None:
    print("\nconfigured_outputs (mapped fields reach automations)")
    # Regression: the HTTP source declares four static outputs and publishes
    # whatever the user mapped. Rule validation used to read only the static
    # list, so binding a mapped field failed with "Unknown source port".
    from backend.plugins import configured_outputs, refresh_plugins

    refresh_plugins()
    options = {
        "url": "https://example.com/api",
        "fields": [
            {"name": "level", "path": "sensor.level", "type": "number"},
            {"name": "label", "path": "sensor.label", "type": "text"},
        ],
    }
    ports = configured_outputs("http_json_source", options)
    names = [port["name"] for port in ports]
    check("static outputs kept", "selected_value" in names, True)
    check("mapped field present", "level" in names, True)
    check("second mapped field present", "label" in names, True)
    check("mapped field typed", next(p for p in ports if p["name"] == "level")["type"], "number")
    check("no duplicates", len(names), len(set(names)))

    # A plugin with no dynamic_outputs publishes exactly what it declares.
    led = configured_outputs("led", {})
    check("bundled LED publishes a typed value", [(p["name"], p["type"]) for p in led], [("value", "number")])

    # An unknown kind must not raise.
    check("unknown kind is empty", configured_outputs("nope", {}), [])


def main() -> int:
    print("response_map smoke tests")
    test_scalar_and_nested()
    test_array_fanout()
    test_map_step()
    test_type_coercion()
    test_validation()
    test_legacy_compat()
    test_js_transform()
    test_build_ports()
    test_configured_outputs()
    test_option_coercion()
    test_option_coercion_errors()
    test_option_coercion_leaves_undeclared_keys()
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("failures: " + ", ".join(FAILED))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
