"""Smoke tests for the declarative manifest layer.

Run with: python -m backend.plugins.test_manifest
"""

from __future__ import annotations

import json
import sys

from backend.plugins.manifest import (
    ManifestError,
    coerce_options,
    compile_manifest,
    public_manifest,
    validate_manifest,
)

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
    except ManifestError as exc:
        if contains.lower() in str(exc).lower():
            PASSED.append(name)
            print(f"  ok   {name}")
        else:
            FAILED.append(name)
            print(f"  FAIL {name}\n       expected to mention: {contains!r}\n       got: {exc}")
    except Exception as exc:  # noqa: BLE001 - report the wrong exception type
        FAILED.append(name)
        print(f"  FAIL {name}\n       raised {type(exc).__name__}: {exc}")
    else:
        FAILED.append(name)
        print(f"  FAIL {name}\n       did not raise")


SOURCE_MANIFEST = {
    "manifest_version": 1,
    "plugin_id": "acme-weather",
    "name": "Acme weather",
    "devices": [
        {
            "kind": "acme_weather",
            "type": "source",
            "name": "Acme weather station",
            "options": [{"name": "path", "label": "File", "type": "text", "default": "/tmp/x.json"}],
            "outputs": [
                {"name": "temp", "label": "Temperature", "type": "number", "unit": "C"},
                {"name": "station", "label": "Station", "type": "text"},
            ],
            "poll_interval_ms": 1000,
            "fetch": {"transport": "file", "path": "{{path}}"},
            "extract": {
                "fields": [
                    {"name": "temp", "path": "temperature", "type": "number", "unit": "C"},
                    {"name": "station", "path": "station", "type": "text"},
                ]
            },
        }
    ],
}

GPIO_MANIFEST = {
    "manifest_version": 1,
    "plugin_id": "acme-gpio",
    "name": "Acme GPIO",
    "devices": [
        {
            "kind": "acme_dimmer",
            "type": "gpio",
            "direction": "output",
            "name": "Acme dimmer",
            "options": [{"name": "initial", "label": "Initial", "type": "number", "default": 0}],
            "gpio": {
                "driver": "PWMLED",
                "pins": {"count": 1, "roles": ["signal"]},
                "options_args": {"initial": "initial_value"},
            },
            "outputs": [{"name": "level", "label": "Level", "type": "number", "read": "value"}],
            "actions": [
                {"name": "on", "label": "On", "call": "on"},
                {"name": "set_level", "label": "Set", "call": "value", "bind": "level",
                 "parameters": [{"name": "level", "type": "number"}]},
            ],
        }
    ],
}


def test_source_compiles() -> None:
    print("\nsource manifest")
    manifest = validate_manifest(SOURCE_MANIFEST)
    plugin = compile_manifest(manifest)
    device = plugin.devices[0]
    check("kind", device.kind, "acme_weather")
    check("direction", device.direction, "source")
    check("no pins", device.pins, 0)
    check("ports", [port["name"] for port in device.outputs], ["temp", "station"])
    check("poll interval", device.poll_interval_ms, 1000)
    check("factory present", callable(device.factory), True)


def test_gpio_compiles() -> None:
    print("\ngpio manifest")
    manifest = validate_manifest(GPIO_MANIFEST)
    plugin = compile_manifest(manifest)
    device = plugin.devices[0]
    check("kind", device.kind, "acme_dimmer")
    check("direction", device.direction, "output")
    check("pins", device.pins, 1)
    check("pin roles", list(device.pin_roles), ["signal"])
    check("actions", [item["name"] for item in device.actions], ["on", "set_level"])
    check("factory present", callable(device.factory), True)


def test_round_trip() -> None:
    print("\nround trip")
    validated = validate_manifest(GPIO_MANIFEST)
    # Validation flattens pins and driver for the runtime; the saved document
    # must not carry those internals back to the user.
    check("internals present after validate", "driver" in validated["devices"][0], True)
    clean = public_manifest(validated)
    device = clean["devices"][0]
    check("no flattened pins", "pins" in device, False)
    check("no flattened driver", "driver" in device, False)
    check("gpio block kept", device["gpio"]["driver"], "PWMLED")
    check("roles kept", device["gpio"]["pins"]["roles"], ["signal"])
    # A cleaned manifest must validate again, or editing would corrupt the file.
    check("clean manifest revalidates", validate_manifest(clean)["plugin_id"], "acme-gpio")


def test_blank_metadata_dropped() -> None:
    print("\nblank metadata")
    raw = dict(SOURCE_MANIFEST, author="", description="")
    validated = validate_manifest(raw)
    check("author dropped", "author" in validated, False)
    check("description dropped", "description" in validated, False)
    named = validate_manifest(dict(SOURCE_MANIFEST, author="Ada"))
    check("author kept", named.get("author"), "Ada")


def test_validation_errors() -> None:
    print("\nvalidation errors")
    check_raises(
        "unknown driver",
        lambda: validate_manifest(
            {**GPIO_MANIFEST, "devices": [{**GPIO_MANIFEST["devices"][0],
                                          "gpio": {"driver": "NotARealDriver", "pins": {"count": 1}}}]}
        ),
        "not a supported class",
    )
    check_raises(
        "wrong pin count",
        lambda: validate_manifest(
            {**GPIO_MANIFEST, "devices": [{**GPIO_MANIFEST["devices"][0],
                                          "gpio": {"driver": "PWMLED", "pins": {"count": 4}}}]}
        ),
        "needs exactly 1 pin",
    )
    check_raises(
        "bad transport",
        lambda: validate_manifest(
            {**SOURCE_MANIFEST, "devices": [{**SOURCE_MANIFEST["devices"][0],
                                            "fetch": {"transport": "carrier-pigeon"}}]}
        ),
        "fetch.transport must be one of",
    )
    check_raises(
        "missing bearer token",
        lambda: validate_manifest(
            {**SOURCE_MANIFEST, "devices": [{**SOURCE_MANIFEST["devices"][0],
                                             "fetch": {"transport": "http", "url": "https://example.com", "auth": {"type": "bearer"}}}]}
        ),
        "fetch.auth.token",
    )
    check_raises(
        "bad manifest version",
        lambda: validate_manifest({**SOURCE_MANIFEST, "manifest_version": 99}),
        "manifest_version must be",
    )
    check_raises(
        "duplicate kinds",
        lambda: validate_manifest({**SOURCE_MANIFEST,
                                   "devices": [SOURCE_MANIFEST["devices"][0]] * 2}),
        "share a kind",
    )
    check_raises(
        "bad option default",
        lambda: validate_manifest(
            {**SOURCE_MANIFEST, "devices": [{**SOURCE_MANIFEST["devices"][0],
                                            "options": [{"name": "n", "type": "number", "default": "text"}]}]}
        ),
        "does not match",
    )
    check_raises(
        "bad plugin id",
        lambda: validate_manifest({**SOURCE_MANIFEST, "plugin_id": "Bad Id!"}),
        "plugin_id",
    )


def test_pinless_driver() -> None:
    print("\npinless driver")
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "host-temp",
            "name": "Host temp",
            "devices": [
                {
                    "kind": "host_temp",
                    "type": "gpio",
                    "direction": "input",
                    "name": "Host temperature",
                    "gpio": {"driver": "CPUTemperature"},
                    "outputs": [{"name": "temperature", "label": "Temp",
                                 "type": "number", "read": "temperature"}],
                }
            ],
        }
    )
    device = compile_manifest(manifest).devices[0]
    check("no pins", device.pins, 0)
    check("no pin roles", list(device.pin_roles), [])


def test_static_transport() -> None:
    print("\nstatic transport")
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "fixed",
            "name": "Fixed",
            "devices": [
                {
                    "kind": "fixed_value",
                    "type": "source",
                    "name": "Fixed value",
                    "outputs": [{"name": "value", "label": "Value", "type": "number"}],
                    "fetch": {"transport": "static", "value": {"value": 42}},
                    "extract": {"fields": [{"name": "value", "path": "value", "type": "number"}]},
                }
            ],
        }
    )
    plugin = compile_manifest(manifest)
    check("compiled", plugin.devices[0].kind, "fixed_value")


def test_json_serialisable() -> None:
    print("\nserialisation")
    for name, raw in (("source", SOURCE_MANIFEST), ("gpio", GPIO_MANIFEST)):
        clean = public_manifest(validate_manifest(raw))
        try:
            json.dumps(clean)
            PASSED.append(f"{name} serialises")
            print(f"  ok   {name} serialises")
        except TypeError as exc:
            FAILED.append(f"{name} serialises")
            print(f"  FAIL {name} serialises\n       {exc}")


def test_script_source() -> None:
    print("\nscript source")
    # The point of this transport: a source can be a real Python module, the same
    # way the built-in clock plugin is written.
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "demo-clock",
            "name": "Demo clock",
            "devices": [
                {
                    "kind": "demo_clock",
                    "type": "source",
                    "name": "Demo clock",
                    "options": [{"name": "timezone", "label": "Timezone", "type": "text", "default": "local"}],
                    "outputs": [
                        {"name": "iso_time", "label": "ISO", "type": "text"},
                        {"name": "hour", "label": "Hour", "type": "integer"},
                        {"name": "weekday", "label": "Weekday", "type": "text"},
                    ],
                    "poll_interval_ms": 1000,
                    "fetch": {
                        "transport": "script",
                        "python": (
                            "from datetime import datetime, timezone\n"
                            "def pinpilot_state(options):\n"
                            "    now = datetime.now(timezone.utc) if options.get('timezone') == 'utc' "
                            "else datetime.now().astimezone()\n"
                            "    return {'iso_time': now.isoformat(timespec='seconds'), "
                            "'hour': now.hour, 'weekday': now.strftime('%A')}\n"
                        ),
                        "timeout_seconds": 10,
                    },
                }
            ],
        }
    )
    plugin = compile_manifest(manifest)
    source = plugin.devices[0].factory(pins=[], options={"timezone": "utc"}, on_event=None)
    state = source.pinpilot_state()
    check("script ok", state["ok"], True)
    check("script ports", sorted(state["ports"]), ["hour", "iso_time", "weekday"])
    # Declared types still apply to what the script returns.
    check("integer port is int", isinstance(state["ports"]["hour"], int), True)
    check("text port is str", isinstance(state["ports"]["iso_time"], str), True)


def test_script_source_imports() -> None:
    print("\nscript source imports")
    # A script is a module body, so it may import what it needs.
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "demo-host",
            "name": "Host",
            "devices": [
                {
                    "kind": "demo_host",
                    "type": "source",
                    "name": "Host",
                    "fetch": {
                        "transport": "script",
                        "python": (
                            "import platform\n"
                            "def pinpilot_state(options):\n"
                            "    return {'system': platform.system()}\n"
                        ),
                        "timeout_seconds": 10,
                    },
                }
            ],
        }
    )
    source = compile_manifest(manifest).devices[0].factory(pins=[], options={}, on_event=None)
    state = source.pinpilot_state()
    check("imports ok", state["ok"], True)
    check("imports produced a value", bool(state["ports"]["system"]), True)


def test_script_source_full_plugin_module() -> None:
    print("\nscript source written as a full plugin module")
    # Regression: a script copied from a built-in plugin exports PLUGIN and
    # imports from backend.plugins.base. Both must work, or the transport is
    # useless for the case it exists to serve.
    clock = (
        '"""PinPilot virtual source: local system clock."""\n'
        "from datetime import datetime\n"
        "\n"
        "from backend.plugins.base import DeviceDefinition, DevicePlugin, output, option\n"
        "\n"
        "\n"
        "class ClockSource:\n"
        "    def __init__(self, options):\n"
        "        self.timezone = options.get('timezone', 'local')\n"
        "\n"
        "    def pinpilot_state(self):\n"
        "        now = datetime.now().astimezone()\n"
        "        if self.timezone == 'utc':\n"
        "            from datetime import timezone\n"
        "            now = datetime.now(timezone.utc)\n"
        "        return {\n"
        "            'iso_time': now.isoformat(timespec='seconds'),\n"
        "            'hour': now.hour,\n"
        "            'weekday': now.strftime('%A'),\n"
        "        }\n"
        "\n"
        "\n"
        "def create_clock(*, pins, options, on_event):\n"
        "    return ClockSource(options)\n"
        "\n"
        "\n"
        "PLUGIN = DevicePlugin(\n"
        "    plugin_id='pinpilot-system-clock',\n"
        "    name='System clock source',\n"
        "    version='1.0.0',\n"
        "    devices=(DeviceDefinition(\n"
        "        kind='system_clock',\n"
        "        name='System clock',\n"
        "        direction='source',\n"
        "        interface='virtual',\n"
        "        pins=0,\n"
        "        description='clock',\n"
        "        options_schema=(option('timezone', 'Timezone', 'text', 'local'),),\n"
        "        outputs=(output('iso_time', 'ISO timestamp', 'text'),\n"
        "                 output('hour', 'Hour', 'integer')),\n"
        "        poll_interval_ms=1000,\n"
        "        factory=create_clock,\n"
        "    ),),\n"
        ")\n"
    )
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "clock-module",
            "name": "Clock module",
            "devices": [
                {
                    "kind": "clock_module",
                    "type": "source",
                    "name": "Clock module",
                    "options": [{"name": "timezone", "label": "Timezone", "type": "text", "default": "local"}],
                    "outputs": [
                        {"name": "iso_time", "label": "ISO", "type": "text"},
                        {"name": "hour", "label": "Hour", "type": "integer"},
                        {"name": "weekday", "label": "Weekday", "type": "text"},
                    ],
                    "poll_interval_ms": 1000,
                    "fetch": {"transport": "script", "python": clock, "timeout_seconds": 20},
                }
            ],
        }
    )
    source = compile_manifest(manifest).devices[0].factory(
        pins=[], options={"timezone": "utc"}, on_event=None
    )
    state = source.pinpilot_state()
    check("plugin module runs", state["ok"], True)
    check("plugin module ports", sorted(state["ports"]), ["hour", "iso_time", "weekday"])
    check("plugin module utc hour is int", isinstance(state["ports"]["hour"], int), True)
    # The UTC branch must actually be taken, not silently ignored.
    check("plugin module honoured options", "+00:00" in state["ports"]["iso_time"], True)


def test_script_source_declared_ports_are_the_contract() -> None:
    print("\nscript source declared ports are the contract")
    # A script's scratch variables must not become ports an automation can bind.
    code = (
        "from backend.plugins.base import DeviceDefinition, DevicePlugin, output\n"
        "class S:\n"
        "    def pinpilot_state(self):\n"
        "        return {'temp': 21.7, 'internal_debug': 'noise'}\n"
        "PLUGIN = DevicePlugin(plugin_id='p', name='P', version='1.0.0', devices=(DeviceDefinition(\n"
        "    kind='p_dev', name='P', direction='source', interface='virtual', pins=0, description='d',\n"
        "    outputs=(output('temp', 'Temp', 'number'),),\n"
        "    factory=lambda *, pins, options, on_event: S()),),)\n"
    )
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "leak-demo",
            "name": "Leak",
            "devices": [
                {
                    "kind": "leak_demo",
                    "type": "source",
                    "name": "Leak",
                    "outputs": [{"name": "temp", "label": "Temp", "type": "number"}],
                    "fetch": {"transport": "script", "python": code, "timeout_seconds": 20},
                }
            ],
        }
    )
    source = compile_manifest(manifest).devices[0].factory(pins=[], options={}, on_event=None)
    state = source.pinpilot_state()
    check("declared port kept", state["ports"].get("temp"), 21.7)
    check("undeclared key dropped", "internal_debug" in state["ports"], False)


def test_script_source_errors() -> None:
    print("\nscript source errors")
    def run(code: str) -> dict:
        manifest = validate_manifest(
            {
                "manifest_version": 1,
                "plugin_id": "demo-broken",
                "name": "Broken",
                "devices": [
                    {
                        "kind": "demo_broken",
                        "type": "source",
                        "name": "Broken",
                        "outputs": [{"name": "value", "label": "Value", "type": "number"}],
                        "fetch": {"transport": "script", "python": code, "timeout_seconds": 5},
                    }
                ],
            }
        )
        return compile_manifest(manifest).devices[0].factory(
            pins=[], options={}, on_event=None
        ).pinpilot_state()

    state = run("def pinpilot_state(options):\n    raise ValueError('nope')\n")
    check("error surfaced", state["ok"], False)
    check("error mentions cause", "nope" in (state.get("error") or ""), True)

    state = run("x = 1\n")
    check("missing function reported", "pinpilot_state" in (state.get("error") or ""), True)

    state = run("def pinpilot_state(options):\n    return [1, 2]\n")
    check("non-dict rejected", "dict" in (state.get("error") or ""), True)


def test_script_source_without_outputs() -> None:
    print("\nscript source without declared outputs")
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "demo-bare",
            "name": "Bare",
            "devices": [
                {
                    "kind": "demo_bare",
                    "type": "source",
                    "name": "Bare",
                    "fetch": {
                        "transport": "script",
                        "python": "def pinpilot_state(options):\n    return {'a': 1}\n",
                        "timeout_seconds": 10,
                    },
                }
            ],
        }
    )
    source = compile_manifest(manifest).devices[0].factory(pins=[], options={}, on_event=None)
    state = source.pinpilot_state()
    check("bare script ok", state["ok"], True)
    check("bare script ports", state["ports"], {"a": 1})


def test_custom_gpio_compiles() -> None:
    print("\ncustom gpio")
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "demo-custom",
            "name": "Demo custom",
            "devices": [
                {
                    "kind": "demo_custom",
                    "type": "gpio",
                    "direction": "output",
                    "name": "Custom rig",
                    "gpio": {
                        "pins": [
                            {"role": "lamp", "primitive": "pwm_output", "initial": 0},
                            {"role": "relay", "primitive": "digital_output"},
                            {"role": "feedback", "primitive": "digital_input"},
                        ]
                    },
                    "outputs": [
                        {"name": "lamp", "label": "Lamp", "type": "number", "pin": "lamp"},
                        {"name": "relay", "label": "Relay", "type": "boolean", "pin": "relay"},
                    ],
                    "actions": [
                        {"name": "lamp_on", "label": "Lamp on", "pin": "lamp", "call": "on"},
                        {"name": "set_lamp", "label": "Set lamp", "pin": "lamp", "parameter": "level"},
                    ],
                }
            ],
        }
    )
    device = manifest["devices"][0]
    check("pin count", device["pins"]["count"], 3)
    check("pin roles", device["pins"]["roles"], ["lamp", "relay", "feedback"])
    check("no driver named", "driver" in device["gpio"], False)
    plugin = compile_manifest(manifest)
    check("compiled pins", plugin.devices[0].pins, 3)
    check("compiled roles", list(plugin.devices[0].pin_roles), ["lamp", "relay", "feedback"])
    # The saved document must keep the custom pin list, not a flattened driver.
    clean = public_manifest(manifest)["devices"][0]
    check("custom pins round-trip", len(clean["gpio"]["pins"]), 3)
    check("primitive kept", clean["gpio"]["pins"][0]["primitive"], "pwm_output")
    check("revalidates", validate_manifest(public_manifest(manifest))["plugin_id"], "demo-custom")


def test_custom_gpio_validation() -> None:
    print("\ncustom gpio validation")
    base = {
        "manifest_version": 1,
        "plugin_id": "demo-bad",
        "name": "Bad",
        "devices": [
            {
                "kind": "demo_bad",
                "type": "gpio",
                "name": "Bad",
                "gpio": {"pins": [{"role": "a", "primitive": "digital_output"}]},
            }
        ],
    }
    check_raises(
        "unknown primitive",
        lambda: validate_manifest(
            {**base, "devices": [{**base["devices"][0],
                                  "gpio": {"pins": [{"role": "a", "primitive": "teleport"}]}}]}
        ),
        "primitive must be one of",
    )
    check_raises(
        "duplicate roles",
        lambda: validate_manifest(
            {**base, "devices": [{**base["devices"][0],
                                  "gpio": {"pins": [{"role": "a"}, {"role": "a"}]}}]}
        ),
        "both use the role",
    )
    check_raises(
        "empty pins",
        lambda: validate_manifest(
            {**base, "devices": [{**base["devices"][0], "gpio": {"pins": []}}]}
        ),
        "pins array",
    )
    check_raises(
        "fixed_bcm length",
        lambda: validate_manifest(
            {**base, "devices": [{**base["devices"][0],
                                  "gpio": {"pins": [{"role": "a"}], "fixed_bcm": [1, 2]}}]}
        ),
        "distinct BCM pin",
    )


def test_computed_source_without_outputs() -> None:
    print("\ncomputed source without declared outputs")
    manifest = validate_manifest(
        {
            "manifest_version": 1,
            "plugin_id": "demo-bare",
            "name": "Bare",
            "devices": [
                {
                    "kind": "demo_bare",
                    "type": "source",
                    "name": "Bare",
                    "fetch": {
                        "transport": "computed",
                        "js": "function transform(){ return {a: 1} }",
                    },
                }
            ],
        }
    )
    source = compile_manifest(manifest).devices[0].factory(pins=[], options={}, on_event=None)
    state = source.pinpilot_state()
    check("bare computed ok", state["ok"], True)
    check("bare computed ports", state["ports"], {"a": 1})


def _source_with_options(options: list[dict]) -> dict:
    """A minimal script source that just declares the options under test."""
    return {
        "manifest_version": 1,
        "plugin_id": "test.optiontypes",
        "name": "Option types",
        "version": "1.0.0",
        "devices": [{
            "kind": "option_probe", "type": "source", "name": "Probe",
            "options": options,
            "outputs": [{"name": "ok", "type": "boolean"}],
            "fetch": {"transport": "script",
                      "python": "def pinpilot_state(options):\n    return {'ok': True}\n"},
        }],
    }


def test_rich_option_types() -> None:
    """Every declared type validates and gets a default the renderer can use."""
    manifest = validate_manifest(_source_with_options([
        {"name": "city", "type": "text", "default": "Berlin"},
        {"name": "units", "type": "select", "default": "c",
         "options": [{"value": "c", "label": "Celsius"}, {"value": "f", "label": "Fahrenheit"}]},
        {"name": "mode", "type": "radio", "default": "auto",
         "options": [{"value": "auto"}, {"value": "manual"}]},
        {"name": "features", "type": "multiselect",
         "options": [{"value": "wind"}, {"value": "rain"}]},
        {"name": "cities", "type": "text_list", "default": ["Berlin", "Paris"]},
        {"name": "thresholds", "type": "number_list", "default": [1, 2.5]},
        {"name": "api_key", "type": "secret"},
        {"name": "snippet", "type": "code", "language": "python"},
    ]))
    fields = {field["name"]: field for field in manifest["devices"][0]["options"]}
    check("select keeps choices", len(fields["units"]["options"]), 2)
    check("select default is first choice", fields["units"]["default"], "c")
    check("radio default honoured", fields["mode"]["default"], "auto")
    check("multiselect defaults empty", fields["features"]["default"], [])
    check("text_list default", fields["cities"]["default"], ["Berlin", "Paris"])
    check("number_list default", fields["thresholds"]["default"], [1, 2.5])
    check("secret defaults empty", fields["api_key"]["default"], "")
    check("code keeps language", fields["snippet"]["language"], "python")


def test_rich_option_types_reject_bad_declarations() -> None:
    """A choice type with no choices, or a default outside them, is caught."""
    for label, option in [
        ("select without choices", {"name": "u", "type": "select"}),
        ("default outside choices", {"name": "u", "type": "select", "default": "z",
                                     "options": [{"value": "c"}]}),
        ("number_list holding text", {"name": "n", "type": "number_list", "default": ["a"]}),
        ("multiselect bad default", {"name": "m", "type": "multiselect", "default": ["q"],
                                     "options": [{"value": "wind"}]}),
    ]:
        try:
            validate_manifest(_source_with_options([option]))
        except ManifestError:
            check(f"{label} rejected", True, True)
        else:
            check(f"{label} rejected", False, True)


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
        except ManifestError as exc:
            check(f"{label} names the field", "n" in str(exc) or "b" in str(exc) or "j" in str(exc), True)
        else:
            check(f"{label} rejected", False, True)


def test_option_coercion_leaves_undeclared_keys() -> None:
    """Keys the schema does not declare survive, e.g. the HTTP source's fields."""
    coerced = coerce_options([{"name": "url", "type": "text"}],
                             {"url": "http://x", "fields": [{"name": "a"}]})
    check("undeclared key kept", coerced["fields"], [{"name": "a"}])


def test_icon_round_trip() -> None:
    """A device may declare an icon; one that does not gets an empty string."""
    manifest = validate_manifest(_source_with_options([{"name": "a", "type": "text"}]))
    manifest["devices"][0]["icon"] = "⇄"
    plugin = compile_manifest(manifest)
    check("icon compiled", plugin.devices[0].icon, "⇄")
    check("icon in public dict", plugin.devices[0].public_dict()["icon"], "⇄")
    plain = compile_manifest(validate_manifest(_source_with_options([{"name": "a", "type": "text"}])))
    check("icon defaults empty", plain.devices[0].icon, "")


def test_custom_gpio_single_pin_port_and_action() -> None:
    """A one-pin device resolves its port and action without naming the role.

    ``read`` names an attribute and ``bind`` names a parameter; neither is a pin
    role, so falling back to them made a port read None on a device that only
    has one pin to read.
    """
    manifest = validate_manifest({
        "manifest_version": 1, "plugin_id": "test.onepin", "name": "One pin",
        "version": "1.0.0",
        "devices": [{
            "kind": "one_pin_lamp", "type": "gpio", "name": "Lamp",
            "direction": "output",
            "gpio": {"pins": [{"role": "signal", "primitive": "pwm_output"}]},
            "outputs": [{"name": "value", "type": "number", "read": "value"}],
            "actions": [
                {"name": "on", "pin": "signal", "call": "on"},
                {"name": "set_brightness", "pin": "signal", "parameter": "brightness",
                 "parameters": [{"name": "brightness", "type": "number", "default": 0.5}]},
            ],
        }],
    })
    device = compile_manifest(manifest).devices[0]
    # This test builds a real gpiozero object, so it needs the mock pin factory:
    # without one gpiozero tries to open /dev/gpiochip0 and the suite aborts.
    import gpiozero
    from gpiozero.pins.mock import MockFactory, MockPWMPin

    gpiozero.Device.pin_factory = MockFactory(pin_class=MockPWMPin)
    obj = device.factory(pins=[23], options={}, on_event=None)
    check("port reads without a pin role", obj.pinpilot_state()["value"], 0.0)
    obj.pinpilot_action("set_brightness", {"brightness": 0.42})
    check("action writes without a pin role", obj.pinpilot_state()["value"], 0.42)
    obj.pinpilot_action("on", {})
    check("call action without a pin role", obj.pinpilot_state()["value"], 1.0)


def main() -> int:
    print("manifest smoke tests")
    test_source_compiles()
    test_gpio_compiles()
    test_round_trip()
    test_blank_metadata_dropped()
    test_validation_errors()
    test_pinless_driver()
    test_static_transport()
    test_json_serialisable()
    test_script_source()
    test_script_source_imports()
    test_script_source_full_plugin_module()
    test_script_source_declared_ports_are_the_contract()
    test_script_source_errors()
    test_script_source_without_outputs()
    test_custom_gpio_compiles()
    test_custom_gpio_validation()
    test_rich_option_types()
    test_rich_option_types_reject_bad_declarations()
    test_option_coercion()
    test_option_coercion_errors()
    test_option_coercion_leaves_undeclared_keys()
    test_icon_round_trip()
    test_custom_gpio_single_pin_port_and_action()
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("failures: " + ", ".join(FAILED))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
