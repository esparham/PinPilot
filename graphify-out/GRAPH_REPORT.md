# Graph Report - PinPilot  (2026-12-10)

## Corpus Check
- 195 files · ~145,398 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2420 nodes · 4783 edges · 143 communities (107 shown, 36 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 274 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f6006ecc`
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
- connect
- hardware.vue
- insertStep
- package.json
- HardwareManager
- ai/plugin.py
- gpiozero_factory.py
- WorkflowValue.vue
- RoadmapTests
- usePinpilot.ts
- script_source/plugin.py
- test_infrared_receiver.py
- file_logger/plugin.py
- invalidate
- default.vue
- worker.py
- request.py
- LCD1602
- JsCodeEditor.vue
- base.py
- PluginQuickControl.vue
- requestWork
- development.py
- AppSelect.vue
- main.py
- auth.py
- json
- plugins/__init__.py
- diagnostics.vue
- pages/index.vue
- MqttBridge
- FieldSpec
- plugins.vue
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- projects.py
- workflows.py
- run_test
- WorkflowCanvas.vue
- inspectsOutput
- ProjectTransfer.vue
- response_map.py
- settings.vue
- sources/index.vue
- board.py
- Workflows
- JsTransformEditor.vue
- PluginActionRunner.vue
- label
- ref
- definitionFor
- coerce_option_value
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- MPU6050
- usesDataSourcesPage
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- gpio_reference/plugin.py
- run_test
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- run_python.py
- Package
- stage
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- app.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- test_hardware.py
- dev-backend.sh
- SharedI2cPins.vue
- detail.vue
- draftRow
- ActivityLog
- cpu_temperature/plugin.py
- WorkflowInputRow.vue
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- on_event
- file_reader/plugin.py
- formatCode
- pinAvailable
- v2.py
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- RC522
- result_viewer/plugin.py
- FixtureHTTP
- Message
- save
- useAppAccent.ts
- pluginDevelopment.ts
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

## God Nodes (most connected - your core abstractions)
1. `connect()` - 83 edges
2. `HardwareManager` - 44 edges
3. `Workflows` - 41 edges
4. `PluginV2Tests` - 41 edges
5. `LCD1602` - 35 edges
6. `initialize_database()` - 28 edges
7. `gpio_hooks()` - 23 edges
8. `RoadmapTests` - 22 edges
9. `run_test()` - 20 edges
10. `RC522` - 19 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `HardwareManager` --uses--> `DeviceDirection`  [INFERRED]
  backend/hardware.py → backend/plugins/base.py
- `HardwareManager` --uses--> `Instance`  [INFERRED]
  backend/hardware.py → backend/plugins/v2.py
- `PluginV2Tests` --uses--> `HardwareManager`  [INFERRED]
  backend/plugins/test_v2.py → backend/hardware.py

## Import Cycles
- None detected.

## Communities (143 total, 36 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (114): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+106 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "test_response_map.py"
Cohesion: 0.22
Nodes (17): normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports(), test_configured_outputs() (+9 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (43): action, actions, activeFile, { ask }, busy, Device, device, devices (+35 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), read_driver()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "connect"
Cohesion: 0.13
Nodes (10): flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop(), telemetry_loop(), DeviceSetupTests, LifespanTests (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.06
Nodes (33): addDevice(), boardRows, busy, chosenDevice, closeDeviceModal(), deviceKinds, deviceModalOpen, deviceTypeOptions (+25 more)

### Community 10 - "insertStep"
Cohesion: 0.11
Nodes (22): duplicateName, drag(), deviceNameTaken(), appendAfterSelected(), chooseAdd(), insertStep(), manualTrigger, needsValue() (+14 more)

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (35): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+27 more)

### Community 12 - "HardwareManager"
Cohesion: 0.16
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 13 - "ai/plugin.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 14 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.04
Nodes (55): hasRequestUrl, reviewRequestValue(), drop(), selected, add(), applyBinding(), availableName(), binding (+47 more)

### Community 16 - "RoadmapTests"
Cohesion: 0.13
Nodes (7): Recording, SensorHistory, store_sample(), RoadmapTests, action(), present(), numeric()

### Community 17 - "usePinpilot.ts"
Cohesion: 0.09
Nodes (32): outputs, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition (+24 more)

### Community 18 - "script_source/plugin.py"
Cohesion: 0.14
Nodes (16): open_device(), preview(), resolve(), run(), script_files(), script_source(), ScriptSource, check_python_enabled() (+8 more)

### Community 19 - "test_infrared_receiver.py"
Cohesion: 0.22
Nodes (5): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "invalidate"
Cohesion: 0.09
Nodes (26): activeStepInputs(), addCase(), addField(), addRule(), ancestors(), applyTrigger(), changeBranch(), containsInvalidBinding() (+18 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "worker.py"
Cohesion: 0.31
Nodes (5): main(), invoke(), notify(), respond(), send()

### Community 24 - "request.py"
Cohesion: 0.19
Nodes (9): preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), transform_value(), encode_body() (+1 more)

### Community 25 - "LCD1602"
Cohesion: 0.12
Nodes (4): _cells(), LCD1602, _normalize(), open_device()

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+9 more)

### Community 27 - "base.py"
Cohesion: 0.12
Nodes (12): action(), ActionSpec, _Capability, DeviceInterface, event(), EventSpec, FieldChoice, FieldCondition (+4 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "requestWork"
Cohesion: 0.13
Nodes (26): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), loadWorkflowFromRoute(), parseSample() (+18 more)

### Community 30 - "development.py"
Cohesion: 0.23
Nodes (8): build(), check_path(), draft_files(), import_archive(), imported_draft(), resolve_draft(), stage(), extract_archive()

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "main.py"
Cohesion: 0.05
Nodes (70): web_setup_enabled(), DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload (+62 more)

### Community 33 - "auth.py"
Cohesion: 0.08
Nodes (23): create_first_admin(), create_session(), hash_password(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+15 more)

### Community 34 - "json"
Cohesion: 0.08
Nodes (11): require_user(), initialize_database(), migrate_http_reference(), retire_plugin_timers(), logs(), runtimes(), node_executable(), run_node() (+3 more)

### Community 35 - "plugins/__init__.py"
Cohesion: 0.14
Nodes (17): delete_device(), detach_device(), get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package() (+9 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): active, controlActive(), enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows (+3 more)

### Community 39 - "FieldSpec"
Cohesion: 0.19
Nodes (7): FieldSpec, output(), create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.25
Nodes (7): copy_package(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest, validate(), DevelopmentTests

### Community 42 - "projects.py"
Cohesion: 0.18
Nodes (17): device_name_keys(), device_listing(), project_import(), project_preview(), get_device_definition(), configuration_options(), public_options(), _public_value() (+9 more)

### Community 43 - "workflows.py"
Cohesion: 0.13
Nodes (12): topic_name(), numeric_ports(), ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+4 more)

### Community 44 - "run_test"
Cohesion: 0.31
Nodes (4): Instance, redact(), clean(), collect()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "inspectsOutput"
Cohesion: 0.09
Nodes (28): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionMissingSources, conditionValueType, declaredOutput(), dropShownOutput() (+20 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "response_map.py"
Cohesion: 0.13
Nodes (16): JavaScriptError, run_js_function(), select_json_path(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name() (+8 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "board.py"
Cohesion: 0.24
Nodes (6): board_info(), _match_model(), _read_model(), validate_pin_use(), PinRole, PluginDeclarationTests

### Community 52 - "Workflows"
Cohesion: 0.07
Nodes (25): WorkflowControlsTests, device_ids(), ancestors(), Case, device_ids(), Draft, dump(), graph() (+17 more)

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "label"
Cohesion: 0.12
Nodes (19): connector(), layout, addBranches, bindingLabel(), canTestStep, capability(), inputFields, label() (+11 more)

### Community 56 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 57 - "definitionFor"
Cohesion: 0.24
Nodes (13): actionOptions, capabilities(), currentDefinition, deviceActions(), matchesPicker(), pickerSections, sourceActions(), stepIcon() (+5 more)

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
Cohesion: 0.22
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 64 - "usesDataSourcesPage"
Cohesion: 0.20
Nodes (10): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, componentTypes, devices, hardware, sources (+2 more)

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

### Community 71 - "run_test"
Cohesion: 0.29
Nodes (5): run_test(), callback(), resolve(), lookup(), resolve_action_input()

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 77 - "stage"
Cohesion: 0.48
Nodes (4): install(), prepare(), stage(), main()

### Community 78 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (9): appMark, busy, confirm, error, password, store, { t }, username (+1 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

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

### Community 86 - "test_hardware.py"
Cohesion: 0.13
Nodes (5): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "SharedI2cPins.vue"
Cohesion: 0.22
Nodes (8): pins, props, store, usesPin(), pinFill(), pinTitle(), pinUsers(), usedBy()

### Community 89 - "detail.vue"
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

### Community 90 - "draftRow"
Cohesion: 0.31
Nodes (9): deviceRow(), deviceWirePath(), draftLabelTextY(), draftLabelTop(), draftRow(), draftWirePath(), pinRowY(), pinWirePath() (+1 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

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
Cohesion: 0.17
Nodes (15): DeviceDefinition, DeviceDirection, FieldValueSpec, action_inputs(), _control_specs(), _field_spec(), _field_specs(), field_value() (+7 more)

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

### Community 111 - "RC522"
Cohesion: 0.11
Nodes (9): block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), RC522, Reader, resolve() (+1 more)

### Community 119 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.40
Nodes (4): addDraft(), PluginDraft, PluginDraftFile, pluginTemplate()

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
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1092 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `auth.py` to `main.py`, `json`, `plugins/__init__.py`, `MqttBridge`, `PluginV2Tests`, `connect`, `projects.py`, `workflows.py`, `ai/plugin.py`, `RoadmapTests`, `Workflows`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `Instance`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.01639344262295082 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `main.py`, `json`, `v2.py`, `PluginV2Tests`, `run_test`, `RoadmapTests`, `board.py`, `test_hardware.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._