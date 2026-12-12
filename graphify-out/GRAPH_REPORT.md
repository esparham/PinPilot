# Graph Report - PinPilot  (2026-12-12)

## Corpus Check
- 218 files · ~164,830 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2693 nodes · 5325 edges · 155 communities (113 shown, 42 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 317 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ca55d6f3`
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
- worker.py
- package.json
- .validate
- HardwareManager
- development.py
- WorkflowValue.vue
- connect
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
- test_hardware.py
- workflows.py
- diagnostics.vue
- script_source/plugin.py
- invalidate
- run_test
- plugins.vue
- HardwarePinout.vue
- projects.py
- v2.py
- removeStep
- WorkflowCanvas.vue
- workflows.py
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
- Draft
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
- ButtonDevice
- numericPorts
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- RemoteButton
- plugins/__init__.py
- RotaryPotentiometer
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- dht22/plugin.py
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- save
- detail.vue
- HttpJsonSource
- ActivityLog
- cpu_temperature/plugin.py
- sdk.py
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- connect
- file_reader/plugin.py
- formatCode
- migrate_http_reference
- LEDDevice
- coerce_option_value
- InterfaceEncoder
- bodyText
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- definitionFor
- manifest
- ResultViewer
- pinAvailable
- endpointsFor
- PluginControls.vue
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- gpiozero
- scripts
- redact
- Context
- dev-frontend.sh
- useAppTheme.ts
- useGpioModeLabel
- HardwareDeviceControls.vue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- Worker
- main
- interface_drivers.py
- led_char_display/plugin.py
- SharedI2cPins.vue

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
10. `definitionFor()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `spec()` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/components/HardwareWiring.vue → frontend/app/pages/hardware.vue
- `wiresFor()` --calls--> `hardwarePinCapability()`  [INFERRED]
  frontend/app/components/HardwareWiring.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (155 total, 42 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (118): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+110 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "RoadmapTests"
Cohesion: 0.07
Nodes (13): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, Recording, SensorHistory, store_sample(), RoadmapTests (+5 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (33): changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History, history (+25 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device(), open_device(), PWMController (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.05
Nodes (45): addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField, connectedTerminals, deviceKinds (+37 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - ".validate"
Cohesion: 0.21
Nodes (12): ancestors(), coerce_binding(), graph(), iteration_owners(), map_values(), reference(), resolve_action_input(), step_name() (+4 more)

### Community 13 - "HardwareManager"
Cohesion: 0.09
Nodes (11): board_info(), _match_model(), validate_pin_use(), HardwareManager, copy_package(), DraftTest, validate(), DevelopmentTests (+3 more)

### Community 14 - "development.py"
Cohesion: 0.10
Nodes (13): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+5 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.06
Nodes (38): hasRequestUrl, reviewRequestValue(), drop(), selected, add(), applyBinding(), availableName(), binding (+30 more)

### Community 16 - "connect"
Cohesion: 0.13
Nodes (5): initialize_database(), WorkflowControlsTests, device_ids(), is_manual_trigger(), Workflows

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (32): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+24 more)

### Community 18 - "json"
Cohesion: 0.20
Nodes (9): extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value(), encode_body() (+1 more)

### Community 19 - "response_map.py"
Cohesion: 0.11
Nodes (18): JavaScriptError, run_js_function(), dynamic_outputs(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options() (+10 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.10
Nodes (27): attachedPins(), boardHeader, boardPinControls, childrenByParent, chip(), configuredPins(), emit, interfacePinControls() (+19 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 24 - "inspectsOutput"
Cohesion: 0.08
Nodes (32): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources, conditionValueType (+24 more)

### Community 25 - "backend/main.py"
Cohesion: 0.05
Nodes (72): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload (+64 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.10
Nodes (34): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), dismissWorkflowDialog(), explain() (+26 more)

### Community 30 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "test_response_map.py"
Cohesion: 0.18
Nodes (19): configured_outputs(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 33 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 34 - "test_hardware.py"
Cohesion: 0.14
Nodes (9): DeviceDirection, DeviceInterface, FieldType, option(), output(), PinRole, LGPIOLightSensor, LightSensorTests (+1 more)

### Community 35 - "workflows.py"
Cohesion: 0.10
Nodes (17): create_session(), hash_password(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+9 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "script_source/plugin.py"
Cohesion: 0.08
Nodes (25): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+17 more)

### Community 38 - "invalidate"
Cohesion: 0.05
Nodes (43): duplicateName, connector(), layout, drag(), deviceNameTaken(), addBranches, bindingLabel(), insertStep() (+35 more)

### Community 39 - "run_test"
Cohesion: 0.19
Nodes (8): run_test(), callback(), resolve(), Instance, redact(), clean(), collect(), lookup()

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 42 - "projects.py"
Cohesion: 0.11
Nodes (22): _read_model(), device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order() (+14 more)

### Community 43 - "v2.py"
Cohesion: 0.14
Nodes (9): DevicePlugin, extract_archive(), _field_specs(), _https_url(), _localized_text(), _named(), Package, _path() (+1 more)

### Community 44 - "removeStep"
Cohesion: 0.09
Nodes (23): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding() (+15 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "workflows.py"
Cohesion: 0.17
Nodes (10): topic_name(), numeric_ports(), validate_threshold(), Case, Publish, Rule, Step, StepPosition (+2 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "base.py"
Cohesion: 0.17
Nodes (13): action(), ActionSpec, _Capability, DeviceDefinition, event(), EventSpec, FieldChoice, FieldCondition (+5 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "v2.py"
Cohesion: 0.17
Nodes (13): declarations(), action_inputs(), _control_specs(), _field_spec(), field_value(), fields(), install(), prepare() (+5 more)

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
Cohesion: 0.10
Nodes (13): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+5 more)

### Community 56 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 57 - "insertStep"
Cohesion: 0.27
Nodes (10): actionOptions, capabilities(), deviceActions(), matchesPicker(), matchingReadingSourceTypes, pickerSections, sourceActions(), stepIcon() (+2 more)

### Community 58 - "Draft"
Cohesion: 0.24
Nodes (5): device_ids(), Draft, _public(), _row(), SaveDraft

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
Cohesion: 0.23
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

### Community 71 - "numericPorts"
Cohesion: 0.15
Nodes (13): appendAfterSelected(), chooseAdd(), needsValue(), numericDevices, numericPorts(), openDefaultInputs(), openStep(), select() (+5 more)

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
Cohesion: 0.18
Nodes (15): get_db_path(), get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), load_packages() (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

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
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.11
Nodes (19): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, thresholdSourceTypes, componentTypes, devices, enabledWorkflows (+11 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 89 - "detail.vue"
Cohesion: 0.29
Nodes (6): definition, device, editing, route, store, { t }

### Community 90 - "HttpJsonSource"
Cohesion: 0.32
Nodes (3): create_http_json(), HttpJsonSource, HttpSourceValidationTests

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

### Community 98 - "connect"
Cohesion: 0.06
Nodes (20): create_first_admin(), require_user(), main(), prompt_password(), run_admin(), connect(), flush_logs(), logs() (+12 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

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
Cohesion: 0.07
Nodes (13): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+5 more)

### Community 112 - "definitionFor"
Cohesion: 0.22
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfacePinLabel, interfaces (+2 more)

### Community 113 - "manifest"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

### Community 115 - "pinAvailable"
Cohesion: 0.18
Nodes (15): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), occupiesGpio(), openCreate(), openEdit(), openInterfacePin() (+7 more)

### Community 116 - "endpointsFor"
Cohesion: 0.25
Nodes (9): canUseParent(), compatibleInterfaces, connectionComplete, endpointOptions(), endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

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

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "redact"
Cohesion: 0.60
Nodes (3): dump(), recorded(), redact()

### Community 128 - "Context"
Cohesion: 0.14
Nodes (6): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, Context, InfraredReceiverTests

### Community 133 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 154 - "main"
Cohesion: 0.73
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 158 - "interface_drivers.py"
Cohesion: 0.12
Nodes (7): read_driver(), open_device(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput, InterfaceSwitch, open_gpio_interface()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.40
Nodes (4): pins, props, store, usesPin()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1188 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `RoadmapTests`, `workflows.py`, `migrate_http_reference`, `PluginV2Tests`, `projects.py`, `plugins/__init__.py`, `.validate`, `workflows.py`, `connect`, `backend/main.py`, `Draft`, `ai/plugin.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016129032258064516 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `test_hardware.py`, `connect`, `RoadmapTests`, `PluginV2Tests`, `run_test`, `projects.py`, `development.py`, `HardwareInterfaceTests`, `backend/main.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._