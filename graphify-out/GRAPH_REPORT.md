# Graph Report - PinPilot  (2026-12-14)

## Corpus Check
- 239 files · ~183,606 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 2971 nodes · 5840 edges · 170 communities (130 shown, 40 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 346 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6157791c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- Any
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
- RC522
- WorkflowValue.vue
- board.py
- usePinpilot.ts
- v2.py
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- test_v2.py
- declaredOutput
- response_map.py
- JsCodeEditor.vue
- request.py
- PluginQuickControl.vue
- requestWork
- create_device
- AppSelect.vue
- WorkflowOutput.vue
- run_test
- test_hardware.py
- auth.py
- diagnostics.vue
- os
- HardwareManager
- workflows.py
- plugins.vue
- insertStep
- projects.py
- JsTransformEditor.vue
- json
- WorkflowCanvas.vue
- SensorHistory
- ProjectTransfer.vue
- timed_triggers.py
- settings.vue
- sources/index.vue
- MqttBridge
- backend/main.py
- downloads/main.py
- PluginActionRunner.vue
- ref
- log_activity
- usesDataSourcesPage
- vue
- CredentialSettings.vue
- PluginDetailsDialog.vue
- ancestors
- starter-projects.vue
- validate_pin_use
- ai/plugin.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- exportedDevicePorts
- test_response_map.py
- FixtureHTTP
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- WorkflowInputRow.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- ButtonDevice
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
- led_char_display/plugin.py
- file_reader/plugin.py
- formatCode
- save
- plugins/__init__.py
- Context
- HttpJsonSource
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
- InterfaceOutput
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- invalidate
- useAppTheme.ts
- useGpioModeLabel
- run
- setup.js
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- check.mjs
- app.vue
- coerce_options
- index.ts
- ResultViewer
- deviceNameTaken
- LEDDevice
- useAppearancePreferences.ts
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- addPanel
- terminalPin
- InterfaceBusDevice
- sdk.py
- outputStateLabel
- interface_drivers.py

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

## Communities (170 total, 40 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (124): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+116 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "Any"
Cohesion: 0.11
Nodes (24): create_first_admin(), web_setup_enabled(), scrub(), action_output(), action_slot(), auth_session(), bus_transaction(), control_output() (+16 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (45): action, actions, activeFile, { ask }, busy, capability, Device, device (+37 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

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
Cohesion: 0.05
Nodes (35): initialize_database(), DeviceSetupTests, WorkflowControlsTests, device_ids(), sample_burst(), ancestors(), walk(), Case (+27 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (51): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+43 more)

### Community 14 - "RC522"
Cohesion: 0.07
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "board.py"
Cohesion: 0.17
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "v2.py"
Cohesion: 0.06
Nodes (18): DeviceDirection, DevicePlugin, declarations(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), _https_url() (+10 more)

### Community 19 - "sampleOutput"
Cohesion: 0.11
Nodes (20): boundSample(), canTestStep, capability(), conditionMissingSources, conditionValueType, hasEffects, inputFields, inspecting (+12 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_v2.py"
Cohesion: 0.11
Nodes (7): main(), prompt_password(), run_admin(), get_db_path(), encode(), filter_clause(), WebhookTests

### Community 24 - "declaredOutput"
Cohesion: 0.12
Nodes (19): drag(), addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), canDropShownOutput(), declaredOutput(), dropShownOutput() (+11 more)

### Community 25 - "response_map.py"
Cohesion: 0.15
Nodes (15): JavaScriptError, run_js_function(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields() (+7 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatting (+9 more)

### Community 27 - "request.py"
Cohesion: 0.15
Nodes (11): list_models(), local_base_url(), provider_request(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path() (+3 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.16
Nodes (22): announce(), capture(), clearWorkflow(), discardDraft(), explain(), load(), loadWorkflowFromRoute(), publish() (+14 more)

### Community 30 - "create_device"
Cohesion: 0.13
Nodes (19): button_callback(), callback(), checked_device_name(), create_device(), delete_device(), detach_device(), DeviceConfig, DeviceCreate (+11 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.14
Nodes (22): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+14 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 33 - "run_test"
Cohesion: 0.14
Nodes (14): run_test(), callback(), resolve(), action_inputs(), field_value(), fields(), Instance, redact() (+6 more)

### Community 34 - "test_hardware.py"
Cohesion: 0.11
Nodes (7): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests, RotaryEncoderTests

### Community 35 - "auth.py"
Cohesion: 0.08
Nodes (19): create_session(), hash_password(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+11 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.12
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

### Community 38 - "HardwareManager"
Cohesion: 0.15
Nodes (4): HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

### Community 39 - "workflows.py"
Cohesion: 0.15
Nodes (6): require_user(), logs(), runtimes(), topic_name(), numeric_ports(), valid_webhook_url()

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.10
Nodes (21): appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), defaultOutputBinding(), manualTrigger, needsValue(), numericDevices, numericPorts() (+13 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (20): device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), interface_order(), InterfaceBinding, resolve_binding() (+12 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "json"
Cohesion: 0.21
Nodes (3): migrate_http_reference(), retire_plugin_timers(), main()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "SensorHistory"
Cohesion: 0.18
Nodes (6): polling_interval(), Recording, SensorHistory, store_sample(), numeric(), validate_threshold()

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "timed_triggers.py"
Cohesion: 0.23
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "MqttBridge"
Cohesion: 0.11
Nodes (11): connect(), flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop(), telemetry_loop(), MqttBridge (+3 more)

### Community 52 - "backend/main.py"
Cohesion: 0.08
Nodes (22): ai_models(), AiModelsPayload, BoardSelection, BusTransaction, devices(), health(), HttpPreviewPayload, HttpResolvePayload (+14 more)

### Community 53 - "downloads/main.py"
Cohesion: 0.10
Nodes (18): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+10 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.09
Nodes (14): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, hasActions (+6 more)

### Community 56 - "log_activity"
Cohesion: 0.18
Nodes (9): DiagnosticHandler, record_log(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity(), publish_action() (+1 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "vue"
Cohesion: 0.29
Nodes (5): model, name, SelectOption, vue@^3.5.0, vue

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 61 - "ancestors"
Cohesion: 0.18
Nodes (11): activeStepInputs(), ancestors(), collect(), containsInvalidBinding(), failedConditionPrerequisite, hasGapOnPath, invalidBindings, predecessors (+3 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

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

### Community 71 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.16
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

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

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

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

### Community 90 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "run.mjs"
Cohesion: 0.10
Nodes (18): [source, resultFile, errorFile, maxResultChars], sourceUrl, buildBundledPanels(), bundled, compile(), frontend, panels(), helpRoutes (+10 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "PluginPanel.vue"
Cohesion: 0.15
Nodes (18): font, codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit() (+10 more)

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

### Community 103 - "Context"
Cohesion: 0.16
Nodes (11): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests, main(), access(), invoke() (+3 more)

### Community 104 - "HttpJsonSource"
Cohesion: 0.16
Nodes (7): create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), port_definitions(), HttpSourceValidationTests

### Community 105 - "label"
Cohesion: 0.13
Nodes (20): automaticLayout, addBranches, invalidMerges, iterationPath, label(), logStatus(), loopScope(), mergeChoices (+12 more)

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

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
Cohesion: 0.28
Nodes (9): drop(), selected, applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey() (+1 more)

### Community 117 - "base.py"
Cohesion: 0.13
Nodes (17): action(), ActionSpec, _Capability, DeviceDefinition, DeviceInterface, event(), EventSpec, FieldChoice (+9 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.16
Nodes (14): addDraft(), complete(), execute(), expectedBindings, generateBindings(), jsonObject(), isPythonBindings(), isPythonIdentifier() (+6 more)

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

### Community 130 - "invalidate"
Cohesion: 0.10
Nodes (22): addCase(), addRule(), applyTrigger(), changeBranch(), closeTriggerSourceBuilder(), copySourceToWorkflow(), dismissWorkflowDialog(), insertStep() (+14 more)

### Community 133 - "run"
Cohesion: 0.33
Nodes (6): ensureSelectedSource(), latestTriggerReading(), parseSample(), run(), runSelectedStep(), samplePlaceholder

### Community 137 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 148 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 156 - "index.ts"
Cohesion: 0.15
Nodes (7): open, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme, sendPanelMessage()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 160 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

### Community 161 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 167 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 171 - "outputStateLabel"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 181 - "interface_drivers.py"
Cohesion: 0.12
Nodes (5): open_device(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1315 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppModal.vue`, `package.json`, `Panel.vue`, `index.ts`, `AppSelect.vue`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015037593984962405 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `socket.io-client` connect `package.json` to `usePinpilot.ts`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._