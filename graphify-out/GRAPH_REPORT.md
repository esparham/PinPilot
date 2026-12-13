# Graph Report - PinPilot  (2026-12-13)

## Corpus Check
- 219 files · ~166,984 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .Dockerfile 1)

## Summary
- 2743 nodes · 5386 edges · 168 communities (127 shown, 41 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 286 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a69ca757`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- test_response_map.py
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
- diagnostics.py
- WorkflowValue.vue
- Workflows
- usePinpilot.ts
- ai/plugin.py
- response_map.py
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- HardwareManager
- inspectsOutput
- post
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- workflows.py
- AppSelect.vue
- WorkflowOutput.vue
- gpio_reference/plugin.py
- RoadmapTests
- workflows.py
- diagnostics.vue
- script_source/plugin.py
- Pico
- FieldSpec
- plugins.vue
- HardwarePinout.vue
- projects.py
- downloads/main.py
- run_test
- WorkflowCanvas.vue
- insertStep
- ProjectTransfer.vue
- dht22/plugin.py
- settings.vue
- sources/index.vue
- base.py
- connect
- JsTransformEditor.vue
- PluginActionRunner.vue
- ref
- interface_drivers.py
- usesDataSourcesPage
- backend/main.py
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- Package
- AnalogInput
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- development.py
- .validate
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- RemoteButton
- plugins/__init__.py
- RotaryPotentiometer
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- stored_devices
- JsonTree.vue
- PluginCapabilityFields.vue
- Any
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- ShiftRegister
- detail.vue
- exportedDevicePorts
- ActivityLog
- cpu_temperature/plugin.py
- RC522
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- test_v2.py
- file_reader/plugin.py
- formatCode
- run_python.py
- app.vue
- test_hardware.py
- coerce_option_value
- v2.py
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- definitionFor
- label
- _public
- pinAvailable
- endpointsFor
- log_activity
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- standaloneSources
- scripts
- pinMessage
- Context
- dev-frontend.sh
- json
- useAppTheme.ts
- useGpioModeLabel
- HardwareDeviceControls.vue
- bindingValue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- deviceNameTaken
- removeStep
- terminalPin
- lifespan
- save
- main
- bodyText
- led_char_display/plugin.py
- scrub
- InterfaceReset
- SharedI2cPins.vue
- BoardPinout.vue
- migrate_http_reference
- LGPIOLightSensor
- Step
- controlActive

## God Nodes (most connected - your core abstractions)
1. `connect()` - 84 edges
2. `HardwareManager` - 46 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `gpio_hooks()` - 24 edges
8. `RoadmapTests` - 23 edges
9. `HardwareInterfaceTests` - 23 edges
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
- `sourceCount` --calls--> `standaloneSources()`  [INFERRED]
  frontend/app/layouts/default.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (168 total, 41 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (123): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+115 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "test_response_map.py"
Cohesion: 0.20
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (43): action, actions, activeFile, { ask }, busy, capability, Device, device (+35 more)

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
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "invalidate"
Cohesion: 0.12
Nodes (18): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), changeBranch(), containsInvalidBinding(), invalidate() (+10 more)

### Community 14 - "diagnostics.py"
Cohesion: 0.14
Nodes (5): logs(), runtimes(), firmware_settings(), open_device(), resolve()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "Workflows"
Cohesion: 0.11
Nodes (7): initialize_database(), DeviceSetupTests, WorkflowControlsTests, device_ids(), Draft, SaveDraft, Workflows

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (30): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+22 more)

### Community 18 - "ai/plugin.py"
Cohesion: 0.33
Nodes (4): AiSource, create_ai(), preview(), AiCredentialTests

### Community 19 - "response_map.py"
Cohesion: 0.13
Nodes (16): JavaScriptError, run_js_function(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields() (+8 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "HardwareManager"
Cohesion: 0.12
Nodes (5): HardwareManager, connected_definition(), MotionSensorTests, on_event(), PinAllocationTests

### Community 24 - "inspectsOutput"
Cohesion: 0.08
Nodes (33): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources, conditionValueType (+25 more)

### Community 25 - "post"
Cohesion: 0.13
Nodes (17): action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction (+9 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.14
Nodes (25): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), loadWorkflowFromRoute(), parseSample() (+17 more)

### Community 30 - "workflows.py"
Cohesion: 0.11
Nodes (14): device_name_keys(), topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule() (+6 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 33 - "gpio_reference/plugin.py"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 34 - "RoadmapTests"
Cohesion: 0.09
Nodes (9): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, RoadmapTests, action(), present(), TimedTriggers (+1 more)

### Community 35 - "workflows.py"
Cohesion: 0.11
Nodes (16): create_session(), hash_password(), require_user(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "script_source/plugin.py"
Cohesion: 0.16
Nodes (13): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+5 more)

### Community 39 - "FieldSpec"
Cohesion: 0.22
Nodes (4): create_http_json(), dynamic_outputs(), HttpJsonSource, HttpSourceValidationTests

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 42 - "projects.py"
Cohesion: 0.15
Nodes (16): project_preview(), get_device_definition(), plugin_summaries(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options(), clean_configuration() (+8 more)

### Community 43 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 44 - "run_test"
Cohesion: 0.16
Nodes (12): run_test(), callback(), resolve(), action_inputs(), field_value(), fields(), Instance, redact() (+4 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "insertStep"
Cohesion: 0.11
Nodes (22): drag(), appendAfterSelected(), chooseAdd(), copySourceToWorkflow(), insertStep(), manualTrigger, needsValue(), newSourceName() (+14 more)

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

### Community 51 - "base.py"
Cohesion: 0.09
Nodes (26): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+18 more)

### Community 52 - "connect"
Cohesion: 0.13
Nodes (11): create_first_admin(), main(), prompt_password(), run_admin(), connect(), get_db_path(), Recording, SensorHistory (+3 more)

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
Cohesion: 0.12
Nodes (5): Converter, open_device(), InterfaceBusDevice, InterfaceMeasurement, InterfaceSPI

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "backend/main.py"
Cohesion: 0.10
Nodes (21): revoke_session(), web_setup_enabled(), auth_session(), develop_plugin(), get_setting(), health(), list_activity(), list_plugins() (+13 more)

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

### Community 63 - "Package"
Cohesion: 0.09
Nodes (12): DevicePlugin, declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named() (+4 more)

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

### Community 70 - "development.py"
Cohesion: 0.15
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 71 - ".validate"
Cohesion: 0.19
Nodes (14): ancestors(), dump(), graph(), is_manual_trigger(), iteration_owners(), map_values(), recorded(), redact() (+6 more)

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
Cohesion: 0.23
Nodes (11): install_package(), uninstall_plugin(), builtin_directories(), check_package(), load_packages(), package_directory(), plugin_directory(), plugin_errors() (+3 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.21
Nodes (5): DriverRuntime, handle(), open_device(), read_driver(), InterfaceOutput

### Community 81 - "stored_devices"
Cohesion: 0.14
Nodes (14): BoardSelection, delete_device(), detach_device(), HttpPreviewPayload, activate(), PackagePreviewPayload, preview_http_source(), preview_package() (+6 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "Any"
Cohesion: 0.21
Nodes (12): checked_device_name(), create_device(), device_listing(), DeviceConfig, DeviceCreate, devices(), ensure_result_viewer(), get_board() (+4 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.22
Nodes (9): enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows, store (+1 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

### Community 90 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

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
Cohesion: 0.46
Nodes (7): emit, frame, initialize(), props, receive(), send(), sendState()

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 102 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 103 - "test_hardware.py"
Cohesion: 0.12
Nodes (12): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+4 more)

### Community 105 - "v2.py"
Cohesion: 0.16
Nodes (7): extract_archive(), install(), prepare(), public_options(), _public_value(), stage(), main()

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
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 110 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 111 - "rc522/plugin.py"
Cohesion: 0.17
Nodes (7): block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), Reader, resolve()

### Community 112 - "definitionFor"
Cohesion: 0.33
Nodes (7): hardwarePinCapability(), attachedDevices, definitionFor(), interfaces, parentPinout, upstreamWires(), wiresFor()

### Community 113 - "label"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

### Community 114 - "_public"
Cohesion: 0.30
Nodes (4): device_ids(), _public(), Publish, _row()

### Community 115 - "pinAvailable"
Cohesion: 0.21
Nodes (13): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), openCreate(), openEdit(), openInterfacePin(), openPin() (+5 more)

### Community 116 - "endpointsFor"
Cohesion: 0.25
Nodes (9): activeEndpoints, canUseParent(), compatibleInterfaces, connectionComplete, endpointsFor(), freeEndpoints(), hasCompatiblePins(), assign() (+1 more)

### Community 117 - "log_activity"
Cohesion: 0.20
Nodes (10): callback(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity(), publish_action(), record_published_reading() (+2 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.15
Nodes (14): addDraft(), complete(), execute(), expectedBindings, generateBindings(), jsonObject(), isPythonBindings(), isPythonIdentifier() (+6 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "standaloneSources"
Cohesion: 0.50
Nodes (4): standaloneSources(), sourceCount, sources, sources

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.40
Nodes (5): draftGpioWires, gpioSignalLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "Context"
Cohesion: 0.12
Nodes (7): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, InterfaceEncoder, Context, InfraredReceiverTests

### Community 130 - "json"
Cohesion: 0.15
Nodes (13): list_models(), local_base_url(), provider_request(), preview(), extract_paths(), _json_option(), redact_response(), request_options() (+5 more)

### Community 133 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 137 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 147 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 148 - "removeStep"
Cohesion: 0.27
Nodes (10): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeStep(), review(), select(), selectTriggerDevice() (+2 more)

### Community 154 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 155 - "lifespan"
Cohesion: 0.25
Nodes (6): flush_logs(), persist_logs(), button_callback(), lifespan(), project_import(), LifespanTests

### Community 156 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 157 - "main"
Cohesion: 0.57
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 160 - "scrub"
Cohesion: 0.33
Nodes (5): DiagnosticHandler, record_log(), scrub(), copy_plugin(), issue()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.18
Nodes (10): lines, pins, props, signals, store, wires, usesPin(), i2cRoutes (+2 more)

### Community 163 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 167 - "controlActive"
Cohesion: 0.67
Nodes (3): active, controlActive(), switchedOn

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1217 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HardwareManager` connect `HardwareManager` to `test_v2.py`, `RoadmapTests`, `Pico`, `test_hardware.py`, `run_test`, `backend/main.py`, `workflows.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `HardwareInterfaceTests`) actually correct?**
  _`HardwareManager` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015151515151515152 - nodes in this community are weakly interconnected._
- **Why does `PluginV2Tests` connect `PluginV2Tests` to `test_v2.py`, `json`, `Package`, `HardwareManager`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `ask()` connect `ask` to `emit`, `ProjectTransfer.vue`, `pinAvailable`, `removeStep`, `requestWork`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._