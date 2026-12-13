# Graph Report - PinPilot  (2026-12-13)

## Corpus Check
- 219 files · ~166,065 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .Dockerfile 1)

## Summary
- 2723 nodes · 5360 edges · 157 communities (116 shown, 41 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 294 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fcecc99d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- HardwareInterfaceTests
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- WorkflowInputRow.vue
- package.json
- workflow.ts
- invalidate
- v2.py
- WorkflowValue.vue
- Workflows
- usePinpilot.ts
- request.py
- test_response_map.py
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- HardwareManager
- inspectsOutput
- backend/main.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- .validate
- AppSelect.vue
- WorkflowOutput.vue
- ButtonDevice
- RoadmapTests
- workflows.py
- diagnostics.vue
- script_source/plugin.py
- insertStep
- v2.py
- plugins.vue
- HardwarePinout.vue
- projects.py
- downloads/main.py
- run_test
- WorkflowCanvas.vue
- Pico
- ProjectTransfer.vue
- dht22/plugin.py
- settings.vue
- sources/index.vue
- exportedDevicePorts
- connect
- JsTransformEditor.vue
- PluginActionRunner.vue
- ref
- interface_drivers.py
- pickerSections
- InterfaceOutput
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- _public
- AnalogInput
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- updatePythonBindings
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
- BaseModel
- JsonTree.vue
- PluginCapabilityFields.vue
- LEDDevice
- gpiozero_factory.py
- usesDataSourcesPage
- dev-backend.sh
- ShiftRegister
- detail.vue
- Worker
- ActivityLog
- cpu_temperature/plugin.py
- response_map.py
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- workflows.py
- file_reader/plugin.py
- formatCode
- http_json/plugin.py
- app.vue
- test_hardware.py
- main
- initialize_database
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- definitionFor
- manifest
- BoardPinout.vue
- pinAvailable
- endpointsFor
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- .test_bundled_pir_reports_motion_and_clear
- scripts
- pinMessage
- Context
- dev-frontend.sh
- json
- useAppTheme.ts
- useGpioModeLabel
- HardwareDeviceControls.vue
- sdk.py
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- diagnostics.py
- save
- bodyText
- led_char_display/plugin.py
- SharedI2cPins.vue

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 47 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `gpio_hooks()` - 24 edges
8. `HardwareInterfaceTests` - 23 edges
9. `RoadmapTests` - 23 edges
10. `run_test()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `get_board()` --indirect_call--> `i2c_header_routes()`  [INFERRED]
  backend/main.py → backend/board.py
- `HardwareManager` --uses--> `Instance`  [INFERRED]
  backend/hardware.py → backend/plugins/v2.py

## Import Cycles
- None detected.

## Communities (157 total, 41 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (118): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+110 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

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
Nodes (10): _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device(), open_device(), PWMController (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (53): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+45 more)

### Community 10 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.05
Nodes (43): duplicateName, connector(), layout, drag(), deviceNameTaken(), addBranches, bindingLabel(), insertStep() (+35 more)

### Community 13 - "invalidate"
Cohesion: 0.09
Nodes (23): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding() (+15 more)

### Community 14 - "v2.py"
Cohesion: 0.15
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.06
Nodes (38): hasRequestUrl, reviewRequestValue(), drop(), selected, add(), applyBinding(), availableName(), binding (+30 more)

### Community 16 - "Workflows"
Cohesion: 0.14
Nodes (5): WorkflowControlsTests, device_ids(), Draft, SaveDraft, Workflows

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (32): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+24 more)

### Community 18 - "request.py"
Cohesion: 0.11
Nodes (14): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), _json_option(), redact_response() (+6 more)

### Community 19 - "test_response_map.py"
Cohesion: 0.16
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 24 - "inspectsOutput"
Cohesion: 0.08
Nodes (32): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources, conditionValueType (+24 more)

### Community 25 - "backend/main.py"
Cohesion: 0.05
Nodes (70): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload (+62 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.10
Nodes (34): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), dismissWorkflowDialog(), explain() (+26 more)

### Community 30 - ".validate"
Cohesion: 0.19
Nodes (14): ancestors(), dump(), graph(), iteration_owners(), lookup(), map_values(), recorded(), redact() (+6 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 34 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 35 - "workflows.py"
Cohesion: 0.14
Nodes (15): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+7 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "script_source/plugin.py"
Cohesion: 0.09
Nodes (15): get_db_path(), node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files() (+7 more)

### Community 38 - "insertStep"
Cohesion: 0.15
Nodes (13): appendAfterSelected(), chooseAdd(), needsValue(), numericDevices, numericPorts(), openDefaultInputs(), openStep(), select() (+5 more)

### Community 39 - "v2.py"
Cohesion: 0.06
Nodes (36): plugin_asset(), action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin (+28 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 42 - "projects.py"
Cohesion: 0.11
Nodes (23): device_name_keys(), device_listing(), project_import(), project_preview(), configured_outputs(), get_device_definition(), plugin_summaries(), connected_definition() (+15 more)

### Community 43 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 44 - "run_test"
Cohesion: 0.19
Nodes (7): run_test(), callback(), resolve(), Instance, redact(), clean(), collect()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "Pico"
Cohesion: 0.19
Nodes (3): firmware_settings(), open_device(), Pico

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

### Community 51 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 52 - "connect"
Cohesion: 0.11
Nodes (12): delete_credential(), list_credentials(), connect(), disconnect(), schedule_loop(), telemetry_loop(), Recording, SensorHistory (+4 more)

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 56 - "interface_drivers.py"
Cohesion: 0.11
Nodes (6): open_device(), EdgeStream, InterfaceBusDevice, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

### Community 57 - "pickerSections"
Cohesion: 0.27
Nodes (10): actionOptions, capabilities(), deviceActions(), matchesPicker(), matchingReadingSourceTypes, pickerSections, sourceActions(), stepIcon() (+2 more)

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

### Community 63 - "_public"
Cohesion: 0.27
Nodes (5): device_ids(), is_manual_trigger(), _public(), Publish, _row()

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

### Community 70 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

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
Nodes (14): delete_device(), detach_device(), get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package() (+6 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "BaseModel"
Cohesion: 0.22
Nodes (5): Case, Rule, Step, StepPosition, TestRun

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 86 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (19): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, thresholdSourceTypes, componentTypes, devices, enabledWorkflows (+11 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 89 - "detail.vue"
Cohesion: 0.29
Nodes (6): definition, device, editing, route, store, { t }

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "response_map.py"
Cohesion: 0.13
Nodes (14): JavaScriptError, run_js_function(), select_json_path(), _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field() (+6 more)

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

### Community 98 - "workflows.py"
Cohesion: 0.13
Nodes (11): topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+3 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "http_json/plugin.py"
Cohesion: 0.14
Nodes (9): create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), build_ports(), fields_from_options(), MappingError (+1 more)

### Community 102 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 103 - "test_hardware.py"
Cohesion: 0.10
Nodes (14): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+6 more)

### Community 104 - "main"
Cohesion: 0.57
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 105 - "initialize_database"
Cohesion: 0.14
Nodes (10): create_first_admin(), main(), prompt_password(), run_admin(), install(), prepare(), stage(), main() (+2 more)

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

### Community 112 - "definitionFor"
Cohesion: 0.22
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 113 - "manifest"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

### Community 114 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 115 - "pinAvailable"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "endpointsFor"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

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

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "Context"
Cohesion: 0.22
Nodes (5): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests

### Community 130 - "json"
Cohesion: 0.13
Nodes (5): initialize_database(), migrate_http_reference(), retire_plugin_timers(), main(), DeviceSetupTests

### Community 133 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 137 - "sdk.py"
Cohesion: 0.29
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 148 - "diagnostics.py"
Cohesion: 0.16
Nodes (6): flush_logs(), logs(), persist_logs(), runtimes(), lifespan(), LifespanTests

### Community 156 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1205 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `json`, `HardwareInterfaceTests`, `workflows.py`, `RoadmapTests`, `PluginV2Tests`, `test_hardware.py`, `run_test`, `.add_package_instance`, `backend/main.py`, `.test_bundled_pir_reports_motion_and_clear`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `HardwareInterfaceTests`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016129032258064516 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `json`, `workflows.py`, `workflows.py`, `script_source/plugin.py`, `PluginV2Tests`, `MqttBridge`, `RoadmapTests`, `initialize_database`, `projects.py`, `plugins/__init__.py`, `Workflows`, `request.py`, `diagnostics.py`, `backend/main.py`, `.validate`, `_public`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `PluginV2Tests` connect `PluginV2Tests` to `json`, `request.py`, `v2.py`, `HardwareManager`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._