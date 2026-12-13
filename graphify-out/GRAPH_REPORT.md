# Graph Report - PinPilot  (2026-12-13)

## Corpus Check
- 221 files · ~173,240 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 2801 nodes · 5472 edges · 163 communities (127 shown, 36 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 286 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a23cf040`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- rc522/plugin.py
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- Any
- package.json
- workflow.ts
- invalidate
- run_test
- WorkflowValue.vue
- visit
- usePinpilot.ts
- worker.py
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- Workflows
- plugins/__init__.py
- test_response_map.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- v2.py
- AppSelect.vue
- WorkflowOutput.vue
- gpio_reference/plugin.py
- _public
- auth.py
- diagnostics.vue
- os
- HardwareManager
- run
- plugins.vue
- insertStep
- projects.py
- JsTransformEditor.vue
- response_map.py
- WorkflowCanvas.vue
- request.py
- ProjectTransfer.vue
- SensorHistory
- settings.vue
- sources/index.vue
- base.py
- Package
- downloads/main.py
- PluginActionRunner.vue
- ref
- main
- usesDataSourcesPage
- test_hardware.py
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- board.py
- connect
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- sdk.py
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- backend/main.py
- HttpJsonSource
- log_activity
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- hardware.py
- JsonTree.vue
- PluginCapabilityFields.vue
- backend/main.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- RoadmapTests
- detail.vue
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- workflows.py
- file_reader/plugin.py
- formatCode
- save
- led_char_display/plugin.py
- HardwareInterfaceTests
- AiSource
- BaseModel
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- bindingValue
- bodyText
- AnalogInput
- RemoteButton
- addDevice
- bindingKey
- removeStep
- Message
- useAppAccent.ts
- pluginDevelopment.ts
- definitionFor
- WorkflowWebhookRequest.vue
- coerce_options
- freeEndpoints
- scripts
- pinMessage
- lifespan
- dev-frontend.sh
- InterfaceEncoder
- useAppTheme.ts
- useGpioModeLabel
- ShiftRegister
- exportedDevicePorts
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- ColorRememberingRGBLED
- app.vue
- WorkflowInputRow.vue
- updatePythonBindings
- on_event
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- terminalPin
- addDraft

## God Nodes (most connected - your core abstractions)
1. `connect()` - 85 edges
2. `HardwareManager` - 46 edges
3. `Workflows` - 45 edges
4. `PluginV2Tests` - 43 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 24 edges
8. `gpio_hooks()` - 24 edges
9. `RoadmapTests` - 23 edges
10. `run_test()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `WorkflowControlsTests` --uses--> `Draft`  [INFERRED]
  backend/test_workflows.py → backend/workflows.py

## Import Cycles
- None detected.

## Communities (163 total, 36 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.01
Nodes (129): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+121 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "rc522/plugin.py"
Cohesion: 0.07
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (7): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.15
Nodes (3): PluginV2Tests, _status_output(), _status_spec()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "Any"
Cohesion: 0.11
Nodes (23): BoardSelection, button_callback(), checked_device_name(), create_device(), delete_device(), detach_device(), device_listing(), DeviceConfig (+15 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "invalidate"
Cohesion: 0.09
Nodes (24): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), changeBranch(), containsInvalidBinding(), invalidate() (+16 more)

### Community 14 - "run_test"
Cohesion: 0.16
Nodes (11): run_test(), callback(), action_inputs(), field_value(), fields(), Instance, redact(), clean() (+3 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "visit"
Cohesion: 0.17
Nodes (17): resolve(), ancestors(), dump(), graph(), iteration_owners(), lookup(), map_values(), recorded() (+9 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.07
Nodes (34): duplicateName, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition (+26 more)

### Community 18 - "worker.py"
Cohesion: 0.15
Nodes (6): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, Context, InfraredReceiverTests

### Community 19 - "sampleOutput"
Cohesion: 0.07
Nodes (34): allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources (+26 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.07
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "Workflows"
Cohesion: 0.12
Nodes (5): WorkflowControlsTests, device_ids(), sample_burst(), Workflows, deliver()

### Community 24 - "plugins/__init__.py"
Cohesion: 0.20
Nodes (13): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), load_packages(), package_directory() (+5 more)

### Community 25 - "test_response_map.py"
Cohesion: 0.20
Nodes (17): normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports(), test_configured_outputs() (+9 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.12
Nodes (28): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), explain(), load() (+20 more)

### Community 30 - "v2.py"
Cohesion: 0.10
Nodes (15): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+7 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 33 - "gpio_reference/plugin.py"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 34 - "_public"
Cohesion: 0.20
Nodes (7): device_ids(), Draft, is_manual_trigger(), _public(), Publish, _row(), SaveDraft

### Community 35 - "auth.py"
Cohesion: 0.11
Nodes (16): create_session(), hash_password(), require_user(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.10
Nodes (16): JavaScriptError, run_js_function(), node_executable(), run_node(), open_device(), preview(), resolve(), run() (+8 more)

### Community 38 - "HardwareManager"
Cohesion: 0.14
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 39 - "run"
Cohesion: 0.33
Nodes (6): ensureSelectedSource(), latestTriggerReading(), parseSample(), run(), runSelectedStep(), samplePlaceholder

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.07
Nodes (35): automaticLayout, connector(), layout, addBranches, appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow() (+27 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (17): get_device_definition(), plugin_summaries(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options(), public_options() (+9 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "response_map.py"
Cohesion: 0.17
Nodes (13): _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+5 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.09
Nodes (22): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, emit, expandButton, expanded, finishDrag(), keyboardZoom(), moveWithKeys() (+14 more)

### Community 46 - "request.py"
Cohesion: 0.15
Nodes (10): preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+2 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "SensorHistory"
Cohesion: 0.23
Nodes (4): Recording, SensorHistory, store_sample(), numeric()

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "base.py"
Cohesion: 0.12
Nodes (18): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+10 more)

### Community 52 - "Package"
Cohesion: 0.09
Nodes (12): DevicePlugin, declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named() (+4 more)

### Community 53 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.09
Nodes (14): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, hasActions (+6 more)

### Community 56 - "main"
Cohesion: 0.57
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "test_hardware.py"
Cohesion: 0.10
Nodes (8): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, HttpSourceValidationTests, LightSensorTests, RC522Tests, RotaryEncoderTests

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

### Community 63 - "board.py"
Cohesion: 0.16
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

### Community 64 - "connect"
Cohesion: 0.11
Nodes (14): create_first_admin(), main(), prompt_password(), run_admin(), connect(), get_db_path(), initialize_database(), migrate_http_reference() (+6 more)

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

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 71 - "sdk.py"
Cohesion: 0.29
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 75 - "backend/main.py"
Cohesion: 0.11
Nodes (20): action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction (+12 more)

### Community 76 - "HttpJsonSource"
Cohesion: 0.22
Nodes (4): create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions()

### Community 77 - "log_activity"
Cohesion: 0.11
Nodes (16): DiagnosticHandler, record_log(), scrub(), callback(), copy_plugin(), develop_plugin(), dispatch_event(), emit_activity() (+8 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "hardware.py"
Cohesion: 0.14
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "backend/main.py"
Cohesion: 0.09
Nodes (22): revoke_session(), web_setup_enabled(), auth_session(), health(), HttpPreviewPayload, list_activity(), login(), LoginPayload (+14 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.07
Nodes (15): create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+7 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "RoadmapTests"
Cohesion: 0.09
Nodes (9): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, RoadmapTests, action(), present(), TimedTriggers (+1 more)

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

### Community 90 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.42
Nodes (4): copy_package(), DraftTest, validate(), DevelopmentTests

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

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
Cohesion: 0.36
Nodes (9): emit, frame, initialize(), props, readHostTheme(), receive(), send(), sendState() (+1 more)

### Community 98 - "workflows.py"
Cohesion: 0.16
Nodes (6): device_name_keys(), topic_name(), main(), numeric_ports(), validate_threshold(), valid_webhook_url()

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 103 - "HardwareInterfaceTests"
Cohesion: 0.07
Nodes (6): firmware_settings(), open_device(), Pico, open_device(), RotaryPotentiometer, HardwareInterfaceTests

### Community 104 - "AiSource"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 105 - "BaseModel"
Cohesion: 0.24
Nodes (5): Case, Rule, Step, StepPosition, TestRun

### Community 106 - "AppModal.vue"
Cohesion: 0.33
Nodes (5): emit, handleKey(), modalStack, overlay, panel

### Community 107 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 109 - "resetFor"
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 110 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 111 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 115 - "addDevice"
Cohesion: 0.21
Nodes (13): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), openCreate(), openEdit(), openInterfacePin(), openPin() (+5 more)

### Community 116 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 117 - "removeStep"
Cohesion: 0.22
Nodes (10): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), removeCanvasStep(), removeStep(), review(), selectTriggerDevice(), step() (+2 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.22
Nodes (8): complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile

### Community 122 - "definitionFor"
Cohesion: 0.33
Nodes (6): attachedDevices, definitionFor(), interfaces, parentPinout, upstreamWires(), wiresFor()

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "freeEndpoints"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 137 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 148 - "app.vue"
Cohesion: 0.12
Nodes (14): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+6 more)

### Community 155 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 156 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.18
Nodes (10): lines, pins, props, signals, store, wires, usesPin(), i2cRoutes (+2 more)

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 166 - "addDraft"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1246 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `PluginV2Tests`) actually correct?**
  _`HardwareManager` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.014492753623188406 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `PluginV2Tests`, `HardwareInterfaceTests`, `run_test`, `hardware.py`, `backend/main.py`, `RoadmapTests`, `test_response_map.py`, `test_hardware.py`, `v2.py`, `board.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `lifespan`, `workflows.py`, `auth.py`, `_public`, `PluginV2Tests`, `AiSource`, `Any`, `projects.py`, `log_activity`, `SensorHistory`, `hardware.py`, `visit`, `backend/main.py`, `Workflows`, `plugins/__init__.py`, `RoadmapTests`, `v2.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._