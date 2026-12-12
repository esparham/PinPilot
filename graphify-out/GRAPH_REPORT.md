# Graph Report - PinPilot  (2026-12-12)

## Corpus Check
- 216 files · ~163,904 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2660 nodes · 5262 edges · 157 communities (117 shown, 40 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 294 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `720802d2`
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
- credentials.py
- test_response_map.py
- workflows.py
- WorkflowValue.vue
- Package
- usePinpilot.ts
- InterfaceI2C
- test_hardware.py
- file_logger/plugin.py
- invalidate
- default.vue
- stage
- request.py
- json
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- workflow.ts
- AppSelect.vue
- http_json/plugin.py
- infrared_receiver/plugin.py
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
- downloads/main.py
- ProjectTransfer.vue
- connect
- settings.vue
- sources/index.vue
- timed_triggers.py
- visit
- JsTransformEditor.vue
- PluginActionRunner.vue
- app.vue
- ref
- insertStep
- label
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
- interface_drivers.py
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
- lifespan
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
- Any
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
- cli.py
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
- gpiozero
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
- get
- InterfaceOutput
- coerce_option_value
- deviceLabelTop
- led_char_display/plugin.py

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 46 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 24 edges
8. `Package` - 24 edges
9. `gpio_hooks()` - 24 edges
10. `RoadmapTests` - 23 edges

## Surprising Connections (you probably didn't know these)
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `devices` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/hardware.vue → frontend/app/composables/usePinpilot.ts
- `currentDefinition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/automations.vue → frontend/app/pages/hardware.vue
- `triggerDevices` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/automations.vue → frontend/app/pages/hardware.vue

## Import Cycles
- None detected.

## Communities (157 total, 40 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (116): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+108 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (7): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.12
Nodes (4): _cells(), LCD1602, _normalize(), open_device()

### Community 9 - "hardware.vue"
Cohesion: 0.05
Nodes (41): addingInterface, { ask }, boardRows, busy, canSave, chosenDevice, connectedTerminals, deviceKinds (+33 more)

### Community 10 - "Workflows"
Cohesion: 0.15
Nodes (5): WorkflowControlsTests, device_ids(), Draft, SaveDraft, Workflows

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (35): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+27 more)

### Community 12 - "credentials.py"
Cohesion: 0.12
Nodes (16): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+8 more)

### Community 13 - "test_response_map.py"
Cohesion: 0.20
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 14 - "workflows.py"
Cohesion: 0.26
Nodes (7): ancestors(), graph(), iteration_owners(), map_values(), reference(), step_name(), check_manual_binding()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "Package"
Cohesion: 0.09
Nodes (12): DevicePlugin, declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named() (+4 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 19 - "test_hardware.py"
Cohesion: 0.07
Nodes (12): LGPIOLightSensor, DHTSensor, open_device(), MPU6050, open_device(), DHTTests, HttpSourceValidationTests, LightSensorTests (+4 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "invalidate"
Cohesion: 0.10
Nodes (24): activeStepInputs(), addCase(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding(), dismissWorkflowDialog() (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "stage"
Cohesion: 0.15
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+7 more)

### Community 24 - "request.py"
Cohesion: 0.12
Nodes (11): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), redact_response(), request_sample() (+3 more)

### Community 25 - "json"
Cohesion: 0.15
Nodes (4): initialize_database(), migrate_http_reference(), retire_plugin_timers(), DeviceSetupTests

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+9 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.13
Nodes (26): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), loadWorkflowFromRoute(), parseSample() (+18 more)

### Community 30 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "http_json/plugin.py"
Cohesion: 0.13
Nodes (12): FieldSpec, output(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), _json_option() (+4 more)

### Community 33 - "infrared_receiver/plugin.py"
Cohesion: 0.15
Nodes (11): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests, main(), access(), invoke() (+3 more)

### Community 34 - "_public"
Cohesion: 0.25
Nodes (5): device_ids(), is_manual_trigger(), _public(), Publish, _row()

### Community 35 - "inspectsOutput"
Cohesion: 0.14
Nodes (16): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.10
Nodes (18): get_db_path(), JavaScriptError, run_js_function(), node_executable(), run_node(), open_device(), preview(), resolve() (+10 more)

### Community 38 - "insertStep"
Cohesion: 0.10
Nodes (23): duplicateName, drag(), deviceNameTaken(), appendAfterSelected(), chooseAdd(), insertStep(), manualTrigger, needsValue() (+15 more)

### Community 39 - "backend/main.py"
Cohesion: 0.07
Nodes (38): web_setup_enabled(), action_output(), action_slot(), ai_models(), AiModelsPayload, auth_session(), bus_transaction(), BusTransaction (+30 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "inspectsOutput"
Cohesion: 0.13
Nodes (18): addField(), allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionValueType, declaredOutput(), dropShownOutput() (+10 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (18): device_name_keys(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding() (+10 more)

### Community 43 - "base.py"
Cohesion: 0.07
Nodes (25): board_info(), _match_model(), _read_model(), action(), ActionSpec, _Capability, DeviceDefinition, DeviceInterface (+17 more)

### Community 44 - "run_test"
Cohesion: 0.16
Nodes (12): FieldValueSpec, run_test(), callback(), action_inputs(), field_value(), fields(), Instance, redact() (+4 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "connect"
Cohesion: 0.14
Nodes (8): list_credentials(), connect(), Recording, SensorHistory, store_sample(), numeric(), TimedTriggers, trigger_config()

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "timed_triggers.py"
Cohesion: 0.17
Nodes (9): topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+1 more)

### Community 52 - "visit"
Cohesion: 0.31
Nodes (8): resolve(), dump(), lookup(), recorded(), redact(), validate_logic(), visit(), resolve()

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
Cohesion: 0.17
Nodes (17): actionOptions, capabilities(), currentDefinition, deviceActions(), latestTriggerReading(), matchesPicker(), matchingReadingSourceTypes, pickerSections (+9 more)

### Community 58 - "label"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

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
Nodes (13): select_json_path(), _as_text(), build_ports(), _coerce(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+5 more)

### Community 65 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 66 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (11): canLoad, choices, error, loaded, loading, matches, model, models (+3 more)

### Community 67 - "ask"
Cohesion: 0.15
Nodes (11): { confirmation, finish }, route, remove(), Confirmation, useAppConfirm(), ask(), finish(), deleteDraft() (+3 more)

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 70 - "interface_drivers.py"
Cohesion: 0.09
Nodes (6): ButtonDevice, open_device(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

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
Cohesion: 0.15
Nodes (16): get_setting(), install_package(), list_plugins(), uninstall_plugin(), DeviceDirection, builtin_directories(), check_package(), configured_outputs() (+8 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "lifespan"
Cohesion: 0.09
Nodes (19): DiagnosticHandler, flush_logs(), persist_logs(), record_log(), callback(), disconnect(), dispatch_event(), emit_activity() (+11 more)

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
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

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

### Community 93 - "Any"
Cohesion: 0.15
Nodes (21): scrub(), BoardSelection, button_callback(), checked_device_name(), create_device(), device_listing(), DeviceCreate, devices() (+13 more)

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
Cohesion: 0.13
Nodes (7): install(), prepare(), _public_value(), stage(), _status_output(), _status_spec(), main()

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "HardwareManager"
Cohesion: 0.06
Nodes (8): validate_pin_use(), HardwareManager, firmware_settings(), open_device(), Pico, HardwareInterfaceTests, on_event(), PinAllocationTests

### Community 102 - "diagnostics.py"
Cohesion: 0.16
Nodes (3): logs(), runtimes(), main()

### Community 104 - "cli.py"
Cohesion: 0.19
Nodes (6): create_first_admin(), main(), prompt_password(), run_admin(), RecoveryTests, WebhookTests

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
Cohesion: 0.08
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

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
Cohesion: 0.16
Nodes (13): complete(), execute(), expectedBindings, generateBindings(), jsonObject(), isPythonBindings(), isPythonIdentifier(), PluginDraft (+5 more)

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

### Community 147 - "get"
Cohesion: 0.29
Nodes (5): health(), list_activity(), mqtt_status(), plugin_asset(), plugin_download()

### Community 155 - "deviceLabelTop"
Cohesion: 1.00
Nodes (3): deviceLabelHeight(), deviceLabelTextY(), deviceLabelTop()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1167 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `RoadmapTests`, `PluginV2Tests`, `backend/main.py`, `projects.py`, `base.py`, `plugins/__init__.py`, `run_test`, `test_hardware.py`, `json`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `Instance`) actually correct?**
  _`HardwareManager` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016260162601626018 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `RoadmapTests`, `PluginV2Tests`, `Workflows`, `credentials.py`, `workflows.py`, `request.py`, `json`, `_public`, `os`, `backend/main.py`, `projects.py`, `timed_triggers.py`, `visit`, `plugins/__init__.py`, `lifespan`, `Any`, `diagnostics.py`, `MqttBridge`, `cli.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `PluginV2Tests` connect `PluginV2Tests` to `request.py`, `json`, `HardwareManager`, `Package`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._