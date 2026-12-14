# Graph Report - PinPilot  (2026-12-14)

## Corpus Check
- 226 files · ~180,266 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 2906 nodes · 5741 edges · 173 communities (132 shown, 41 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 297 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3f26e447`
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
- ancestors
- connect
- WorkflowValue.vue
- connect
- usePinpilot.ts
- infrared_receiver/plugin.py
- sampleOutput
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
- run_test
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
- HardwareInterfaceTests
- settings.vue
- sources/index.vue
- Any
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
- stored_devices
- interface_drivers.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- diagnostics.py
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- exportedDevicePorts
- test_response_map.py
- removeStep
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
- RC522
- detail.vue
- RoadmapTests
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- test_v2.py
- file_reader/plugin.py
- formatCode
- save
- plugins/__init__.py
- mpu6050/plugin.py
- timed_triggers.py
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
- InterfaceSPI
- freeEndpoints
- scripts
- pinMessage
- MqttBridge
- dev-frontend.sh
- sdk.py
- useAppTheme.ts
- useGpioModeLabel
- TimedTriggers
- PWMController
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- get
- app.vue
- InterfaceReset
- v2.py
- AiSource
- deviceNameTaken
- evaluate_http_transform
- ShiftRegister
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- resolve_http_fields
- terminalPin
- updatePythonBindings
- list_credentials
- migrate_http_reference
- outputStateLabel
- led_char_display/plugin.py
- addDraft
- messages.js

## God Nodes (most connected - your core abstractions)
1. `connect()` - 87 edges
2. `Workflows` - 46 edges
3. `HardwareManager` - 44 edges
4. `PluginV2Tests` - 43 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 24 edges
8. `gpio_hooks()` - 24 edges
9. `RoadmapTests` - 22 edges
10. `run_test()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `validate_pin_use()` --uses--> `PinRole`  [INFERRED]
  backend/board.py → backend/plugins/base.py
- `RC522` --uses--> `InterfaceSPI`  [INFERRED]
  backend/plugins/hardware/rc522/plugin.py → backend/plugins/interface_drivers.py

## Import Cycles
- None detected.

## Communities (173 total, 41 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.01
Nodes (127): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+119 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "post"
Cohesion: 0.17
Nodes (12): create_first_admin(), web_setup_enabled(), auth_session(), develop_plugin(), login(), logout(), PinPilotStaticFiles, receive_webhook() (+4 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (7): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.07
Nodes (12): DevicePlugin, declarations(), PluginV2Tests, _control_specs(), _https_url(), _localized_text(), Package, _path() (+4 more)

### Community 7 - "history.vue"
Cohesion: 0.05
Nodes (42): { ask }, changing, chart, date(), deleteReadings(), emptyHistoryMessage, error, expandedSampleId (+34 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "workflows.py"
Cohesion: 0.09
Nodes (29): device_name_keys(), numeric_ports(), validate_threshold(), ancestors(), walk(), Case, coerce_binding(), dump() (+21 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "ancestors"
Cohesion: 0.18
Nodes (11): activeStepInputs(), ancestors(), collect(), containsInvalidBinding(), failedConditionPrerequisite, hasGapOnPath, invalidBindings, predecessors (+3 more)

### Community 14 - "connect"
Cohesion: 0.19
Nodes (7): delete_credential(), connect(), polling_interval(), Recording, SensorHistory, store_sample(), numeric()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "connect"
Cohesion: 0.23
Nodes (6): device_ids(), Draft, _public(), Publish, _row(), SaveDraft

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (32): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+24 more)

### Community 18 - "infrared_receiver/plugin.py"
Cohesion: 0.15
Nodes (4): release_gpio_pins(), InfraredReceiver, EdgeStream, InterfaceEncoder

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
Cohesion: 0.07
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "Workflows"
Cohesion: 0.11
Nodes (7): initialize_database(), DeviceSetupTests, WorkflowControlsTests, device_ids(), sample_burst(), Workflows, deliver()

### Community 24 - "dropShownOutput"
Cohesion: 0.10
Nodes (22): addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+14 more)

### Community 25 - "response_map.py"
Cohesion: 0.13
Nodes (17): FieldSpec, dynamic_outputs(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name() (+9 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatting (+9 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.11
Nodes (31): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+23 more)

### Community 30 - "panel.js"
Cohesion: 0.13
Nodes (42): action(), backups, button(), chooseCollection(), collectFields(), collections, comparison, confirm() (+34 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 33 - "run_test"
Cohesion: 0.19
Nodes (8): run_test(), callback(), resolve(), Instance, redact(), clean(), collect(), lookup()

### Community 34 - "board.py"
Cohesion: 0.20
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 35 - "auth.py"
Cohesion: 0.12
Nodes (15): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+7 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.09
Nodes (18): get_db_path(), JavaScriptError, run_js_function(), node_executable(), run_node(), open_device(), preview(), resolve() (+10 more)

### Community 38 - "HardwareManager"
Cohesion: 0.12
Nodes (5): validate_pin_use(), HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

### Community 39 - "development.py"
Cohesion: 0.14
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+7 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.07
Nodes (32): addCase(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding() (+24 more)

### Community 42 - "projects.py"
Cohesion: 0.13
Nodes (20): device_listing(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding() (+12 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "infrared_receiver/plugin.py"
Cohesion: 0.14
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "request.py"
Cohesion: 0.13
Nodes (11): create_http_json(), HttpJsonSource, extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path() (+3 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "HardwareInterfaceTests"
Cohesion: 0.07
Nodes (6): firmware_settings(), open_device(), Pico, open_device(), RotaryPotentiometer, HardwareInterfaceTests

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "Any"
Cohesion: 0.18
Nodes (14): action_slot(), bus_transaction(), control_output(), DeviceAction, DeviceCommand, emit_activity(), enqueue_event(), execute_device_action() (+6 more)

### Community 52 - "main"
Cohesion: 0.23
Nodes (9): open_device(), Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond() (+1 more)

### Community 53 - "downloads/main.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.09
Nodes (14): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, hasActions (+6 more)

### Community 56 - "backend/main.py"
Cohesion: 0.08
Nodes (31): DiagnosticHandler, flush_logs(), persist_logs(), record_log(), scrub(), action_output(), ai_models(), AiModelsPayload (+23 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "test_hardware.py"
Cohesion: 0.11
Nodes (7): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, HttpSourceValidationTests, LightSensorTests, RC522Tests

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

### Community 63 - "stored_devices"
Cohesion: 0.18
Nodes (12): delete_device(), detach_device(), dispatch_event(), deliver(), HttpPreviewPayload, activate(), PackagePreviewPayload, preview_http_source() (+4 more)

### Community 64 - "interface_drivers.py"
Cohesion: 0.21
Nodes (3): read_driver(), InterfaceMeasurement, InterfaceOutput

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

### Community 71 - "diagnostics.py"
Cohesion: 0.15
Nodes (4): logs(), runtimes(), topic_name(), main()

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
Cohesion: 0.15
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 77 - "removeStep"
Cohesion: 0.21
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeCanvasStep(), removeStep(), review(), select() (+4 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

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
Cohesion: 0.17
Nodes (7): block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), Reader, resolve()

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
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), device, editing, outputs, route, sourcePanel, store, { t }

### Community 90 - "RoadmapTests"
Cohesion: 0.22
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
Nodes (15): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+7 more)

### Community 98 - "test_v2.py"
Cohesion: 0.13
Nodes (5): main(), prompt_password(), run_admin(), RecoveryTests, WebhookTests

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

### Community 103 - "mpu6050/plugin.py"
Cohesion: 0.23
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 104 - "timed_triggers.py"
Cohesion: 0.26
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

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
Cohesion: 0.12
Nodes (15): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+7 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.22
Nodes (8): complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile

### Community 122 - "definitionFor"
Cohesion: 0.29
Nodes (7): hardwarePinCapability(), attachedDevices, definitionFor(), interfaces, parentPinout, upstreamWires(), wiresFor()

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "InterfaceSPI"
Cohesion: 0.16
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 125 - "freeEndpoints"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 130 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 133 - "TimedTriggers"
Cohesion: 0.33
Nodes (5): disconnect(), schedule_loop(), telemetry_loop(), TimedTriggers, trigger_config()

### Community 147 - "get"
Cohesion: 0.25
Nodes (6): devices(), health(), list_activity(), mqtt_status(), plugin_asset(), plugin_download()

### Community 148 - "app.vue"
Cohesion: 0.11
Nodes (15): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+7 more)

### Community 156 - "v2.py"
Cohesion: 0.15
Nodes (12): FieldValueSpec, action_inputs(), _field_spec(), _field_specs(), field_value(), fields(), install(), _named() (+4 more)

### Community 157 - "AiSource"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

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

### Community 166 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 171 - "outputStateLabel"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 175 - "addDraft"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1275 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `MqttBridge`, `post`, `TimedTriggers`, `PluginV2Tests`, `workflows.py`, `connect`, `Workflows`, `AiSource`, `auth.py`, `os`, `list_credentials`, `migrate_http_reference`, `projects.py`, `backend/main.py`, `stored_devices`, `diagnostics.py`, `RoadmapTests`, `test_v2.py`, `plugins/__init__.py`, `timed_triggers.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `MotionSensorTests`) actually correct?**
  _`HardwareManager` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.014705882352941176 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `run_test`, `board.py`, `test_v2.py`, `RoadmapTests`, `projects.py`, `test_response_map.py`, `HardwareInterfaceTests`, `backend/main.py`, `test_hardware.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._