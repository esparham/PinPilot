# Graph Report - PinPilot  (2026-12-12)

## Corpus Check
- 219 files · ~165,193 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2707 nodes · 5341 edges · 168 communities (123 shown, 45 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 317 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9ac296e8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- SensorHistory
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- worker.py
- package.json
- workflow.ts
- HardwareManager
- development.py
- WorkflowValue.vue
- Workflows
- usePinpilot.ts
- json
- response_map.py
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- HardwareInterfaceTests
- inspectsOutput
- backend/main.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- exportedDevicePorts
- AppSelect.vue
- test_response_map.py
- value
- RoadmapTests
- workflows.py
- diagnostics.vue
- script_source/plugin.py
- invalidate
- run_test
- plugins.vue
- HardwarePinout.vue
- projects.py
- .contract
- invalidate
- WorkflowCanvas.vue
- timed_triggers.py
- ProjectTransfer.vue
- base.py
- settings.vue
- sources/index.vue
- v2.py
- updatePythonBindings
- JsTransformEditor.vue
- PluginActionRunner.vue
- ref
- WorkflowInputRow.vue
- insertStep
- dropShownOutput
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- ai/plugin.py
- AnalogInput
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- gpiozero
- MqttBridge
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- RemoteButton
- plugins/__init__.py
- RotaryPotentiometer
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- Package
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- workflows.py
- detail.vue
- HttpJsonSource
- ActivityLog
- cpu_temperature/plugin.py
- sdk.py
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- test_v2.py
- file_reader/plugin.py
- formatCode
- PWMController
- app.vue
- coerce_option_value
- InterfaceEncoder
- Any
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- definitionFor
- manifest
- removeStep
- pinAvailable
- endpointsFor
- PluginControls.vue
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- pico_interface/plugin.py
- scripts
- post
- Context
- dev-frontend.sh
- test_hardware.py
- useAppTheme.ts
- useGpioModeLabel
- HardwareDeviceControls.vue
- board.py
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- Worker
- log_activity
- Pico
- mpu6050/plugin.py
- ShiftRegister
- InterfaceI2C
- led_char_display/plugin.py
- lifespan
- run_js_transform
- SharedI2cPins.vue
- ColorRememberingRGBLED
- pinMessage
- DeviceDefinition
- ResultViewer
- on_event

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 49 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 25 edges
8. `Package` - 24 edges
9. `gpio_hooks()` - 24 edges
10. `RoadmapTests` - 23 edges

## Surprising Connections (you probably didn't know these)
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `devices` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/hardware.vue → frontend/app/composables/usePinpilot.ts
- `occupiesGpio()` --calls--> `usesPin()`  [INFERRED]
  frontend/app/pages/hardware.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (168 total, 45 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (116): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+108 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (55): actionPrompt, advanceHint, { ask }, bodyFormat, bodyText(), busy, canAdvance, canSave (+47 more)

### Community 2 - "SensorHistory"
Cohesion: 0.24
Nodes (4): Recording, SensorHistory, store_sample(), numeric()

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (8): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), create(), open_gpio_interface()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (33): changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History, history (+25 more)

### Community 8 - "LCD1602"
Cohesion: 0.17
Nodes (4): _cells(), LCD1602, _normalize(), open_device()

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "worker.py"
Cohesion: 0.19
Nodes (8): Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond(), send()

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "HardwareManager"
Cohesion: 0.18
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 14 - "development.py"
Cohesion: 0.14
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.07
Nodes (31): hasRequestUrl, reviewRequestValue(), add(), availableName(), canBuild, containsBinding(), currentBindingLabel, depth (+23 more)

### Community 16 - "Workflows"
Cohesion: 0.10
Nodes (13): connect(), initialize_database(), migrate_http_reference(), retire_plugin_timers(), WorkflowControlsTests, device_ids(), device_ids(), Draft (+5 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (32): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+24 more)

### Community 18 - "json"
Cohesion: 0.16
Nodes (10): preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+2 more)

### Community 19 - "response_map.py"
Cohesion: 0.16
Nodes (14): _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+6 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 24 - "inspectsOutput"
Cohesion: 0.12
Nodes (18): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+10 more)

### Community 25 - "backend/main.py"
Cohesion: 0.08
Nodes (28): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), auth_session(), copy_plugin(), delete_device() (+20 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.10
Nodes (32): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+24 more)

### Community 30 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "test_response_map.py"
Cohesion: 0.21
Nodes (17): coerce_options(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports(), test_configured_outputs() (+9 more)

### Community 33 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 34 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 35 - "workflows.py"
Cohesion: 0.11
Nodes (17): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+9 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "script_source/plugin.py"
Cohesion: 0.08
Nodes (25): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+17 more)

### Community 38 - "invalidate"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

### Community 39 - "run_test"
Cohesion: 0.17
Nodes (10): run_test(), callback(), resolve(), action_inputs(), fields(), Instance, redact(), clean() (+2 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (20): device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding (+12 more)

### Community 43 - ".contract"
Cohesion: 0.18
Nodes (8): declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named(), _pin_ui()

### Community 44 - "invalidate"
Cohesion: 0.07
Nodes (32): duplicateName, drag(), deviceNameTaken(), addCase(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd() (+24 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "timed_triggers.py"
Cohesion: 0.16
Nodes (8): schedule_loop(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), TimedTriggers, trigger_config(), validate_schedule()

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "base.py"
Cohesion: 0.13
Nodes (18): action(), ActionSpec, _Capability, DeviceDirection, DeviceInterface, event(), EventSpec, FieldChoice (+10 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "v2.py"
Cohesion: 0.21
Nodes (9): FieldValueSpec, install(), prepare(), _public_value(), stage(), _status_output(), _status_spec(), visible() (+1 more)

### Community 52 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, emit (+1 more)

### Community 56 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 57 - "insertStep"
Cohesion: 0.24
Nodes (11): actionOptions, capabilities(), deviceActions(), matchesPicker(), matchingReadingSourceTypes, pickerSections, sourceActions(), sourceTypes (+3 more)

### Community 58 - "dropShownOutput"
Cohesion: 0.13
Nodes (18): addField(), allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionValueType, declaredOutput(), dropShownOutput() (+10 more)

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.13
Nodes (14): capabilities, current, definition, device, instance, instanceId, instances, isSharedI2c (+6 more)

### Community 61 - "PluginFields.vue"
Cohesion: 0.15
Nodes (12): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+4 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "ai/plugin.py"
Cohesion: 0.25
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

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

### Community 70 - "gpiozero"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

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
Cohesion: 0.17
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "Package"
Cohesion: 0.20
Nodes (4): DevicePlugin, extract_archive(), Package, _path()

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
Cohesion: 0.07
Nodes (14): create_driver(), DimmableLED, hex_rgb_channels(), invoke_driver(), MockBus, open_bus(), read_driver(), rgb_channels() (+6 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (18): standaloneSources(), usesDataSourcesPage(), sourceCount, thresholdSourceTypes, componentTypes, devices, enabledWorkflows, hardware (+10 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "workflows.py"
Cohesion: 0.11
Nodes (25): topic_name(), field_value(), numeric_ports(), validate_threshold(), ancestors(), Case, dump(), graph() (+17 more)

### Community 89 - "detail.vue"
Cohesion: 0.29
Nodes (6): definition, device, editing, route, store, { t }

### Community 90 - "HttpJsonSource"
Cohesion: 0.24
Nodes (4): create_http_json(), dynamic_outputs(), HttpJsonSource, HttpSourceValidationTests

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 94 - "run.mjs"
Cohesion: 0.15
Nodes (8): [source, resultFile, errorFile, maxResultChars], sourceUrl, helpRoutes, devDependencies, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, tailwindcss, @tailwindcss/vite

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "PluginPanel.vue"
Cohesion: 0.46
Nodes (7): emit, frame, initialize(), props, receive(), send(), sendState()

### Community 98 - "test_v2.py"
Cohesion: 0.10
Nodes (4): logs(), runtimes(), main(), DeviceSetupTests

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 102 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 105 - "Any"
Cohesion: 0.13
Nodes (21): BoardSelection, button_callback(), checked_device_name(), create_device(), DeviceCreate, ensure_result_viewer(), get_board(), HttpPreviewPayload (+13 more)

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
Cohesion: 0.18
Nodes (11): addFieldFromTree(), defaultsFromSchema(), mappingType(), nextStep(), normaliseFields(), resetFor(), save(), snapshot() (+3 more)

### Community 110 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 111 - "rc522/plugin.py"
Cohesion: 0.08
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 112 - "definitionFor"
Cohesion: 0.22
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 113 - "manifest"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

### Community 114 - "removeStep"
Cohesion: 0.16
Nodes (15): activeStepInputs(), ancestors(), applyTrigger(), containsInvalidBinding(), dismissWorkflowDialog(), invalidBindings, load(), predecessors (+7 more)

### Community 115 - "pinAvailable"
Cohesion: 0.18
Nodes (15): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), occupiesGpio(), openCreate(), openEdit(), openInterfacePin() (+7 more)

### Community 116 - "endpointsFor"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 117 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.22
Nodes (8): complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "pico_interface/plugin.py"
Cohesion: 0.11
Nodes (10): create_first_admin(), main(), prompt_password(), run_admin(), get_db_path(), firmware_settings(), open_device(), resolve() (+2 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "post"
Cohesion: 0.14
Nodes (15): action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction, DeviceCommand (+7 more)

### Community 128 - "Context"
Cohesion: 0.19
Nodes (4): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream

### Community 130 - "test_hardware.py"
Cohesion: 0.12
Nodes (6): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests

### Community 133 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 137 - "board.py"
Cohesion: 0.18
Nodes (4): board_info(), _match_model(), _read_model(), validate_pin_use()

### Community 154 - "log_activity"
Cohesion: 0.15
Nodes (12): callback(), disconnect(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity(), publish_action() (+4 more)

### Community 156 - "mpu6050/plugin.py"
Cohesion: 0.24
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 160 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 161 - "run_js_transform"
Cohesion: 0.38
Nodes (3): JavaScriptError, run_js_function(), run_js_transform()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.40
Nodes (4): pins, props, store, usesPin()

### Community 164 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1197 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `test_v2.py`, `test_hardware.py`, `RoadmapTests`, `PluginV2Tests`, `run_test`, `board.py`, `projects.py`, `development.py`, `base.py`, `HardwareInterfaceTests`, `backend/main.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016260162601626018 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `Workflows` to `lifespan`, `test_v2.py`, `workflows.py`, `SensorHistory`, `RoadmapTests`, `PluginV2Tests`, `MqttBridge`, `Any`, `projects.py`, `plugins/__init__.py`, `timed_triggers.py`, `workflows.py`, `backend/main.py`, `log_activity`, `pico_interface/plugin.py`, `ai/plugin.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.03125 - nodes in this community are weakly interconnected._
- **Why does `LCD1602` connect `LCD1602` to `._byte`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._