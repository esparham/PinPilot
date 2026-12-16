# Graph Report - PinPilot  (2026-12-16)

## Corpus Check
- 295 files · ~200,870 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 3277 nodes · 6355 edges · 188 communities (141 shown, 47 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 319 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `586ab3e2`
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
- connect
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
- development.py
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
- PWMController
- settings.vue
- sources/index.vue
- ResultViewer
- backend/main.py
- declaredOutput
- PluginActionRunner.vue
- ref
- Pico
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
- gpio_reference/plugin.py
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
- coerce_option_value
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
- hardware.py
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- json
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
- diagnostics.py
- emit
- deviceNameTaken
- ._dav_request
- Worker
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- WorkflowInputRow.vue
- terminalPin
- check.mjs
- ShiftRegister
- Context
- RotaryPotentiometer
- setup.js
- pluginPanelBuild.ts
- FakeIMAP
- save
- value
- addPanel
- AppAccordion.vue
- AppRangeSlider.vue
- useAppearancePreferences.ts
- bodyText
- ._list_notes
- EmailClientApiTests
- loadMessages
- InterfaceEncoder
- formatDate
- readManifest
- execute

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

## Communities (188 total, 47 thin omitted)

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
Cohesion: 0.04
Nodes (51): action, actions, activeFile, { ask }, busy, capability, Device, device (+43 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 7 - "history.vue"
Cohesion: 0.05
Nodes (42): { ask }, changing, chart, date(), deleteReadings(), emptyHistoryMessage, error, expandedSampleId (+34 more)

### Community 8 - "LCD1602"
Cohesion: 0.07
Nodes (8): _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device(), InterfaceI2C, MPU6050Tests

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "Workflows"
Cohesion: 0.05
Nodes (32): WorkflowControlsTests, device_ids(), sample_burst(), ancestors(), walk(), Case, device_ids(), Draft (+24 more)

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (38): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1 (+30 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "rc522/plugin.py"
Cohesion: 0.07
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "email_client/web/Panel.vue"
Cohesion: 0.04
Nodes (46): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+38 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "connect"
Cohesion: 0.09
Nodes (12): delete_credential(), list_credentials(), connect(), schedule_loop(), MqttBridge, polling_interval(), Recording, SensorHistory (+4 more)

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
Cohesion: 0.11
Nodes (6): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests

### Community 24 - "sqlite_database/plugin.py"
Cohesion: 0.10
Nodes (18): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+10 more)

### Community 25 - "response_map.py"
Cohesion: 0.15
Nodes (14): select_json_path(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError (+6 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "request.py"
Cohesion: 0.16
Nodes (12): list_models(), local_base_url(), provider_request(), preview(), extract_paths(), _json_option(), redact_response(), request_options() (+4 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.11
Nodes (31): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+23 more)

### Community 30 - "Package"
Cohesion: 0.09
Nodes (21): DevicePlugin, action_inputs(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), field_value(), fields() (+13 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.05
Nodes (9): value, selected, value, value, applyTheme(), installedFonts, onPanelMessage(), receive() (+1 more)

### Community 33 - "auth.py"
Cohesion: 0.13
Nodes (15): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+7 more)

### Community 34 - "interface_drivers.py"
Cohesion: 0.15
Nodes (3): InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput

### Community 35 - "development.py"
Cohesion: 0.14
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive() (+7 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.12
Nodes (15): JavaScriptError, run_js_function(), node_executable(), run_node(), open_device(), preview(), resolve(), run() (+7 more)

### Community 38 - "branchOptions"
Cohesion: 0.12
Nodes (21): automaticLayout, addBranches, invalidMerges, iterationPath, label(), logStatus(), loopScope(), mergeChoices (+13 more)

### Community 39 - "ancestors"
Cohesion: 0.11
Nodes (20): activeStepInputs(), addCase(), addRule(), ancestors(), collect(), changeBranch(), containsInvalidBinding(), failedConditionPrerequisite (+12 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.10
Nodes (22): appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding(), insertStep(), manualTrigger, needsValue() (+14 more)

### Community 42 - "projects.py"
Cohesion: 0.19
Nodes (14): project_import(), project_preview(), interface_order(), public_options(), _public_value(), clean_configuration(), export_draft(), export_project() (+6 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "run_test"
Cohesion: 0.27
Nodes (4): Instance, redact(), clean(), collect()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "validate_pin_use"
Cohesion: 0.13
Nodes (5): validate_pin_use(), HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 52 - "backend/main.py"
Cohesion: 0.05
Nodes (75): web_setup_enabled(), action_output(), action_slot(), ai_models(), AiModelsPayload, auth_session(), BoardSelection, bus_transaction() (+67 more)

### Community 53 - "declaredOutput"
Cohesion: 0.12
Nodes (20): addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+12 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.09
Nodes (14): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, hasActions (+6 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.21
Nodes (3): RoadmapTests, action(), present()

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
Cohesion: 0.11
Nodes (11): topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+3 more)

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
Cohesion: 0.17
Nodes (19): configured_outputs(), get_device_definition(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 77 - "board.py"
Cohesion: 0.18
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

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
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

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
Cohesion: 0.13
Nodes (13): [source, resultFile, errorFile, maxResultChars], sourceUrl, buildBundledPanels(), bundled, compile(), frontend, panels(), helpRoutes (+5 more)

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

### Community 102 - "plugins/__init__.py"
Cohesion: 0.15
Nodes (17): get_db_path(), delete_device(), detach_device(), get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories() (+9 more)

### Community 103 - "main"
Cohesion: 0.73
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 104 - "HttpJsonSource"
Cohesion: 0.18
Nodes (5): create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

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
Cohesion: 0.47
Nodes (3): DraftTest, validate(), DevelopmentTests

### Community 111 - "vue"
Cohesion: 0.10
Nodes (11): failedSource, dialog, open, active, id, props, value, descriptionId (+3 more)

### Community 112 - "removeStep"
Cohesion: 0.21
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeCanvasStep(), removeStep(), review(), select() (+4 more)

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "base.py"
Cohesion: 0.09
Nodes (25): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+17 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.15
Nodes (14): addDraft(), complete(), expectedBindings, generateBindings(), isPythonBindings(), isPythonIdentifier(), PluginDraft, PluginDraftFile (+6 more)

### Community 122 - "definitionFor"
Cohesion: 0.20
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "hardware.py"
Cohesion: 0.27
Nodes (4): connected_definition(), declarations(), InterfaceBinding, resolve_binding()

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

### Community 130 - "json"
Cohesion: 0.06
Nodes (16): create_first_admin(), main(), prompt_password(), run_admin(), device_name_keys(), initialize_database(), migrate_http_reference(), retire_plugin_timers() (+8 more)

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
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 156 - "diagnostics.py"
Cohesion: 0.14
Nodes (10): DiagnosticHandler, flush_logs(), logs(), persist_logs(), record_log(), runtimes(), scrub(), lifespan() (+2 more)

### Community 157 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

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

### Community 167 - "Context"
Cohesion: 0.16
Nodes (6): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, Context, InfraredReceiverTests

### Community 168 - "RotaryPotentiometer"
Cohesion: 0.27
Nodes (3): open_device(), open_device(), RotaryPotentiometer

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "pluginPanelBuild.ts"
Cohesion: 0.38
Nodes (6): buildPanel(), buildPluginPanel(), Files, resolveFile(), esbuild-wasm@^0.27.3, esbuild-wasm

### Community 172 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 173 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 177 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

### Community 181 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 183 - "loadMessages"
Cohesion: 0.25
Nodes (8): clearSearch(), confirmDelete(), handleMessage(), loadFolders(), loadMessages(), refreshMail(), selectFolder(), toggleUnreadFilter()

### Community 185 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 187 - "execute"
Cohesion: 0.67
Nodes (3): compiledPanel(), execute(), jsonObject()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1476 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppCodeEditor.vue`, `index.ts`, `AppMenu.vue`, `AppModal.vue`, `pluginPanelBuild.ts`, `package.json`, `Panel.vue`, `AppButton.vue`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `AppDropzone.vue`, `AppSelect.vue`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `HardwareInterfaceTests`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015037593984962405 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `socket.io-client` connect `package.json` to `usePinpilot.ts`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._