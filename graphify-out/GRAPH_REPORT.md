# Graph Report - PinPilot  (2026-12-14)

## Corpus Check
- 226 files · ~180,467 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 2907 nodes · 5749 edges · 168 communities (129 shown, 39 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 307 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9da6282a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- post
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- workflows.py
- package.json
- workflow.ts
- invalidate
- connect
- WorkflowValue.vue
- lifespan
- usePinpilot.ts
- infrared_receiver/plugin.py
- run
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- Workflows
- dropShownOutput
- response_map.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- panel.js
- AppSelect.vue
- WorkflowOutput.vue
- Package
- board.py
- auth.py
- diagnostics.vue
- os
- HardwareManager
- development.py
- plugins.vue
- insertStep
- projects.py
- JsTransformEditor.vue
- infrared_receiver/plugin.py
- WorkflowCanvas.vue
- request.py
- ProjectTransfer.vue
- Pico
- settings.vue
- sources/index.vue
- MqttBridge
- main
- downloads/main.py
- PluginActionRunner.vue
- ref
- backend/main.py
- usesDataSourcesPage
- test_hardware.py
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- Any
- interface_drivers.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- json
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- exportedDevicePorts
- test_response_map.py
- connect
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- WorkflowInputRow.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- rc522/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- HardwareInterfaceTests
- detail.vue
- RoadmapTests
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- cli.py
- file_reader/plugin.py
- formatCode
- save
- plugins/__init__.py
- .add_device
- http_json/plugin.py
- label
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
- base.py
- Message
- useAppAccent.ts
- pluginDevelopment.ts
- definitionFor
- WorkflowWebhookRequest.vue
- gpio_identifiers.py
- freeEndpoints
- scripts
- pinMessage
- diagnostics.py
- dev-frontend.sh
- stored_devices
- useAppTheme.ts
- useGpioModeLabel
- validate_pin_use
- log_activity
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- RotaryPotentiometer
- app.vue
- BoardPinout.vue
- v2.py
- Step
- deviceNameTaken
- ResultViewer
- ShiftRegister
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- terminalPin
- outputStateLabel
- led_char_display/plugin.py
- messages.js

## God Nodes (most connected - your core abstractions)
1. `connect()` - 87 edges
2. `Workflows` - 46 edges
3. `HardwareManager` - 46 edges
4. `PluginV2Tests` - 44 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 24 edges
8. `gpio_hooks()` - 24 edges
9. `Package` - 23 edges
10. `RoadmapTests` - 22 edges

## Surprising Connections (you probably didn't know these)
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `ResolveOverrides` --uses--> `ActionSpec`  [INFERRED]
  backend/plugins/sdk.py → backend/plugins/base.py
- `Package` --uses--> `DeviceDefinition`  [INFERRED]
  backend/plugins/v2.py → backend/plugins/base.py

## Import Cycles
- None detected.

## Communities (168 total, 39 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.01
Nodes (127): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+119 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "post"
Cohesion: 0.13
Nodes (15): web_setup_enabled(), auth_session(), copy_plugin(), develop_plugin(), login(), LoginPayload, logout(), PinPilotStaticFiles (+7 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (43): action, actions, activeFile, { ask }, busy, capability, Device, device (+35 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.08
Nodes (8): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), create(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.15
Nodes (3): PluginV2Tests, _status_output(), _status_spec()

### Community 7 - "history.vue"
Cohesion: 0.05
Nodes (42): { ask }, changing, chart, date(), deleteReadings(), emptyHistoryMessage, error, expandedSampleId (+34 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "workflows.py"
Cohesion: 0.11
Nodes (31): field_value(), numeric_ports(), validate_threshold(), ancestors(), walk(), Case, coerce_binding(), dump() (+23 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "invalidate"
Cohesion: 0.07
Nodes (32): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), collect(), applyTrigger(), changeBranch() (+24 more)

### Community 14 - "connect"
Cohesion: 0.20
Nodes (5): polling_interval(), Recording, SensorHistory, store_sample(), numeric()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (32): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+24 more)

### Community 18 - "infrared_receiver/plugin.py"
Cohesion: 0.18
Nodes (3): InfraredReceiver, EdgeStream, InterfaceEncoder

### Community 19 - "run"
Cohesion: 0.33
Nodes (6): ensureSelectedSource(), latestTriggerReading(), parseSample(), run(), runSelectedStep(), samplePlaceholder

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.07
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "Workflows"
Cohesion: 0.11
Nodes (7): initialize_database(), DeviceSetupTests, WorkflowControlsTests, sample_burst(), Draft, Workflows, deliver()

### Community 24 - "dropShownOutput"
Cohesion: 0.07
Nodes (36): allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources (+28 more)

### Community 25 - "response_map.py"
Cohesion: 0.13
Nodes (14): JavaScriptError, run_js_function(), select_json_path(), _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field() (+6 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatting (+9 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.16
Nodes (22): announce(), capture(), clearWorkflow(), discardDraft(), explain(), load(), loadWorkflowFromRoute(), publish() (+14 more)

### Community 30 - "panel.js"
Cohesion: 0.13
Nodes (43): action(), backups, button(), chooseCollection(), collectFields(), collectionPicker, collections, comparison (+35 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 33 - "Package"
Cohesion: 0.06
Nodes (22): preview_package(), DevicePlugin, run_test(), callback(), resolve(), action_inputs(), _control_specs(), _field_spec() (+14 more)

### Community 34 - "board.py"
Cohesion: 0.20
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 35 - "auth.py"
Cohesion: 0.14
Nodes (14): create_session(), hash_password(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+6 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.11
Nodes (16): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+8 more)

### Community 38 - "HardwareManager"
Cohesion: 0.21
Nodes (3): HardwareManager, MotionSensorTests, on_event()

### Community 39 - "development.py"
Cohesion: 0.16
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.09
Nodes (25): appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding(), insertStep(), manualTrigger, needsValue() (+17 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (20): device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), interface_order(), InterfaceBinding, resolve_binding() (+12 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "infrared_receiver/plugin.py"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "request.py"
Cohesion: 0.11
Nodes (14): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), _json_option(), redact_response() (+6 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "Pico"
Cohesion: 0.16
Nodes (3): firmware_settings(), open_device(), Pico

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "MqttBridge"
Cohesion: 0.12
Nodes (7): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, topic_name(), TimedTriggers, trigger_config()

### Community 52 - "main"
Cohesion: 0.21
Nodes (8): Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond(), send()

### Community 53 - "downloads/main.py"
Cohesion: 0.10
Nodes (18): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+10 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 56 - "backend/main.py"
Cohesion: 0.09
Nodes (21): action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, DeviceAction, devices() (+13 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "test_hardware.py"
Cohesion: 0.09
Nodes (7): LGPIOLightSensor, release_gpio_pins(), open_device(), connected_definition(), declarations(), LightSensorTests, RC522Tests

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

### Community 63 - "Any"
Cohesion: 0.16
Nodes (16): checked_device_name(), control_output(), create_device(), DeviceCommand, DeviceConfig, DeviceCreate, ensure_result_viewer(), evaluate_http_transform() (+8 more)

### Community 64 - "interface_drivers.py"
Cohesion: 0.14
Nodes (5): invoke_driver(), rgb_channels(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput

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

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 71 - "json"
Cohesion: 0.11
Nodes (10): get_db_path(), migrate_http_reference(), retire_plugin_timers(), encode(), filter_clause(), ScheduleClockTests, interval_seconds(), next_occurrence() (+2 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 75 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 76 - "test_response_map.py"
Cohesion: 0.16
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 77 - "connect"
Cohesion: 0.18
Nodes (7): delete_credential(), list_credentials(), connect(), device_ids(), device_ids(), _public(), _row()

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.07
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (8): ColorRememberingRGBLED, create_driver(), DimmableLED, MockBus, open_bus(), rgb_pin_factory(), _set_state(), RotaryEncoderTests

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), device, editing, outputs, route, sourcePanel, store, { t }

### Community 90 - "RoadmapTests"
Cohesion: 0.21
Nodes (3): RoadmapTests, action(), present()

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
Cohesion: 0.18
Nodes (16): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+8 more)

### Community 98 - "cli.py"
Cohesion: 0.19
Nodes (6): create_first_admin(), main(), prompt_password(), run_admin(), RecoveryTests, WebhookTests

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 102 - "plugins/__init__.py"
Cohesion: 0.17
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 104 - "http_json/plugin.py"
Cohesion: 0.14
Nodes (9): create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), build_ports(), fields_from_options(), MappingError (+1 more)

### Community 105 - "label"
Cohesion: 0.14
Nodes (18): automaticLayout, addBranches, invalidMerges, iterationPath, label(), logStatus(), loopScope(), mergeChoices (+10 more)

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
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 117 - "base.py"
Cohesion: 0.09
Nodes (24): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+16 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.15
Nodes (14): addDraft(), complete(), execute(), expectedBindings, generateBindings(), jsonObject(), isPythonBindings(), isPythonIdentifier() (+6 more)

### Community 122 - "definitionFor"
Cohesion: 0.29
Nodes (7): hardwarePinCapability(), attachedDevices, definitionFor(), interfaces, parentPinout, upstreamWires(), wiresFor()

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "gpio_identifiers.py"
Cohesion: 0.14
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 125 - "freeEndpoints"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "diagnostics.py"
Cohesion: 0.12
Nodes (6): DiagnosticHandler, logs(), record_log(), runtimes(), scrub(), main()

### Community 130 - "stored_devices"
Cohesion: 0.18
Nodes (10): BoardSelection, delete_device(), detach_device(), dispatch_event(), deliver(), activate(), require_disconnected(), select_board() (+2 more)

### Community 137 - "log_activity"
Cohesion: 0.24
Nodes (8): button_callback(), callback(), emit_activity(), enqueue_event(), log_activity(), record_published_reading(), report_worker_stop(), read()

### Community 148 - "app.vue"
Cohesion: 0.12
Nodes (14): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+6 more)

### Community 155 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 156 - "v2.py"
Cohesion: 0.15
Nodes (6): require_user(), extract_archive(), install(), prepare(), stage(), main()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 171 - "outputStateLabel"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1276 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `diagnostics.py`, `post`, `stored_devices`, `PluginV2Tests`, `workflows.py`, `connect`, `lifespan`, `Workflows`, `v2.py`, `auth.py`, `projects.py`, `request.py`, `MqttBridge`, `backend/main.py`, `Any`, `json`, `RoadmapTests`, `cli.py`, `plugins/__init__.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `Instance`) actually correct?**
  _`HardwareManager` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.014705882352941176 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `Package`, `board.py`, `validate_pin_use`, `PluginV2Tests`, `.add_device`, `json`, `RoadmapTests`, `base.py`, `backend/main.py`, `test_hardware.py`, `HardwareInterfaceTests`, `v2.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._