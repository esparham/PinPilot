# Graph Report - PinPilot  (2026-12-14)

## Corpus Check
- 286 files · ~188,369 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 4, .woff2 2, .example 1)

## Summary
- 3073 nodes · 5974 edges · 173 communities (129 shown, 44 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 340 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3696a226`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- connect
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
- test_hardware.py
- usePinpilot.ts
- Package
- declaredOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- sampleOutput
- invalidate
- response_map.py
- JsCodeEditor.vue
- request.py
- PluginQuickControl.vue
- requestWork
- removeStep
- AppSelect.vue
- WorkflowOutput.vue
- workflows.py
- LGPIOLightSensor
- auth.py
- diagnostics.vue
- os
- .add_package_instance
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- plugins.vue
- insertStep
- projects.py
- JsTransformEditor.vue
- run_test
- WorkflowCanvas.vue
- Any
- ProjectTransfer.vue
- BoardPinout.vue
- settings.vue
- sources/index.vue
- test_roadmap.py
- backend/main.py
- downloads/main.py
- PluginActionRunner.vue
- ref
- Pico
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- run
- starter-projects.vue
- on_event
- ai/plugin.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- HardwarePinout.vue
- v2.py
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
- gpio_reference/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- HardwareInterfaceTests
- detail.vue
- AppCodeEditor.vue
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- led_char_display/plugin.py
- file_reader/plugin.py
- vue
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
- interface_drivers.py
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- run_python.py
- useAppTheme.ts
- useGpioModeLabel
- setup.js
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- app.vue
- index.ts
- deviceNameTaken
- HardwareDeviceControls.vue
- SharedI2cPins.vue
- addPanel
- terminalPin
- ShiftRegister
- RotaryPotentiometer
- AppMenu.vue
- outputStateLabel
- AppButton.vue
- AppDataGrid.vue
- AppDropzone.vue
- coerce_options
- Worker
- updatePythonBindings
- interface_drivers.py
- AppAccordion.vue
- readManifest

## God Nodes (most connected - your core abstractions)
1. `connect()` - 87 edges
2. `HardwareManager` - 48 edges
3. `Workflows` - 46 edges
4. `PluginV2Tests` - 43 edges
5. `LCD1602` - 35 edges
6. `HardwareInterfaceTests` - 29 edges
7. `initialize_database()` - 28 edges
8. `Package` - 24 edges
9. `RoadmapTests` - 24 edges
10. `gpio_hooks()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `status` --calls--> `statusText()`  [INFERRED]
  frontend/app/components/HardwareDeviceControls.vue → frontend/app/composables/usePinpilot.ts
- `hardware` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/index.vue → frontend/app/composables/usePinpilot.ts
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts

## Import Cycles
- None detected.

## Communities (173 total, 44 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (124): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+116 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "connect"
Cohesion: 0.20
Nodes (5): polling_interval(), Recording, SensorHistory, store_sample(), numeric()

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
Cohesion: 0.05
Nodes (42): { ask }, changing, chart, date(), deleteReadings(), emptyHistoryMessage, error, expandedSampleId (+34 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "Workflows"
Cohesion: 0.09
Nodes (14): connect(), initialize_database(), WorkflowControlsTests, device_ids(), sample_burst(), device_ids(), Draft, is_manual_trigger() (+6 more)

### Community 11 - "package.json"
Cohesion: 0.11
Nodes (27): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-json@^6.0.2 (+19 more)

### Community 12 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "RC522"
Cohesion: 0.07
Nodes (13): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+5 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "test_hardware.py"
Cohesion: 0.11
Nodes (12): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+4 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "Package"
Cohesion: 0.10
Nodes (12): DeviceDefinition, DevicePlugin, declarations(), _control_specs(), _field_spec(), _field_specs(), _https_url(), _localized_text() (+4 more)

### Community 19 - "declaredOutput"
Cohesion: 0.13
Nodes (18): allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput(), dropShownOutput() (+10 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "sampleOutput"
Cohesion: 0.13
Nodes (17): canTestStep, capability(), conditionMissingSources, hasEffects, inputFields, inspecting, inspectionResult, inspectionValue() (+9 more)

### Community 24 - "invalidate"
Cohesion: 0.09
Nodes (23): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), collect(), changeBranch(), containsInvalidBinding() (+15 more)

### Community 25 - "response_map.py"
Cohesion: 0.13
Nodes (16): JavaScriptError, run_js_function(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name() (+8 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatting (+9 more)

### Community 27 - "request.py"
Cohesion: 0.18
Nodes (9): extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value(), encode_body() (+1 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.12
Nodes (27): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), explain(), publish() (+19 more)

### Community 30 - "removeStep"
Cohesion: 0.19
Nodes (13): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), loadWorkflowFromRoute(), removeCanvasStep(), removeStep(), review() (+5 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 33 - "workflows.py"
Cohesion: 0.10
Nodes (29): topic_name(), numeric_ports(), validate_threshold(), ancestors(), walk(), Case, coerce_binding(), dump() (+21 more)

### Community 35 - "auth.py"
Cohesion: 0.06
Nodes (26): create_first_admin(), create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated() (+18 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "os"
Cohesion: 0.11
Nodes (16): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+8 more)

### Community 39 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.42
Nodes (4): copy_package(), DraftTest, validate(), DevelopmentTests

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "insertStep"
Cohesion: 0.09
Nodes (24): drag(), numericDevicePorts(), appendAfterSelected(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding(), insertStep() (+16 more)

### Community 42 - "projects.py"
Cohesion: 0.10
Nodes (19): device_name_keys(), migrate_http_reference(), retire_plugin_timers(), project_preview(), get_device_definition(), interface_order(), InterfaceBinding, resolve_binding() (+11 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 44 - "run_test"
Cohesion: 0.16
Nodes (11): run_test(), callback(), resolve(), action_inputs(), field_value(), fields(), Instance, redact() (+3 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "Any"
Cohesion: 0.17
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "test_roadmap.py"
Cohesion: 0.06
Nodes (16): flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop(), telemetry_loop(), MqttBridge, DeviceSetupTests (+8 more)

### Community 52 - "backend/main.py"
Cohesion: 0.04
Nodes (78): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload (+70 more)

### Community 53 - "downloads/main.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.22
Nodes (3): RoadmapTests, action(), present()

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 61 - "run"
Cohesion: 0.33
Nodes (6): ensureSelectedSource(), latestTriggerReading(), parseSample(), run(), runSelectedStep(), samplePlaceholder

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 64 - "ai/plugin.py"
Cohesion: 0.21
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

### Community 71 - "v2.py"
Cohesion: 0.10
Nodes (16): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+8 more)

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
Cohesion: 0.50
Nodes (5): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), recordingCount, sensors

### Community 76 - "test_response_map.py"
Cohesion: 0.18
Nodes (18): configured_outputs(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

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

### Community 84 - "gpio_reference/plugin.py"
Cohesion: 0.19
Nodes (3): ButtonDevice, LEDDevice, open_device()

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

### Community 90 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "run.mjs"
Cohesion: 0.08
Nodes (21): [source, resultFile, errorFile, maxResultChars], sourceUrl, browser, components, sdk, buildBundledPanels(), bundled, compile() (+13 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "PluginPanel.vue"
Cohesion: 0.18
Nodes (15): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+7 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "vue"
Cohesion: 0.11
Nodes (11): failedSource, dialog, open, active, id, props, value, descriptionId (+3 more)

### Community 101 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

### Community 102 - "plugins/__init__.py"
Cohesion: 0.18
Nodes (13): install_package(), uninstall_plugin(), DeviceDirection, builtin_directories(), check_package(), load_packages(), package_directory(), plugin_directory() (+5 more)

### Community 103 - "Context"
Cohesion: 0.16
Nodes (9): open_device(), Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond() (+1 more)

### Community 104 - "HttpJsonSource"
Cohesion: 0.20
Nodes (5): create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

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
Cohesion: 0.10
Nodes (25): action(), ActionSpec, _Capability, DeviceInterface, event(), EventSpec, FieldChoice, FieldCondition (+17 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.20
Nodes (9): addDraft(), complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings() (+1 more)

### Community 122 - "definitionFor"
Cohesion: 0.20
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "interface_drivers.py"
Cohesion: 0.16
Nodes (4): read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput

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

### Community 137 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 148 - "app.vue"
Cohesion: 0.11
Nodes (15): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+7 more)

### Community 156 - "index.ts"
Cohesion: 0.05
Nodes (10): value, selected, value, range, value, applyTheme(), installedFonts, onPanelMessage() (+2 more)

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

### Community 170 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 171 - "outputStateLabel"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 172 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

### Community 174 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 176 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 179 - "updatePythonBindings"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

### Community 181 - "interface_drivers.py"
Cohesion: 0.14
Nodes (5): release_gpio_pins(), InfraredReceiver, EdgeStream, InterfaceEncoder, InterfaceSwitch

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1380 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppMenu.vue`, `AppModal.vue`, `AppButton.vue`, `Panel.vue`, `AppDataGrid.vue`, `package.json`, `AppDropzone.vue`, `AppCodeEditor.vue`, `index.ts`, `AppSelect.vue`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015037593984962405 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `socket.io-client` connect `package.json` to `usePinpilot.ts`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._