# Graph Report - PinPilot  (2026-12-13)

## Corpus Check
- 221 files · ~169,529 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 2757 nodes · 5408 edges · 164 communities (125 shown, 39 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 295 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `aaec7991`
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
- backend/main.py
- package.json
- workflow.ts
- ancestors
- hardware.py
- WorkflowValue.vue
- HardwareInterfaceTests
- usePinpilot.ts
- interface_drivers.py
- response_map.py
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- HardwareManager
- inspectsOutput
- connect
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- development.py
- AppSelect.vue
- WorkflowOutput.vue
- ButtonDevice
- RoadmapTests
- workflows.py
- diagnostics.vue
- json
- test_response_map.py
- inspectsOutput
- plugins.vue
- Any
- projects.py
- JsTransformEditor.vue
- WorkflowInputRow.vue
- WorkflowCanvas.vue
- invalidate
- ProjectTransfer.vue
- sensor_history.py
- settings.vue
- sources/index.vue
- base.py
- run_test
- downloads/main.py
- PluginActionRunner.vue
- ref
- connect
- usesDataSourcesPage
- test_hardware.py
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- on_event
- lifespan
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- InterfaceOutput
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- ai/plugin.py
- plugins/__init__.py
- post
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- PWMController
- JsonTree.vue
- PluginCapabilityFields.vue
- mpu6050/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- label
- detail.vue
- LEDDevice
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- stored_devices
- file_reader/plugin.py
- formatCode
- standaloneSources
- led_char_display/plugin.py
- board.py
- RotaryPotentiometer
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- HttpJsonSource
- ResultViewer
- AnalogInput
- RemoteButton
- addDevice
- InterfaceBusDevice
- MqttBridge
- Message
- useAppAccent.ts
- pluginDevelopment.ts
- definitionFor
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- freeEndpoints
- scripts
- pinMessage
- Context
- dev-frontend.sh
- json
- useAppTheme.ts
- useGpioModeLabel
- controlActive
- workflows.py
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- app.vue
- sdk.py
- BoardPinout.vue
- exportedDevicePorts
- coerce_option_value
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- deviceNameTaken
- terminalPin
- updatePythonBindings
- addDraft

## God Nodes (most connected - your core abstractions)
1. `connect()` - 84 edges
2. `HardwareManager` - 46 edges
3. `PluginV2Tests` - 43 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `gpio_hooks()` - 24 edges
8. `HardwareInterfaceTests` - 23 edges
9. `RoadmapTests` - 23 edges
10. `definitionFor()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `InfraredReceiver` --uses--> `EdgeStream`  [INFERRED]
  backend/plugins/hardware/infrared_receiver/plugin.py → backend/plugins/interface_drivers.py

## Import Cycles
- None detected.

## Communities (164 total, 39 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (120): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+112 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (55): actionPrompt, advanceHint, { ask }, bodyFormat, bodyText(), busy, canAdvance, canSave (+47 more)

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
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.08
Nodes (10): DevicePlugin, declarations(), PluginV2Tests, _https_url(), _localized_text(), Package, _path(), _pin_ui() (+2 more)

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "backend/main.py"
Cohesion: 0.08
Nodes (27): revoke_session(), web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), auth_session(), copy_plugin() (+19 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "ancestors"
Cohesion: 0.25
Nodes (8): activeStepInputs(), ancestors(), containsInvalidBinding(), invalidBindings, predecessors, replayStep(), sourceSaved(), stepSourceSaved()

### Community 14 - "hardware.py"
Cohesion: 0.15
Nodes (7): logs(), runtimes(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.07
Nodes (31): hasRequestUrl, reviewRequestValue(), add(), availableName(), canBuild, containsBinding(), currentBindingLabel, depth (+23 more)

### Community 16 - "HardwareInterfaceTests"
Cohesion: 0.07
Nodes (6): firmware_settings(), open_device(), Pico, open_device(), ShiftRegister, HardwareInterfaceTests

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (30): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+22 more)

### Community 18 - "interface_drivers.py"
Cohesion: 0.12
Nodes (5): open_device(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

### Community 19 - "response_map.py"
Cohesion: 0.15
Nodes (15): JavaScriptError, run_js_function(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields() (+7 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "HardwareManager"
Cohesion: 0.14
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 24 - "inspectsOutput"
Cohesion: 0.12
Nodes (20): drag(), addField(), allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+12 more)

### Community 25 - "connect"
Cohesion: 0.07
Nodes (27): WorkflowControlsTests, ancestors(), Case, device_ids(), Draft, dump(), graph(), is_manual_trigger() (+19 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.09
Nodes (38): remove(), ask(), announce(), applyTrigger(), capture(), clearWorkflow(), closeTriggerSourceBuilder(), discardDraft() (+30 more)

### Community 30 - "development.py"
Cohesion: 0.09
Nodes (19): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive() (+11 more)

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
Cohesion: 0.11
Nodes (16): create_session(), hash_password(), require_user(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "json"
Cohesion: 0.12
Nodes (15): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+7 more)

### Community 38 - "test_response_map.py"
Cohesion: 0.19
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 39 - "inspectsOutput"
Cohesion: 0.10
Nodes (22): canTestStep, capability(), conditionMissingSources, ensureSelectedSource(), hasEffects, inputFields, inspecting, inspectionResult (+14 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "Any"
Cohesion: 0.20
Nodes (12): BoardSelection, checked_device_name(), create_device(), DeviceConfig, DeviceCreate, ensure_result_viewer(), get_board(), select_board() (+4 more)

### Community 42 - "projects.py"
Cohesion: 0.12
Nodes (20): device_listing(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding() (+12 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "invalidate"
Cohesion: 0.09
Nodes (26): addCase(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd(), copySourceToWorkflow(), insertStep(), invalidate() (+18 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "sensor_history.py"
Cohesion: 0.23
Nodes (4): Recording, SensorHistory, store_sample(), numeric()

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "base.py"
Cohesion: 0.11
Nodes (19): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+11 more)

### Community 52 - "run_test"
Cohesion: 0.09
Nodes (14): DraftTest, run_test(), callback(), resolve(), validate(), DevelopmentTests, action_inputs(), _control_specs() (+6 more)

### Community 53 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 56 - "connect"
Cohesion: 0.09
Nodes (14): create_first_admin(), main(), prompt_password(), run_admin(), connect(), device_name_keys(), get_db_path(), initialize_database() (+6 more)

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

### Community 64 - "lifespan"
Cohesion: 0.11
Nodes (15): flush_logs(), persist_logs(), button_callback(), callback(), disconnect(), emit_activity(), enqueue_event(), lifespan() (+7 more)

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

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 75 - "ai/plugin.py"
Cohesion: 0.26
Nodes (4): AiSource, create_ai(), preview(), AiCredentialTests

### Community 76 - "plugins/__init__.py"
Cohesion: 0.17
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 77 - "post"
Cohesion: 0.14
Nodes (15): action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction, DeviceCommand (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "mpu6050/plugin.py"
Cohesion: 0.23
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.22
Nodes (9): enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows, store (+1 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "label"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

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
Cohesion: 0.27
Nodes (11): font, emit, frame, initialize(), props, readHostTheme(), receive(), send() (+3 more)

### Community 98 - "stored_devices"
Cohesion: 0.16
Nodes (13): delete_device(), detach_device(), dispatch_event(), deliver(), HttpPreviewPayload, activate(), PackagePreviewPayload, preview_http_source() (+5 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "standaloneSources"
Cohesion: 0.50
Nodes (4): standaloneSources(), sourceCount, sources, sources

### Community 103 - "board.py"
Cohesion: 0.16
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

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
Cohesion: 0.22
Nodes (10): confirmDiscard(), emit, nextStep(), requestClose(), save(), setBody(), testSource(), testWorkflowRequest() (+2 more)

### Community 111 - "HttpJsonSource"
Cohesion: 0.18
Nodes (6): create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), port_definitions()

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 117 - "MqttBridge"
Cohesion: 0.15
Nodes (4): schedule_loop(), MqttBridge, TimedTriggers, trigger_config()

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.22
Nodes (8): complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile

### Community 122 - "definitionFor"
Cohesion: 0.20
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

### Community 125 - "freeEndpoints"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "Context"
Cohesion: 0.16
Nodes (11): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests, main(), access(), invoke() (+3 more)

### Community 130 - "json"
Cohesion: 0.15
Nodes (11): list_models(), local_base_url(), provider_request(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path() (+3 more)

### Community 133 - "controlActive"
Cohesion: 0.67
Nodes (3): active, controlActive(), switchedOn

### Community 137 - "workflows.py"
Cohesion: 0.13
Nodes (7): topic_name(), main(), field_value(), numeric_ports(), validate_threshold(), resolve_action_input(), valid_webhook_url()

### Community 148 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 155 - "sdk.py"
Cohesion: 0.21
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 157 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 159 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 171 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 178 - "addDraft"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1224 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `RoadmapTests`, `PluginV2Tests`, `board.py`, `test_response_map.py`, `backend/main.py`, `hardware.py`, `HardwareInterfaceTests`, `run_test`, `connect`, `test_hardware.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `PluginV2Tests`) actually correct?**
  _`HardwareManager` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015503875968992248 - nodes in this community are weakly interconnected._
- **Why does `PluginV2Tests` connect `PluginV2Tests` to `connect`, `json`, `test_response_map.py`, `HardwareManager`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.03125 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._