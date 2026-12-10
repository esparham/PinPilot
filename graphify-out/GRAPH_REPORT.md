# Graph Report - PinPilot  (2026-12-10)

## Corpus Check
- 193 files · ~143,574 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2379 nodes · 4665 edges · 149 communities (111 shown, 38 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 251 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `352833a8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- board.py
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- connect
- hardware.vue
- insertStep
- package.json
- HardwareManager
- test_response_map.py
- rc522/plugin.py
- WorkflowValue.vue
- RoadmapTests
- usePinpilot.ts
- script_source/plugin.py
- gpiozero_factory.py
- file_logger/plugin.py
- invalidate
- default.vue
- development.py
- request.py
- workflow.ts
- JsCodeEditor.vue
- base.py
- PluginQuickControl.vue
- requestWork
- HttpJsonSource
- AppSelect.vue
- main.py
- auth.py
- workflows.py
- plugins/__init__.py
- diagnostics.vue
- pages/index.vue
- worker.py
- usesDataSourcesPage
- plugins.vue
- test_hardware.py
- projects.py
- MqttBridge
- run_test
- WorkflowCanvas.vue
- dropShownOutput
- ProjectTransfer.vue
- response_map.py
- settings.vue
- sources/index.vue
- bindingValue
- Draft
- JsTransformEditor.vue
- PluginActionRunner.vue
- label
- ref
- definitionFor
- PinRole
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- MPU6050
- gpiozero_factory.py
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- gpio_reference/plugin.py
- sdk.py
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- run_python.py
- Package
- exportedDevicePorts
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- app.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- inspectsOutput
- dht22/plugin.py
- dev-backend.sh
- SharedI2cPins.vue
- detail.vue
- draftRow
- ActivityLog
- cpu_temperature/plugin.py
- value
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- WorkflowInputRow.vue
- file_reader/plugin.py
- formatCode
- pinAvailable
- v2.py
- ai/plugin.py
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- .add_device
- result_viewer/plugin.py
- execute
- manifest
- FixtureHTTP
- Message
- save
- useAppAccent.ts
- pluginDevelopment.ts
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- pinMessage
- scripts
- Worker
- dev-frontend.sh
- useAppTheme.ts
- useGpioModeLabel
- deviceLabelTop
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- bodyText
- complete
- coerce_option_value

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 42 edges
3. `Workflows` - 41 edges
4. `PluginV2Tests` - 40 edges
5. `initialize_database()` - 28 edges
6. `gpio_hooks()` - 23 edges
7. `RoadmapTests` - 22 edges
8. `run_test()` - 20 edges
9. `main()` - 19 edges
10. `request_sample()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `board_info()` --uses--> `PinRole`  [INFERRED]
  backend/board.py → backend/plugins/base.py
- `validate_pin_use()` --uses--> `PinRole`  [INFERRED]
  backend/board.py → backend/plugins/base.py
- `ResolveOverrides` --uses--> `FieldSpec`  [INFERRED]
  backend/plugins/sdk.py → backend/plugins/base.py
- `ResolveOverrides` --uses--> `ActionSpec`  [INFERRED]
  backend/plugins/sdk.py → backend/plugins/base.py

## Import Cycles
- None detected.

## Communities (149 total, 38 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (114): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+106 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "board.py"
Cohesion: 0.24
Nodes (5): board_info(), _match_model(), _read_model(), validate_pin_use(), PluginDeclarationTests

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (39): action, actions, activeFile, { ask }, busy, Device, device, devices (+31 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (5): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (33): changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History, history (+25 more)

### Community 8 - "connect"
Cohesion: 0.08
Nodes (18): connect(), flush_logs(), logs(), persist_logs(), runtimes(), disconnect(), get_setting(), lifespan() (+10 more)

### Community 9 - "hardware.vue"
Cohesion: 0.06
Nodes (33): addDevice(), boardRows, busy, chosenDevice, closeDeviceModal(), deviceKinds, deviceModalOpen, deviceTypeOptions (+25 more)

### Community 10 - "insertStep"
Cohesion: 0.10
Nodes (22): duplicateName, deviceNameTaken(), numericDevicePorts(), appendAfterSelected(), chooseAdd(), insertStep(), manualTrigger, needsValue() (+14 more)

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (35): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+27 more)

### Community 12 - "HardwareManager"
Cohesion: 0.21
Nodes (3): HardwareManager, MotionSensorTests, on_event()

### Community 13 - "test_response_map.py"
Cohesion: 0.20
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 14 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), RC522, Reader, resolve()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 17 - "usePinpilot.ts"
Cohesion: 0.09
Nodes (27): ActivityEntry, Board, configuredStatusText(), Device, DeviceControl, DeviceDefinition, DeviceStatus, FieldMapping (+19 more)

### Community 18 - "script_source/plugin.py"
Cohesion: 0.23
Nodes (11): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+3 more)

### Community 19 - "gpiozero_factory.py"
Cohesion: 0.22
Nodes (4): release_gpio_pins(), InfraredReceiver, open_device(), InfraredReceiverTests

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "invalidate"
Cohesion: 0.11
Nodes (22): activeStepInputs(), addCase(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding(), dismissWorkflowDialog() (+14 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "development.py"
Cohesion: 0.14
Nodes (9): drain_output(), run_process(), build(), check_path(), draft_files(), import_archive(), imported_draft(), resolve_draft() (+1 more)

### Community 24 - "request.py"
Cohesion: 0.17
Nodes (10): resolve_credential(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+2 more)

### Community 25 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+9 more)

### Community 27 - "base.py"
Cohesion: 0.13
Nodes (16): action(), ActionSpec, _Capability, DeviceDefinition, event(), EventSpec, FieldChoice, FieldCondition (+8 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.11
Nodes (31): remove(), ask(), announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain() (+23 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "main.py"
Cohesion: 0.05
Nodes (74): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload (+66 more)

### Community 33 - "auth.py"
Cohesion: 0.08
Nodes (21): create_first_admin(), create_session(), hash_password(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+13 more)

### Community 34 - "workflows.py"
Cohesion: 0.08
Nodes (12): require_user(), initialize_database(), migrate_http_reference(), retire_plugin_timers(), topic_name(), numeric_ports(), DeviceSetupTests, ScheduleClockTests (+4 more)

### Community 35 - "plugins/__init__.py"
Cohesion: 0.16
Nodes (14): get_db_path(), delete_device(), detach_device(), install_package(), uninstall_plugin(), builtin_directories(), check_package(), load_packages() (+6 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): active, controlActive(), enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows (+3 more)

### Community 38 - "worker.py"
Cohesion: 0.27
Nodes (6): Context, main(), invoke(), notify(), respond(), send()

### Community 39 - "usesDataSourcesPage"
Cohesion: 0.20
Nodes (10): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, componentTypes, devices, hardware, sources (+2 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "test_hardware.py"
Cohesion: 0.12
Nodes (4): LGPIOLightSensor, HttpSourceValidationTests, LightSensorTests, RC522Tests

### Community 42 - "projects.py"
Cohesion: 0.19
Nodes (15): device_name_keys(), project_import(), project_preview(), get_device_definition(), plugin_summaries(), public_options(), clean_configuration(), export_draft() (+7 more)

### Community 44 - "run_test"
Cohesion: 0.19
Nodes (7): run_test(), callback(), resolve(), Instance, redact(), clean(), collect()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.13
Nodes (18): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, connector(), emit, finishDrag(), layout, moveWithKeys() (+10 more)

### Community 46 - "dropShownOutput"
Cohesion: 0.14
Nodes (17): drag(), addField(), allowShownOutputDrop(), bindingChoices, canDropShownOutput(), declaredOutput(), dropShownOutput(), outputAt() (+9 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "response_map.py"
Cohesion: 0.13
Nodes (16): JavaScriptError, run_js_function(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name() (+8 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 52 - "Draft"
Cohesion: 0.06
Nodes (32): field_value(), WorkflowControlsTests, device_ids(), ancestors(), Case, device_ids(), Draft, dump() (+24 more)

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "label"
Cohesion: 0.18
Nodes (13): addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches, runOptions, pathLabel() (+5 more)

### Community 56 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 57 - "definitionFor"
Cohesion: 0.20
Nodes (15): definitionFor(), actionOptions, capabilities(), currentDefinition, deviceActions(), latestTriggerReading(), matchesPicker(), pickerSections (+7 more)

### Community 58 - "PinRole"
Cohesion: 0.27
Nodes (4): DeviceDirection, DeviceInterface, FieldType, PinRole

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.13
Nodes (14): capabilities, current, definition, device, instance, instanceId, instances, isSharedI2c (+6 more)

### Community 61 - "PluginFields.vue"
Cohesion: 0.17
Nodes (10): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+2 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "MPU6050"
Cohesion: 0.36
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 64 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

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

### Community 71 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, OSClaim, _OSPins, ResolveOverrides, SPIClaim

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 76 - "Package"
Cohesion: 0.17
Nodes (6): DevicePlugin, _field_spec(), _field_specs(), _named(), Package, _pin_ui()

### Community 77 - "exportedDevicePorts"
Cohesion: 0.50
Nodes (5): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), recordingCount, sensors

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 82 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "WorkflowOutput.vue"
Cohesion: 0.20
Nodes (9): emit, entries, expanded, isObject, label, path, props, summary (+1 more)

### Community 85 - "inspectsOutput"
Cohesion: 0.12
Nodes (19): boundSample(), canTestStep, capability(), conditionMissingSources, conditionValueType, hasEffects, inputFields, inspecting (+11 more)

### Community 86 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "SharedI2cPins.vue"
Cohesion: 0.22
Nodes (8): pins, props, store, usesPin(), pinFill(), pinTitle(), pinUsers(), usedBy()

### Community 89 - "detail.vue"
Cohesion: 0.25
Nodes (7): definitionFor(), definition, device, editing, route, store, { t }

### Community 90 - "draftRow"
Cohesion: 0.31
Nodes (9): deviceRow(), deviceWirePath(), draftLabelTextY(), draftLabelTop(), draftRow(), draftWirePath(), pinRowY(), pinWirePath() (+1 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 94 - "run.mjs"
Cohesion: 0.25
Nodes (3): [source, resultFile, errorFile, maxResultChars], sourceUrl, helpRoutes

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "PluginPanel.vue"
Cohesion: 0.46
Nodes (7): emit, frame, initialize(), props, receive(), send(), sendState()

### Community 98 - "WorkflowInputRow.vue"
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "pinAvailable"
Cohesion: 0.38
Nodes (7): changeDeviceKind(), defaultsFor(), openEdit(), openPin(), pinAvailable(), selectablePins, selectPin()

### Community 102 - "v2.py"
Cohesion: 0.18
Nodes (13): action_inputs(), _control_specs(), extract_archive(), fields(), install(), _path(), prepare(), _public_value() (+5 more)

### Community 105 - "ai/plugin.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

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

### Community 119 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.40
Nodes (4): addDraft(), PluginDraft, PluginDraftFile, pluginTemplate()

### Community 122 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.25
Nodes (7): copy_package(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest, validate(), DevelopmentTests

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 125 - "pinMessage"
Cohesion: 0.50
Nodes (4): pinButtonLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 133 - "deviceLabelTop"
Cohesion: 1.00
Nodes (3): deviceLabelHeight(), deviceLabelTextY(), deviceLabelTop()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1089 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `HardwareManager` (e.g. with `Instance` and `MotionSensorTests`) actually correct?**
  _`HardwareManager` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.01639344262295082 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `main.py`, `auth.py`, `workflows.py`, `plugins/__init__.py`, `PluginV2Tests`, `ai/plugin.py`, `projects.py`, `RoadmapTests`, `Draft`, `request.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `main.py`, `workflows.py`, `board.py`, `test_hardware.py`, `run_test`, `RoadmapTests`, `.add_device`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._