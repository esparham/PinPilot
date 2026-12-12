# Graph Report - PinPilot  (2026-12-12)

## Corpus Check
- 218 files · ~164,509 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2687 nodes · 5311 edges · 160 communities (123 shown, 37 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 316 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8c99c94b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- RoadmapTests
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- pico_interface/plugin.py
- package.json
- workflows.py
- HardwareManager
- development.py
- WorkflowValue.vue
- connect
- usePinpilot.ts
- request.py
- test_response_map.py
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- typing
- inspectsOutput
- backend/main.py
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- requestWork
- workflow.ts
- AppSelect.vue
- dropShownOutput
- WorkflowInputRow.vue
- downloads/main.py
- workflows.py
- diagnostics.vue
- script_source/plugin.py
- invalidate
- run_test
- plugins.vue
- HardwarePinout.vue
- projects.py
- v2.py
- removeStep
- WorkflowCanvas.vue
- mqtt_bridge.py
- ProjectTransfer.vue
- base.py
- settings.vue
- sources/index.vue
- timed_triggers.py
- updatePythonBindings
- JsTransformEditor.vue
- PluginActionRunner.vue
- app.vue
- ref
- insertStep
- post
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- update_device
- AnalogInput
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- gpio_reference/plugin.py
- lifespan
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- RemoteButton
- plugins/__init__.py
- RotaryPotentiometer
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- test_hardware.py
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- save
- detail.vue
- invalidate
- ActivityLog
- cpu_temperature/plugin.py
- sdk.py
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- auth.py
- file_reader/plugin.py
- formatCode
- bindingValue
- stored_devices
- mqtt_bridge.py
- InterfaceEncoder
- bodyText
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- rc522/plugin.py
- definitionFor
- manifest
- ResultViewer
- pinAvailable
- hasCompatiblePins
- PluginControls.vue
- Message
- led/plugin.py
- useAppAccent.ts
- pluginDevelopment.ts
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- gpiozero
- scripts
- label
- Context
- dev-frontend.sh
- SensorHistory
- useAppTheme.ts
- useGpioModeLabel
- HardwareDeviceControls.vue
- pages/index.vue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- get
- Worker
- main
- addDevice
- pinMessage
- interface_drivers.py
- led_char_display/plugin.py
- SharedI2cPins.vue

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 49 edges
3. `PluginV2Tests` - 42 edges
4. `Workflows` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `HardwareInterfaceTests` - 25 edges
8. `Package` - 24 edges
9. `gpio_hooks()` - 24 edges
10. `RoadmapTests` - 23 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/pages/hardware.vue
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `wiresFor()` --calls--> `hardwarePinCapability()`  [INFERRED]
  frontend/app/components/HardwareWiring.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (160 total, 37 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (116): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+108 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (41): action, actions, activeFile, { ask }, busy, capability, Device, device (+33 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.12
Nodes (4): _cells(), LCD1602, _normalize(), open_device()

### Community 9 - "hardware.vue"
Cohesion: 0.05
Nodes (39): addingInterface, { ask }, busy, canSave, chosenDevice, connectedTerminals, deviceKinds, deviceModalOpen (+31 more)

### Community 10 - "pico_interface/plugin.py"
Cohesion: 0.07
Nodes (13): create_first_admin(), main(), prompt_password(), run_admin(), get_db_path(), firmware_settings(), open_device(), resolve() (+5 more)

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "workflows.py"
Cohesion: 0.12
Nodes (25): resolve(), numeric_ports(), validate_threshold(), ancestors(), Case, dump(), graph(), is_manual_trigger() (+17 more)

### Community 13 - "HardwareManager"
Cohesion: 0.06
Nodes (7): validate_pin_use(), HardwareManager, Pico, HardwareInterfaceTests, MotionSensorTests, on_event(), PinAllocationTests

### Community 14 - "development.py"
Cohesion: 0.15
Nodes (16): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+8 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "connect"
Cohesion: 0.11
Nodes (12): connect(), initialize_database(), DeviceSetupTests, WorkflowControlsTests, device_ids(), device_ids(), Draft, _public() (+4 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (36): outputs, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition (+28 more)

### Community 18 - "request.py"
Cohesion: 0.09
Nodes (17): resolve_credential(), migrate_http_reference(), retire_plugin_timers(), AiSource, create_ai(), list_models(), local_base_url(), preview() (+9 more)

### Community 19 - "test_response_map.py"
Cohesion: 0.06
Nodes (42): JavaScriptError, run_js_function(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths(), select_json_path() (+34 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.10
Nodes (25): boardHeader, boardPinControls, childrenByParent, chip(), configuredPins(), emit, props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "typing"
Cohesion: 0.32
Nodes (3): board_info(), _match_model(), _read_model()

### Community 24 - "inspectsOutput"
Cohesion: 0.12
Nodes (18): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+10 more)

### Community 25 - "backend/main.py"
Cohesion: 0.08
Nodes (29): action_output(), action_slot(), ai_models(), AiModelsPayload, BoardSelection, bus_transaction(), BusTransaction, control_output() (+21 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.10
Nodes (32): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+24 more)

### Community 30 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "dropShownOutput"
Cohesion: 0.16
Nodes (15): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionValueType, declaredOutput(), dropShownOutput(), outputAt() (+7 more)

### Community 33 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 34 - "downloads/main.py"
Cohesion: 0.17
Nodes (12): clear_input(), clear_pwm(), EdgeInput, exchange(), output(), prepare(), pwm_write(), response() (+4 more)

### Community 35 - "workflows.py"
Cohesion: 0.11
Nodes (13): create_session(), hash_password(), revoke_session(), secret_key(), verify_password(), cipher(), create_credential(), CredentialInput (+5 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "script_source/plugin.py"
Cohesion: 0.15
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

### Community 38 - "invalidate"
Cohesion: 0.10
Nodes (23): duplicateName, drag(), deviceNameTaken(), appendAfterSelected(), chooseAdd(), insertStep(), manualTrigger, needsValue() (+15 more)

### Community 39 - "run_test"
Cohesion: 0.18
Nodes (9): run_test(), callback(), action_inputs(), field_value(), fields(), Instance, redact(), clean() (+1 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 42 - "projects.py"
Cohesion: 0.14
Nodes (20): device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), connected_definition(), interface_order(), InterfaceBinding (+12 more)

### Community 43 - "v2.py"
Cohesion: 0.11
Nodes (15): DevicePlugin, declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text(), _named() (+7 more)

### Community 44 - "removeStep"
Cohesion: 0.16
Nodes (15): activeStepInputs(), ancestors(), applyTrigger(), containsInvalidBinding(), dismissWorkflowDialog(), invalidBindings, load(), predecessors (+7 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "mqtt_bridge.py"
Cohesion: 0.24
Nodes (3): topic_name(), main(), trigger_config()

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "base.py"
Cohesion: 0.11
Nodes (19): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+11 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "timed_triggers.py"
Cohesion: 0.23
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 52 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 56 - "ref"
Cohesion: 0.20
Nodes (4): { data: health }, { repositoryUrl, licenseText }, emit, Option

### Community 57 - "insertStep"
Cohesion: 0.27
Nodes (10): actionOptions, capabilities(), deviceActions(), matchesPicker(), matchingReadingSourceTypes, pickerSections, sourceActions(), stepIcon() (+2 more)

### Community 58 - "post"
Cohesion: 0.18
Nodes (11): web_setup_enabled(), auth_session(), develop_plugin(), login(), logout(), PinPilotStaticFiles, receive_webhook(), set_session_cookie() (+3 more)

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

### Community 63 - "update_device"
Cohesion: 0.17
Nodes (15): DiagnosticHandler, record_log(), scrub(), button_callback(), callback(), checked_device_name(), copy_plugin(), create_device() (+7 more)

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

### Community 70 - "gpio_reference/plugin.py"
Cohesion: 0.15
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 71 - "lifespan"
Cohesion: 0.18
Nodes (8): flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop(), telemetry_loop(), LifespanTests, TimedTriggers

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
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "test_hardware.py"
Cohesion: 0.06
Nodes (13): LGPIOLightSensor, DHTSensor, open_device(), MPU6050, open_device(), open_device(), PWMController, InterfaceI2C (+5 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, thresholdSourceTypes, componentTypes, devices, hardware (+3 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

### Community 90 - "invalidate"
Cohesion: 0.17
Nodes (12): addCase(), addField(), addRule(), changeBranch(), invalidate(), removeCase(), removeField(), removeRule() (+4 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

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

### Community 98 - "auth.py"
Cohesion: 0.13
Nodes (5): require_user(), session_user(), socket_is_authenticated(), logs(), runtimes()

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 102 - "stored_devices"
Cohesion: 0.16
Nodes (13): delete_device(), detach_device(), dispatch_event(), deliver(), HttpPreviewPayload, activate(), PackagePreviewPayload, preview_http_source() (+5 more)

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
Cohesion: 0.18
Nodes (13): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, connectionComplete, definitionFor(), endpointOptions() (+5 more)

### Community 113 - "manifest"
Cohesion: 0.67
Nodes (3): addDraft(), manifest, readManifest()

### Community 115 - "pinAvailable"
Cohesion: 0.31
Nodes (9): changeDeviceKind(), defaultsFor(), occupiesGpio(), openEdit(), openPin(), pinAvailable(), selectablePins, selectPin() (+1 more)

### Community 116 - "hasCompatiblePins"
Cohesion: 0.50
Nodes (4): canUseParent(), compatibleInterfaces, hasCompatiblePins(), assign()

### Community 117 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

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

### Community 127 - "label"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

### Community 128 - "Context"
Cohesion: 0.15
Nodes (6): release_gpio_pins(), InfraredReceiver, open_device(), EdgeStream, Context, InfraredReceiverTests

### Community 130 - "SensorHistory"
Cohesion: 0.24
Nodes (4): Recording, SensorHistory, store_sample(), numeric()

### Community 133 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 137 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): active, controlActive(), enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows (+3 more)

### Community 147 - "get"
Cohesion: 0.25
Nodes (6): devices(), health(), list_activity(), mqtt_status(), plugin_asset(), plugin_download()

### Community 154 - "main"
Cohesion: 0.73
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 155 - "addDevice"
Cohesion: 0.40
Nodes (5): addDevice(), closeDeviceModal(), openCreate(), pluginText(), submitDevice()

### Community 156 - "pinMessage"
Cohesion: 0.50
Nodes (4): pinButtonLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 158 - "interface_drivers.py"
Cohesion: 0.15
Nodes (4): read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.40
Nodes (4): pins, props, store, usesPin()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1186 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `auth.py`, `workflows.py`, `SensorHistory`, `RoadmapTests`, `stored_devices`, `lifespan`, `mqtt_bridge.py`, `PluginV2Tests`, `pico_interface/plugin.py`, `projects.py`, `plugins/__init__.py`, `workflows.py`, `mqtt_bridge.py`, `request.py`, `timed_triggers.py`, `backend/main.py`, `post`, `update_device`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016260162601626018 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Should `plugin-development.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.0425531914893617 - nodes in this community are weakly interconnected._