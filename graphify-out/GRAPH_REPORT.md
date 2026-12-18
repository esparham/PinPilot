# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 311 files · ~204,543 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3349 nodes · 6652 edges · 191 communities (141 shown, 50 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 471 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e7f2419f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- BoardPinout.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- HardwareInterfaceTests
- package.json
- Workflows
- Panel.vue
- rc522/plugin.py
- WorkflowValue.vue
- HardwareManager
- usePinpilot.ts
- MqttBridge
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- LGPIOLightSensor
- sqlite_database/plugin.py
- response_map.py
- JsCodeEditor.vue
- board.py
- PluginQuickControl.vue
- t
- Any
- AppSelect.vue
- index.ts
- json
- Pico
- connect
- diagnostics.vue
- os
- workflow.ts
- vscode-extension/package.json
- plugins.vue
- invalidate
- projects.py
- JsTransformEditor.vue
- db.py
- WorkflowCanvas.vue
- interface_drivers.py
- ProjectTransfer.vue
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- preview.cjs
- backend/main.py
- PluginView
- PluginActionRunner.vue
- ref
- ai/plugin.py
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- RC522
- starter-projects.vue
- test_roadmap.py
- extension.ts
- gpiozero
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- WorkflowOutput.vue
- FieldMapper.vue
- run
- login.vue
- exportedDevicePorts
- test_response_map.py
- run
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- PluginPanel.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- gpio_reference/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- Context
- detail.vue
- compilerOptions
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- panels.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- AppCodeEditor.vue
- led_char_display/plugin.py
- file_reader/plugin.py
- AppButton.vue
- lifespan
- plugins/__init__.py
- .add_device
- http_json/plugin.py
- sdk.py
- AppModal.vue
- JsonNode.vue
- HttpRequestLayout.vue
- diagnostics.py
- removeStep
- vue
- WorkflowInputRow.vue
- AnalogInput
- RemoteButton
- addDevice
- AppDataGrid.vue
- v2.py
- Message
- useAppAccent.ts
- main.ts
- definitionFor
- WorkflowWebhookRequest.vue
- validate_pin_use
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- development.py
- useAppTheme.ts
- useGpioModeLabel
- AppMenu.vue
- chooseCollection
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- ancestors
- app.vue
- AppDropzone.vue
- worker.py
- auth.py
- loadMessages
- deviceNameTaken
- EmailClient
- Message
- resetFor
- SharedI2cPins.vue
- RotaryPotentiometer
- terminalPin
- check.mjs
- FakeSMTP
- InterfaceOutput
- emit
- setup.js
- email_client/plugin.py
- HardwareDeviceControls.vue
- formatDate
- CredentialPicker.vue
- save
- ResultViewer
- AppAccordion.vue
- test_v2.py
- AppRangeSlider.vue
- value
- ._dav_request
- request
- FakeIMAP
- coerce_option_value
- ._list_notes
- safeHtml
- bodyText
- useAppearancePreferences.ts
- visit

## God Nodes (most connected - your core abstractions)
1. `t()` - 142 edges
2. `connect()` - 87 edges
3. `HardwareManager` - 52 edges
4. `Workflows` - 46 edges
5. `PluginV2Tests` - 44 edges
6. `LCD1602` - 35 edges
7. `EmailClient` - 30 edges
8. `HardwareInterfaceTests` - 29 edges
9. `initialize_database()` - 28 edges
10. `gpio_hooks()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `timeLabel()` --calls--> `t()`  [INFERRED]
  frontend/app/components/ActivityFeed.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `loadModels()` --calls--> `t()`  [INFERRED]
  frontend/app/components/AiModelPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `controls` --calls--> `t()`  [INFERRED]
  frontend/app/components/BoardPinout.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `header` --calls--> `t()`  [INFERRED]
  frontend/app/components/BoardPinout.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `options` --calls--> `t()`  [INFERRED]
  frontend/app/components/CredentialPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue

## Import Cycles
- None detected.

## Communities (191 total, 50 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (123): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+115 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (56): actionBinding(), actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave (+48 more)

### Community 2 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (7): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), open_gpio_interface()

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

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (34): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1 (+26 more)

### Community 12 - "Workflows"
Cohesion: 0.05
Nodes (42): device_name_keys(), initialize_database(), topic_name(), numeric_ports(), WorkflowControlsTests, sample_burst(), validate_threshold(), ancestors() (+34 more)

### Community 13 - "Panel.vue"
Cohesion: 0.06
Nodes (28): applied, available, backups, busy, collectionDialog, collectionName, collections, confirmation (+20 more)

### Community 14 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.06
Nodes (41): hasRequestUrl, reviewRequestValue(), drop(), selected, add(), applyBinding(), availableName(), binding (+33 more)

### Community 16 - "HardwareManager"
Cohesion: 0.17
Nodes (4): HardwareManager, EmailClientApiTests, MotionSensorTests, on_event()

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "MqttBridge"
Cohesion: 0.14
Nodes (6): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, TimedTriggers, trigger_config()

### Community 19 - "sampleOutput"
Cohesion: 0.07
Nodes (36): allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources (+28 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 24 - "sqlite_database/plugin.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 25 - "response_map.py"
Cohesion: 0.11
Nodes (18): JavaScriptError, run_js_function(), evaluate_http_transform(), resolve_http_fields(), preview(), _as_text(), build_ports(), _coerce() (+10 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "board.py"
Cohesion: 0.10
Nodes (13): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+5 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "t"
Cohesion: 0.12
Nodes (35): t(), remove(), ask(), announce(), capture(), clearWorkflow(), comparisonOptions, conditionModes (+27 more)

### Community 30 - "Any"
Cohesion: 0.13
Nodes (22): button_callback(), callback(), checked_device_name(), create_device(), device_listing(), DeviceConfig, DeviceCreate, devices() (+14 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.05
Nodes (9): value, selected, value, value, applyTheme(), installedFonts, onPanelMessage(), receive() (+1 more)

### Community 33 - "json"
Cohesion: 0.19
Nodes (9): extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value(), encode_body() (+1 more)

### Community 34 - "Pico"
Cohesion: 0.18
Nodes (3): firmware_settings(), open_device(), Pico

### Community 35 - "connect"
Cohesion: 0.15
Nodes (9): delete_credential(), list_credentials(), connect(), polling_interval(), Recording, SensorHistory, store_sample(), device_ids() (+1 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

### Community 37 - "os"
Cohesion: 0.12
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

### Community 38 - "workflow.ts"
Cohesion: 0.05
Nodes (44): automaticLayout, drag(), addBranches, defaultOutputBinding(), invalidMerges, iterationPath, label(), logStatus() (+36 more)

### Community 39 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (34): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, activationEvents, categories, contributes (+26 more)

### Community 40 - "plugins.vue"
Cohesion: 0.11
Nodes (16): activeCategory, activeOrigin, { ask }, busy, filteredPlugins, flash, groupedPlugins, installPlugin() (+8 more)

### Community 41 - "invalidate"
Cohesion: 0.07
Nodes (30): addCase(), addField(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow() (+22 more)

### Community 42 - "projects.py"
Cohesion: 0.13
Nodes (19): project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options() (+11 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 44 - "db.py"
Cohesion: 0.13
Nodes (9): create_first_admin(), main(), prompt_password(), run_admin(), get_db_path(), migrate_http_reference(), retire_plugin_timers(), RecoveryTests (+1 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "interface_drivers.py"
Cohesion: 0.12
Nodes (5): Converter, open_device(), InterfaceBusDevice, InterfaceMeasurement, InterfaceSPI

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.04
Nodes (50): account, activeFolder, activeNoteUid, activeTab, available, availableTabs, bodyMode, busy (+42 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (17): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+9 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "preview.cjs"
Cohesion: 0.14
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 52 - "backend/main.py"
Cohesion: 0.05
Nodes (55): web_setup_enabled(), action_output(), action_slot(), ai_models(), AiModelsPayload, auth_session(), BoardSelection, bus_transaction() (+47 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, invoke(), message, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 56 - "ai/plugin.py"
Cohesion: 0.25
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.13
Nodes (19): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, currentSource, deviceActions(), matchesPicker(), matchingReadingSourceTypes (+11 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.20
Nodes (4): log_activity(), RoadmapTests, action(), present()

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 63 - "test_roadmap.py"
Cohesion: 0.16
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 64 - "extension.ts"
Cohesion: 0.21
Nodes (9): isPythonBindings(), isPythonIdentifier(), PluginDraft, pluginTemplate(), pythonBindings(), pythonBindingsFile, updatePythonBindings(), pluginPanelTemplate() (+1 more)

### Community 66 - "AiModelPicker.vue"
Cohesion: 0.08
Nodes (20): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+12 more)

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

### Community 71 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (10): add(), duplicateNames, emit, props, reduceOptions, remove(), sampleText(), { t } (+2 more)

### Community 73 - "run"
Cohesion: 0.22
Nodes (16): action(), createContact(), loadContacts(), loadEvents(), loadNotes(), openMessage(), removeContact(), removeCurrentNote() (+8 more)

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (11): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+3 more)

### Community 75 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 76 - "test_response_map.py"
Cohesion: 0.18
Nodes (19): configured_outputs(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 77 - "run"
Cohesion: 0.29
Nodes (15): action(), backup(), comparisonOptions(), confirm(), continueCollection(), deleteRecord(), editRecord(), label() (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (10): appMark, busy, confirm, error, password, store, submit(), { t } (+2 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.15
Nodes (18): font, codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit() (+10 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "gpio_reference/plugin.py"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "Context"
Cohesion: 0.12
Nodes (7): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, InterfaceEncoder, Context, InfraredReceiverTests

### Community 89 - "detail.vue"
Cohesion: 0.20
Nodes (9): publishedSourcePorts(), definition, device, editing, outputs, route, sourcePanel, store (+1 more)

### Community 90 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, esModuleInterop, lib, module, outDir, rootDir, skipLibCheck, sourceMap (+3 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "panels.mjs"
Cohesion: 0.08
Nodes (21): [source, resultFile, errorFile, maxResultChars], sourceUrl, buildBundledPanels(), bundled, compile(), frontend, panels(), helpRoutes (+13 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

### Community 101 - "lifespan"
Cohesion: 0.22
Nodes (5): flush_logs(), persist_logs(), lifespan(), DeviceSetupTests, LifespanTests

### Community 102 - "plugins/__init__.py"
Cohesion: 0.20
Nodes (14): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), load_packages(), package_directory() (+6 more)

### Community 104 - "http_json/plugin.py"
Cohesion: 0.20
Nodes (5): create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

### Community 105 - "sdk.py"
Cohesion: 0.29
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 109 - "diagnostics.py"
Cohesion: 0.21
Nodes (5): DiagnosticHandler, logs(), record_log(), runtimes(), scrub()

### Community 110 - "removeStep"
Cohesion: 0.21
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeCanvasStep(), removeStep(), review(), select() (+4 more)

### Community 111 - "vue"
Cohesion: 0.07
Nodes (13): count, count, count, failedSource, dialog, open, active, id (+5 more)

### Community 112 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "v2.py"
Cohesion: 0.06
Nodes (34): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, event() (+26 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.09
Nodes (21): PluginDraftFile, buildPanel(), buildPluginPanel(), Files, resolveFile(), mediaTypes, pluginPanelPreview(), generatedPanel() (+13 more)

### Community 122 - "definitionFor"
Cohesion: 0.20
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "freeEndpoints"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "PluginFields.vue"
Cohesion: 0.17
Nodes (11): array(), changeItem(), changeJson(), editorLanguage(), errors, fieldId, model, props (+3 more)

### Community 130 - "development.py"
Cohesion: 0.07
Nodes (27): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+19 more)

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "chooseCollection"
Cohesion: 0.36
Nodes (9): chooseCollection(), clear(), collectFields(), loadPage(), parseFilter(), queryParameters(), refresh(), resetFilters() (+1 more)

### Community 147 - "ancestors"
Cohesion: 0.18
Nodes (11): activeStepInputs(), ancestors(), collect(), containsInvalidBinding(), failedConditionPrerequisite, hasGapOnPath, invalidBindings, predecessors (+3 more)

### Community 148 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "worker.py"
Cohesion: 0.18
Nodes (7): main(), main(), access(), invoke(), notify(), respond(), send()

### Community 156 - "auth.py"
Cohesion: 0.13
Nodes (15): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+7 more)

### Community 157 - "loadMessages"
Cohesion: 0.25
Nodes (8): clearSearch(), confirmDelete(), handleMessage(), loadFolders(), loadMessages(), refreshMail(), selectFolder(), toggleUnreadFilter()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 159 - "EmailClient"
Cohesion: 0.24
Nodes (3): EmailClient, _parse_folder_line(), _quote_mailbox()

### Community 160 - "Message"
Cohesion: 0.36
Nodes (3): run_action(), Message, open_device()

### Community 161 - "resetFor"
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 165 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 166 - "FakeSMTP"
Cohesion: 0.11
Nodes (6): open_device(), resolve(), resolve_server_settings(), EmailClientPluginTests, FakeSMTP, RecordingContext

### Community 168 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "email_client/plugin.py"
Cohesion: 0.15
Nodes (6): _format_ics_dt(), _parse_addresses(), _parse_ics_events(), _parse_vcard(), _unescape_dav_value(), _unfold_dav_lines()

### Community 171 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 172 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 173 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 174 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 181 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 186 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 189 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1428 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `t()` connect `t` to `PluginFields.vue`, `SourceBuilder.vue`, `BoardPinout.vue`, `automations.vue`, `history.vue`, `hardware.vue`, `package.json`, `WorkflowValue.vue`, `sampleOutput`, `app.vue`, `HardwareWiring.vue`, `default.vue`, `ancestors`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `loadMessages`, `diagnostics.vue`, `terminalPin`, `workflow.ts`, `emit`, `invalidate`, `plugins.vue`, `HardwareDeviceControls.vue`, `JsTransformEditor.vue`, `CredentialPicker.vue`, `save`, `ProjectTransfer.vue`, `email_client/web/Panel.vue`, `settings.vue`, `value`, `PluginActionRunner.vue`, `request`, `usesDataSourcesPage`, `CredentialSettings.vue`, `starter-projects.vue`, `AiModelPicker.vue`, `[[chapter]].vue`, `WorkflowOutput.vue`, `FieldMapper.vue`, `run`, `login.vue`, `ActivityFeed.vue`, `setup.vue`, `PluginPanel.vue`, `JsonTree.vue`, `PluginCapabilityFields.vue`, `pages/index.vue`, `detail.vue`, `JsonNode.vue`, `HttpRequestLayout.vue`, `removeStep`, `addDevice`, `pinMessage`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 127 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 127 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015619495008807986 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppCodeEditor.vue`, `index.ts`, `AppButton.vue`, `AppMenu.vue`, `AppModal.vue`, `package.json`, `Panel.vue`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `main.ts`, `AppDropzone.vue`, `AppSelect.vue`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._