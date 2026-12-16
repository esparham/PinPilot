# Graph Report - PinPilot  (2026-12-16)

## Corpus Check
- 295 files · ~201,058 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 3282 nodes · 6360 edges · 187 communities (144 shown, 43 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 319 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9a1f4fc4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- EmailClient
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- Workflows
- package.json
- workflow.ts
- Panel.vue
- rc522/plugin.py
- WorkflowValue.vue
- email_client/web/Panel.vue
- usePinpilot.ts
- MqttBridge
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- test_hardware.py
- sqlite_database/plugin.py
- response_map.py
- JsCodeEditor.vue
- request.py
- PluginQuickControl.vue
- requestWork
- Package
- AppSelect.vue
- index.ts
- auth.py
- interface_drivers.py
- visit
- diagnostics.vue
- os
- branchOptions
- ancestors
- plugins.vue
- insertStep
- projects.py
- JsTransformEditor.vue
- run_test
- WorkflowCanvas.vue
- validate_pin_use
- ProjectTransfer.vue
- _public
- settings.vue
- sources/index.vue
- source_hooks
- backend/main.py
- declaredOutput
- PluginActionRunner.vue
- ref
- InterfaceSPI
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- FakeSMTP
- starter-projects.vue
- workflows.py
- ai/plugin.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- run
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- exportedDevicePorts
- test_response_map.py
- board.py
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- PluginPanel.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- ButtonDevice
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- HardwareInterfaceTests
- detail.vue
- email_client/plugin.py
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- panels.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- AppCodeEditor.vue
- led_char_display/plugin.py
- file_reader/plugin.py
- WorkflowOutput.vue
- typing
- plugins/__init__.py
- main
- HttpJsonSource
- FixtureHTTP
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- AppButton.vue
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- vue
- removeStep
- AnalogInput
- RemoteButton
- addDevice
- AppDataGrid.vue
- base.py
- Message
- useAppAccent.ts
- pluginDevelopment.ts
- definitionFor
- WorkflowWebhookRequest.vue
- RC522
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- v2.py
- useAppTheme.ts
- useGpioModeLabel
- AppMenu.vue
- resetFor
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- bindingValue
- app.vue
- AppDropzone.vue
- bindingKey
- connect
- emit
- deviceNameTaken
- ._dav_request
- .validate
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- WorkflowInputRow.vue
- terminalPin
- check.mjs
- Step
- Context
- InterfaceOutput
- setup.js
- BoardPinout.vue
- FakeIMAP
- save
- value
- addPanel
- AppAccordion.vue
- AppRangeSlider.vue
- run_python.py
- bodyText
- ._list_notes
- EmailClientApiTests
- loadMessages
- InterfaceEncoder
- formatDate
- LEDDevice

## God Nodes (most connected - your core abstractions)
1. `connect()` - 87 edges
2. `HardwareManager` - 49 edges
3. `Workflows` - 46 edges
4. `PluginV2Tests` - 44 edges
5. `LCD1602` - 35 edges
6. `EmailClient` - 30 edges
7. `initialize_database()` - 28 edges
8. `HardwareInterfaceTests` - 26 edges
9. `RoadmapTests` - 24 edges
10. `gpio_hooks()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/email_client/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (187 total, 43 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (124): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+116 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "EmailClient"
Cohesion: 0.24
Nodes (3): EmailClient, _parse_folder_line(), _quote_mailbox()

### Community 3 - "plugin-development.vue"
Cohesion: 0.03
Nodes (53): action, actions, activeFile, { ask }, busy, capability, Device, device (+45 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.08
Nodes (5): gpio_hooks(), open_device(), factory_for(), create(), open_gpio_interface()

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

### Community 10 - "Workflows"
Cohesion: 0.12
Nodes (5): WorkflowControlsTests, device_ids(), sample_burst(), Workflows, deliver()

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (34): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1 (+26 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "email_client/web/Panel.vue"
Cohesion: 0.04
Nodes (51): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+43 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "MqttBridge"
Cohesion: 0.13
Nodes (6): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, TimedTriggers, trigger_config()

### Community 19 - "sampleOutput"
Cohesion: 0.12
Nodes (19): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+11 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_hardware.py"
Cohesion: 0.09
Nodes (7): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, HttpSourceValidationTests, LightSensorTests, RC522Tests

### Community 24 - "sqlite_database/plugin.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 25 - "response_map.py"
Cohesion: 0.16
Nodes (14): preview(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError (+6 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "request.py"
Cohesion: 0.16
Nodes (12): list_models(), local_base_url(), provider_request(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample() (+4 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.13
Nodes (26): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), load(), loadWorkflowFromRoute() (+18 more)

### Community 30 - "Package"
Cohesion: 0.10
Nodes (10): DevicePlugin, _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named(), Package (+2 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.05
Nodes (9): value, selected, value, value, applyTheme(), installedFonts, onPanelMessage(), receive() (+1 more)

### Community 33 - "auth.py"
Cohesion: 0.10
Nodes (20): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+12 more)

### Community 34 - "interface_drivers.py"
Cohesion: 0.19
Nodes (3): open_device(), InterfaceMeasurement, InterfaceSwitch

### Community 35 - "visit"
Cohesion: 0.24
Nodes (12): resolve(), dump(), lookup(), recorded(), redact(), step_name(), validate_logic(), report_step() (+4 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.12
Nodes (19): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+11 more)

### Community 38 - "branchOptions"
Cohesion: 0.13
Nodes (19): automaticLayout, addBranches, invalidMerges, iterationPath, label(), logStatus(), loopScope(), mergeChoices (+11 more)

### Community 39 - "ancestors"
Cohesion: 0.11
Nodes (20): activeStepInputs(), addCase(), addRule(), ancestors(), collect(), changeBranch(), containsInvalidBinding(), failedConditionPrerequisite (+12 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.10
Nodes (21): appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding(), insertStep(), manualTrigger, needsValue() (+13 more)

### Community 42 - "projects.py"
Cohesion: 0.11
Nodes (20): device_name_keys(), project_preview(), get_device_definition(), connected_definition(), declarations(), interface_order(), InterfaceBinding, resolve_binding() (+12 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "run_test"
Cohesion: 0.17
Nodes (10): run_test(), callback(), action_inputs(), field_value(), fields(), Instance, redact(), clean() (+2 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "validate_pin_use"
Cohesion: 0.13
Nodes (4): HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "_public"
Cohesion: 0.20
Nodes (7): device_ids(), Draft, is_manual_trigger(), _public(), Publish, _row(), SaveDraft

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "source_hooks"
Cohesion: 0.20
Nodes (5): ResultViewer, resolve(), manifest_spec(), source_hooks(), open_device()

### Community 52 - "backend/main.py"
Cohesion: 0.04
Nodes (74): DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload, BoardSelection (+66 more)

### Community 53 - "declaredOutput"
Cohesion: 0.10
Nodes (22): addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+14 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 56 - "InterfaceSPI"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.11
Nodes (8): polling_interval(), Recording, SensorHistory, store_sample(), RoadmapTests, action(), present(), numeric()

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 61 - "FakeSMTP"
Cohesion: 0.11
Nodes (6): open_device(), resolve(), resolve_server_settings(), EmailClientPluginTests, FakeSMTP, RecordingContext

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "workflows.py"
Cohesion: 0.13
Nodes (9): topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+1 more)

### Community 64 - "ai/plugin.py"
Cohesion: 0.26
Nodes (4): AiSource, create_ai(), preview(), AiCredentialTests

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

### Community 71 - "run"
Cohesion: 0.23
Nodes (19): action(), availableTabs, createContact(), loadContacts(), loadEvents(), loadNotes(), openMessage(), removeContact() (+11 more)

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
Cohesion: 0.20
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 77 - "board.py"
Cohesion: 0.16
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), read_driver()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.18
Nodes (16): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+8 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (11): ColorRememberingRGBLED, create_driver(), DimmableLED, hex_rgb_channels(), invoke_driver(), MockBus, open_bus(), rgb_channels() (+3 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "HardwareInterfaceTests"
Cohesion: 0.06
Nodes (8): firmware_settings(), open_device(), Pico, open_device(), ShiftRegister, open_device(), RotaryPotentiometer, HardwareInterfaceTests

### Community 89 - "detail.vue"
Cohesion: 0.20
Nodes (9): publishedSourcePorts(), definition, device, editing, outputs, route, sourcePanel, store (+1 more)

### Community 90 - "email_client/plugin.py"
Cohesion: 0.15
Nodes (6): _format_ics_dt(), _parse_addresses(), _parse_ics_events(), _parse_vcard(), _unescape_dav_value(), _unfold_dav_lines()

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "panels.mjs"
Cohesion: 0.10
Nodes (20): [source, resultFile, errorFile, maxResultChars], sourceUrl, buildBundledPanels(), bundled, compile(), frontend, panels(), helpRoutes (+12 more)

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

### Community 100 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 101 - "typing"
Cohesion: 0.20
Nodes (3): JavaScriptError, run_js_function(), coerce_option_value()

### Community 102 - "plugins/__init__.py"
Cohesion: 0.17
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 103 - "main"
Cohesion: 0.25
Nodes (9): open_device(), Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond() (+1 more)

### Community 104 - "HttpJsonSource"
Cohesion: 0.22
Nodes (5): FieldSpec, create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions()

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 109 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

### Community 110 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.25
Nodes (7): copy_package(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest, validate(), DevelopmentTests

### Community 111 - "vue"
Cohesion: 0.11
Nodes (10): failedSource, dialog, open, active, id, props, value, descriptionId (+2 more)

### Community 112 - "removeStep"
Cohesion: 0.18
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), removeCanvasStep(), removeStep(), review(), select(), selectCanvasStep() (+4 more)

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "base.py"
Cohesion: 0.11
Nodes (17): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+9 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.11
Nodes (21): addDraft(), compiledPanel(), complete(), execute(), expectedBindings, generateBindings(), jsonObject(), isPythonBindings() (+13 more)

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
Nodes (10): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+2 more)

### Community 130 - "v2.py"
Cohesion: 0.07
Nodes (16): drain_output(), run_process(), build(), check_path(), draft_files(), import_archive(), imported_draft(), resolve_draft() (+8 more)

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "resetFor"
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 147 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 148 - "app.vue"
Cohesion: 0.12
Nodes (14): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+6 more)

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 156 - "connect"
Cohesion: 0.09
Nodes (18): create_first_admin(), main(), prompt_password(), run_admin(), connect(), get_db_path(), initialize_database(), migrate_http_reference() (+10 more)

### Community 157 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 160 - ".validate"
Cohesion: 0.23
Nodes (8): ancestors(), walk(), graph(), iteration_owners(), map_values(), reference(), TestRun, check_manual_binding()

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 165 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 166 - "Step"
Cohesion: 0.24
Nodes (4): Case, Rule, Step, StepPosition

### Community 167 - "Context"
Cohesion: 0.22
Nodes (3): release_gpio_pins(), InfraredReceiver, EdgeStream

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 172 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 173 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 181 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 183 - "loadMessages"
Cohesion: 0.25
Nodes (8): clearSearch(), confirmDelete(), handleMessage(), loadFolders(), loadMessages(), refreshMail(), selectFolder(), toggleUnreadFilter()

### Community 185 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1481 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppCodeEditor.vue`, `index.ts`, `AppMenu.vue`, `AppModal.vue`, `package.json`, `Panel.vue`, `AppButton.vue`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `pluginDevelopment.ts`, `AppDropzone.vue`, `AppSelect.vue`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `HardwareInterfaceTests`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015037593984962405 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `socket.io-client` connect `package.json` to `usePinpilot.ts`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._