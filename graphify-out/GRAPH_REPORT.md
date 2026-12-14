# Graph Report - PinPilot  (2026-12-14)

## Corpus Check
- 288 files · ~189,868 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 3100 nodes · 6021 edges · 182 communities (138 shown, 44 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 347 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6f20a2aa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- Package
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
- Panel.vue
- rc522/plugin.py
- WorkflowValue.vue
- Workflows
- usePinpilot.ts
- development.py
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- test_hardware.py
- sqlite_database/plugin.py
- response_map.py
- JsCodeEditor.vue
- json
- PluginQuickControl.vue
- requestWork
- mqtt_bridge.py
- AppSelect.vue
- index.ts
- test_roadmap.py
- post
- HardwareManager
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
- Any
- settings.vue
- sources/index.vue
- Draft
- backend/main.py
- declaredOutput
- PluginActionRunner.vue
- ref
- Pico
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- Worker
- starter-projects.vue
- connect
- ai/plugin.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- AppCodeEditor.vue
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
- AppButton.vue
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- panels.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- vue
- led_char_display/plugin.py
- file_reader/plugin.py
- WorkflowOutput.vue
- log_activity
- plugins/__init__.py
- test_v2.py
- HttpJsonSource
- stored_devices
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- removeStep
- EdgeStream
- AppDataGrid.vue
- AppMenu.vue
- AnalogInput
- RemoteButton
- addDevice
- bindingValue
- base.py
- Message
- useAppAccent.ts
- pluginDevelopment.ts
- definitionFor
- WorkflowWebhookRequest.vue
- interface_drivers.py
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- auth.py
- useAppTheme.ts
- useGpioModeLabel
- AppDropzone.vue
- resetFor
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- bindingKey
- app.vue
- lifespan
- InterfaceSPI
- AppTabs.vue
- emit
- deviceNameTaken
- WorkflowInputRow.vue
- RC522
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- check.mjs
- terminalPin
- setup.js
- ShiftRegister
- Context
- RotaryPotentiometer
- pluginPanelBuild.ts
- AppCheckbox.vue
- outputStateLabel
- save
- addPanel
- AppAccordion.vue
- sys
- AppRangeSlider.vue
- bodyText
- execute
- readManifest

## God Nodes (most connected - your core abstractions)
1. `connect()` - 87 edges
2. `HardwareManager` - 49 edges
3. `Workflows` - 46 edges
4. `PluginV2Tests` - 44 edges
5. `LCD1602` - 35 edges
6. `HardwareInterfaceTests` - 29 edges
7. `initialize_database()` - 28 edges
8. `gpio_hooks()` - 24 edges
9. `Package` - 24 edges
10. `RoadmapTests` - 24 edges

## Surprising Connections (you probably didn't know these)
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue

## Import Cycles
- None detected.

## Communities (182 total, 44 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (124): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+116 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "Package"
Cohesion: 0.11
Nodes (16): DevicePlugin, declarations(), action_inputs(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), fields() (+8 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.03
Nodes (51): action, actions, activeFile, { ask }, busy, capability, Device, device (+43 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (8): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), InterfaceMeasurement, open_gpio_interface()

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
Cohesion: 0.10
Nodes (29): field_value(), numeric_ports(), validate_threshold(), ancestors(), walk(), Case, coerce_binding(), dump() (+21 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (33): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1 (+25 more)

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

### Community 16 - "Workflows"
Cohesion: 0.09
Nodes (10): device_name_keys(), initialize_database(), migrate_http_reference(), retire_plugin_timers(), DeviceSetupTests, WorkflowControlsTests, device_ids(), sample_burst() (+2 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "development.py"
Cohesion: 0.12
Nodes (18): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+10 more)

### Community 19 - "sampleOutput"
Cohesion: 0.12
Nodes (19): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+11 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_hardware.py"
Cohesion: 0.10
Nodes (7): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests, RotaryEncoderTests

### Community 24 - "sqlite_database/plugin.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 25 - "response_map.py"
Cohesion: 0.11
Nodes (18): JavaScriptError, run_js_function(), dynamic_outputs(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options() (+10 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "json"
Cohesion: 0.08
Nodes (18): cipher(), create_credential(), CredentialInput, delete_credential(), list_credentials(), parse_credential(), resolve_credential(), save_credential() (+10 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.11
Nodes (31): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+23 more)

### Community 30 - "mqtt_bridge.py"
Cohesion: 0.11
Nodes (7): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, topic_name(), TimedTriggers, trigger_config()

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.06
Nodes (7): value, value, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme

### Community 33 - "test_roadmap.py"
Cohesion: 0.19
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 34 - "post"
Cohesion: 0.11
Nodes (20): ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, develop_plugin(), DeviceAction, evaluate_http_transform(), execute_device_action() (+12 more)

### Community 35 - "HardwareManager"
Cohesion: 0.23
Nodes (3): HardwareManager, MotionSensorTests, on_event()

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.12
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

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
Cohesion: 0.14
Nodes (18): project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options() (+10 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "run_test"
Cohesion: 0.19
Nodes (7): run_test(), callback(), resolve(), Instance, redact(), clean(), collect()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "Any"
Cohesion: 0.15
Nodes (13): checked_device_name(), create_device(), device_listing(), DeviceConfig, DeviceCreate, devices(), ensure_result_viewer(), get_board() (+5 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "Draft"
Cohesion: 0.20
Nodes (7): device_ids(), Draft, is_manual_trigger(), _public(), Publish, _row(), SaveDraft

### Community 52 - "backend/main.py"
Cohesion: 0.09
Nodes (23): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), auth_session(), BoardSelection (+15 more)

### Community 53 - "declaredOutput"
Cohesion: 0.12
Nodes (20): addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+12 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.09
Nodes (14): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, hasActions (+6 more)

### Community 56 - "Pico"
Cohesion: 0.18
Nodes (3): firmware_settings(), open_device(), Pico

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "connect"
Cohesion: 0.22
Nodes (6): connect(), polling_interval(), Recording, SensorHistory, store_sample(), numeric()

### Community 64 - "ai/plugin.py"
Cohesion: 0.20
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

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 71 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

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
Cohesion: 0.14
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 77 - "board.py"
Cohesion: 0.21
Nodes (8): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model()

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.18
Nodes (15): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+7 more)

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
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 89 - "detail.vue"
Cohesion: 0.20
Nodes (9): publishedSourcePorts(), definition, device, editing, outputs, route, sourcePanel, store (+1 more)

### Community 90 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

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

### Community 97 - "vue"
Cohesion: 0.15
Nodes (7): failedSource, dialog, open, descriptionId, dismissed, vue@^3.5.0, vue

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 101 - "log_activity"
Cohesion: 0.20
Nodes (10): button_callback(), callback(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity(), record_published_reading() (+2 more)

### Community 102 - "plugins/__init__.py"
Cohesion: 0.18
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), DeviceDirection, builtin_directories(), check_package(), load_packages() (+7 more)

### Community 103 - "test_v2.py"
Cohesion: 0.13
Nodes (7): FixtureHTTP, main(), access(), invoke(), notify(), respond(), send()

### Community 104 - "HttpJsonSource"
Cohesion: 0.32
Nodes (3): create_http_json(), HttpJsonSource, HttpSourceValidationTests

### Community 105 - "stored_devices"
Cohesion: 0.21
Nodes (10): delete_device(), detach_device(), HttpPreviewPayload, activate(), PackagePreviewPayload, preview_http_source(), preview_package(), require_disconnected() (+2 more)

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 109 - "removeStep"
Cohesion: 0.21
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeCanvasStep(), removeStep(), review(), select() (+4 more)

### Community 111 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 112 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 117 - "base.py"
Cohesion: 0.09
Nodes (26): action(), ActionSpec, _Capability, DeviceDefinition, DeviceInterface, event(), EventSpec, FieldChoice (+18 more)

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

### Community 130 - "auth.py"
Cohesion: 0.09
Nodes (17): create_first_admin(), create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated() (+9 more)

### Community 133 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 137 - "resetFor"
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 147 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 148 - "app.vue"
Cohesion: 0.11
Nodes (15): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+7 more)

### Community 154 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 155 - "InterfaceSPI"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 156 - "AppTabs.vue"
Cohesion: 0.33
Nodes (4): active, id, props, value

### Community 157 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 159 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 165 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 167 - "Context"
Cohesion: 0.22
Nodes (5): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests

### Community 169 - "pluginPanelBuild.ts"
Cohesion: 0.60
Nodes (4): buildPanel(), buildPluginPanel(), Files, resolveFile()

### Community 171 - "outputStateLabel"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 172 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 179 - "execute"
Cohesion: 0.67
Nodes (3): compiledPanel(), execute(), jsonObject()

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1391 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `index.ts`, `AppDropzone.vue`, `AppCodeEditor.vue`, `pluginPanelBuild.ts`, `AppModal.vue`, `package.json`, `Panel.vue`, `AppDataGrid.vue`, `AppMenu.vue`, `AppButton.vue`, `AppTabs.vue`, `AppSelect.vue`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015037593984962405 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `socket.io-client` connect `package.json` to `usePinpilot.ts`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._