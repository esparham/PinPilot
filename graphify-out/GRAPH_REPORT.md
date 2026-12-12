# Graph Report - PinPilot  (2026-12-12)

## Corpus Check
- 216 files · ~163,904 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2660 nodes · 5280 edges · 155 communities (113 shown, 42 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 314 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bb9fd983`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- RoadmapTests
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- Workflows
- package.json
- connect
- test_response_map.py
- .validate
- WorkflowValue.vue
- Package
- usePinpilot.ts
- request.py
- mpu6050/plugin.py
- file_logger/plugin.py
- invalidate
- default.vue
- test_hardware.py
- request.py
- sdk.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- workflow.ts
- AppSelect.vue
- http_json/plugin.py
- HardwareInterfaceTests
- _public
- inspectsOutput
- diagnostics.vue
- os
- insertStep
- backend/main.py
- plugins.vue
- inspectsOutput
- projects.py
- base.py
- run_test
- WorkflowCanvas.vue
- source_hooks
- ProjectTransfer.vue
- dht22/plugin.py
- settings.vue
- sources/index.vue
- workflows.py
- updatePythonBindings
- JsTransformEditor.vue
- PluginActionRunner.vue
- app.vue
- ref
- insertStep
- ColorRememberingRGBLED
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- response_map.py
- AnalogInput
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- ButtonDevice
- PWMController
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- RemoteButton
- plugins/__init__.py
- RotaryPotentiometer
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- LGPIOLightSensor
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- SharedI2cPins.vue
- detail.vue
- draftRow
- ActivityLog
- cpu_temperature/plugin.py
- DeviceDefinition
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- v2.py
- file_reader/plugin.py
- formatCode
- HardwareManager
- diagnostics.py
- MqttBridge
- InterfaceMeasurement
- WorkflowInputRow.vue
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- wiresFor
- manifest
- HardwarePinout.vue
- pinAvailable
- freeEndpoints
- BaseModel
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- bindingValue
- scripts
- pinMessage
- gpiozero_factory.py
- dev-frontend.sh
- save
- useAppTheme.ts
- useGpioModeLabel
- LEDDevice
- bodyText
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- invoke_driver
- deviceLabelTop
- led_char_display/plugin.py

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 49 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 25 edges
8. `gpio_hooks()` - 24 edges
9. `Package` - 24 edges
10. `RoadmapTests` - 23 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `board_info()` --uses--> `PinRole`  [INFERRED]
  backend/board.py → backend/plugins/base.py
- `validate_pin_use()` --uses--> `PinRole`  [INFERRED]
  backend/board.py → backend/plugins/base.py
- `device_ids()` --calls--> `connect()`  [EXTRACTED]
  backend/test_workflows.py → backend/db.py

## Import Cycles
- None detected.

## Communities (155 total, 42 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (116): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+108 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "RoadmapTests"
Cohesion: 0.13
Nodes (6): Recording, SensorHistory, store_sample(), RoadmapTests, action(), present()

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.09
Nodes (3): gpio_hooks(), open_device(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.15
Nodes (3): PluginV2Tests, _status_output(), _status_spec()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 9 - "hardware.vue"
Cohesion: 0.05
Nodes (41): addingInterface, { ask }, boardRows, busy, canSave, chosenDevice, connectedTerminals, deviceKinds (+33 more)

### Community 10 - "Workflows"
Cohesion: 0.12
Nodes (6): initialize_database(), DeviceSetupTests, WebhookTests, WorkflowControlsTests, device_ids(), Workflows

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (35): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+27 more)

### Community 12 - "connect"
Cohesion: 0.07
Nodes (33): create_first_admin(), create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated() (+25 more)

### Community 13 - "test_response_map.py"
Cohesion: 0.16
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 14 - ".validate"
Cohesion: 0.17
Nodes (16): resolve(), ancestors(), dump(), graph(), is_manual_trigger(), iteration_owners(), lookup(), map_values() (+8 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "Package"
Cohesion: 0.10
Nodes (10): DevicePlugin, _control_specs(), _field_spec(), _field_specs(), _localized_text(), _named(), Package, _path() (+2 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "request.py"
Cohesion: 0.18
Nodes (9): resolve_credential(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value(), encode_body() (+1 more)

### Community 19 - "mpu6050/plugin.py"
Cohesion: 0.24
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "invalidate"
Cohesion: 0.10
Nodes (24): activeStepInputs(), addCase(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding(), dismissWorkflowDialog() (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "test_hardware.py"
Cohesion: 0.16
Nodes (7): DeviceInterface, FieldType, option(), output(), PinRole, PluginDeclarationTests, RC522Tests

### Community 24 - "request.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 25 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+9 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.10
Nodes (32): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+24 more)

### Community 30 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "http_json/plugin.py"
Cohesion: 0.12
Nodes (11): resolve_http_fields(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), build_ports(), fields_from_options() (+3 more)

### Community 33 - "HardwareInterfaceTests"
Cohesion: 0.05
Nodes (15): firmware_settings(), open_device(), Pico, open_device(), ShiftRegister, InterfaceEncoder, Context, InfraredReceiverTests (+7 more)

### Community 34 - "_public"
Cohesion: 0.23
Nodes (6): device_ids(), Draft, _public(), Publish, _row(), SaveDraft

### Community 35 - "inspectsOutput"
Cohesion: 0.09
Nodes (23): boundSample(), canTestStep, capability(), conditionMissingSources, conditionValueType, declaredOutput(), hasEffects, inputFields (+15 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.08
Nodes (25): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+17 more)

### Community 38 - "insertStep"
Cohesion: 0.07
Nodes (33): duplicateName, connector(), layout, deviceNameTaken(), addBranches, appendAfterSelected(), chooseAdd(), insertStep() (+25 more)

### Community 39 - "backend/main.py"
Cohesion: 0.05
Nodes (64): scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload, BoardSelection, bus_transaction(), BusTransaction (+56 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "inspectsOutput"
Cohesion: 0.12
Nodes (18): drag(), addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), canDropShownOutput(), dropShownOutput(), outputAt() (+10 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (18): get_device_definition(), connected_definition(), declarations(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options(), public_options() (+10 more)

### Community 43 - "base.py"
Cohesion: 0.23
Nodes (12): action(), ActionSpec, _Capability, event(), EventSpec, FieldChoice, FieldCondition, _FieldMetadata (+4 more)

### Community 44 - "run_test"
Cohesion: 0.16
Nodes (11): run_test(), callback(), action_inputs(), field_value(), fields(), Instance, redact(), clean() (+3 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "source_hooks"
Cohesion: 0.20
Nodes (5): ResultViewer, resolve(), manifest_spec(), source_hooks(), open_device()

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "workflows.py"
Cohesion: 0.08
Nodes (18): device_name_keys(), migrate_http_reference(), retire_plugin_timers(), disconnect(), schedule_loop(), telemetry_loop(), topic_name(), numeric_ports() (+10 more)

### Community 52 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 56 - "ref"
Cohesion: 0.11
Nodes (11): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, props (+3 more)

### Community 57 - "insertStep"
Cohesion: 0.20
Nodes (15): actionOptions, capabilities(), currentDefinition, deviceActions(), matchesPicker(), matchingReadingSourceTypes, pickerSections, sourceActions() (+7 more)

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.10
Nodes (20): capabilities, current, definition, device, instance, instanceId, instances, isSharedI2c (+12 more)

### Community 61 - "PluginFields.vue"
Cohesion: 0.17
Nodes (10): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+2 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "response_map.py"
Cohesion: 0.16
Nodes (12): JavaScriptError, run_js_function(), _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field(), _reduce_values() (+4 more)

### Community 65 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 66 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (11): canLoad, choices, error, loaded, loading, matches, model, models (+3 more)

### Community 67 - "ask"
Cohesion: 0.29
Nodes (5): { confirmation, finish }, route, Confirmation, useAppConfirm(), finish()

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 76 - "plugins/__init__.py"
Cohesion: 0.16
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), DeviceDirection, builtin_directories(), check_package(), configured_outputs() (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.11
Nodes (9): create_driver(), DimmableLED, factory_for(), create(), MockBus, open_bus(), rgb_pin_factory(), _set_state() (+1 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.11
Nodes (19): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, thresholdSourceTypes, componentTypes, devices, enabledWorkflows (+11 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "SharedI2cPins.vue"
Cohesion: 0.33
Nodes (6): pins, usesPin(), pinFill(), pinTitle(), pinUsers(), usedBy()

### Community 89 - "detail.vue"
Cohesion: 0.29
Nodes (6): definition, device, editing, route, store, { t }

### Community 90 - "draftRow"
Cohesion: 0.31
Nodes (9): deviceRow(), deviceWirePath(), draftLabelTextY(), draftLabelTop(), draftRow(), draftWirePath(), pinRowY(), pinWirePath() (+1 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "run.mjs"
Cohesion: 0.25
Nodes (3): [source, resultFile, errorFile, maxResultChars], sourceUrl, helpRoutes

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "PluginPanel.vue"
Cohesion: 0.46
Nodes (7): emit, frame, initialize(), props, receive(), send(), sendState()

### Community 98 - "v2.py"
Cohesion: 0.08
Nodes (16): _read_model(), build(), check_path(), draft_files(), import_archive(), imported_draft(), resolve_draft(), stage() (+8 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "HardwareManager"
Cohesion: 0.08
Nodes (14): board_info(), _match_model(), validate_pin_use(), HardwareManager, copy_package(), DraftAsset, DraftConfiguration, DraftFiles (+6 more)

### Community 102 - "diagnostics.py"
Cohesion: 0.13
Nodes (9): DiagnosticHandler, flush_logs(), logs(), persist_logs(), record_log(), runtimes(), lifespan(), main() (+1 more)

### Community 105 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 106 - "AppModal.vue"
Cohesion: 0.40
Nodes (4): emit, handleKey(), overlay, panel

### Community 107 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 109 - "resetFor"
Cohesion: 0.33
Nodes (6): addFieldFromTree(), defaultsFromSchema(), mappingType(), normaliseFields(), resetFor(), useWorkflowResponse()

### Community 110 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 111 - "rc522/plugin.py"
Cohesion: 0.05
Nodes (17): release_gpio_pins(), open_device(), InfraredReceiver, Converter, open_device(), block_sector(), data_blocks(), is_data() (+9 more)

### Community 113 - "manifest"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

### Community 114 - "HardwarePinout.vue"
Cohesion: 0.40
Nodes (4): dual, pins, props, sides

### Community 115 - "pinAvailable"
Cohesion: 0.21
Nodes (12): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), openCreate(), openEdit(), openPin(), pinAvailable() (+4 more)

### Community 116 - "freeEndpoints"
Cohesion: 0.29
Nodes (7): canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign()

### Community 117 - "BaseModel"
Cohesion: 0.22
Nodes (5): Case, Rule, Step, StepPosition, TestRun

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.22
Nodes (8): complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.50
Nodes (4): pinButtonLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 130 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 148 - "invoke_driver"
Cohesion: 0.19
Nodes (5): invoke_driver(), read_driver(), rgb_channels(), InterfaceBusDevice, InterfaceOutput

### Community 155 - "deviceLabelTop"
Cohesion: 1.00
Nodes (3): deviceLabelHeight(), deviceLabelTextY(), deviceLabelTop()

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1167 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `HardwareInterfaceTests`, `v2.py`, `RoadmapTests`, `PluginV2Tests`, `backend/main.py`, `projects.py`, `plugins/__init__.py`, `run_test`, `workflows.py`, `test_hardware.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016260162601626018 - nodes in this community are weakly interconnected._
- **Why does `HardwareInterfaceTests` connect `HardwareInterfaceTests` to `Package`, `v2.py`, `HardwareManager`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `PluginV2Tests` connect `PluginV2Tests` to `Package`, `v2.py`, `request.py`, `HardwareManager`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._