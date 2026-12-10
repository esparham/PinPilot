# Graph Report - PinPilot  (2026-12-10)

## Corpus Check
- 190 files · ~142,522 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2365 nodes · 4641 edges · 154 communities (112 shown, 42 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 275 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bffd0adb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- main.py
- plugin-development.vue
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- connect
- hardware.vue
- invalidate
- package.json
- HardwareManager
- response_map.py
- RC522
- WorkflowValue.vue
- RoadmapTests
- usePinpilot.ts
- os
- gpiozero_factory.py
- file_logger/plugin.py
- test_response_map.py
- default.vue
- development.py
- json
- workflow.ts
- JsCodeEditor.vue
- base.py
- PluginQuickControl.vue
- requestWork
- Any
- AppSelect.vue
- credentials.py
- Workflows
- test_v2.py
- plugins/__init__.py
- diagnostics.vue
- auth.py
- login
- .validate
- plugins.vue
- test_hardware.py
- projects.py
- workflows.py
- run_test
- WorkflowCanvas.vue
- dropShownOutput
- ProjectTransfer.vue
- pages/index.vue
- settings.vue
- sources/index.vue
- v2.py
- Draft
- JsTransformEditor.vue
- PluginActionRunner.vue
- label
- ref
- definitionFor
- ai/plugin.py
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- MPU6050
- timed_triggers.py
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
- cli.py
- Package
- worker.py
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
- HttpJsonSource
- run.mjs
- system_clock/plugin.py
- EditorFileTabs.vue
- PluginPanel.vue
- stage
- file_reader/plugin.py
- formatCode
- pinAvailable
- DeviceDefinition
- sys
- Worker
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- WorkflowInputRow.vue
- ancestors
- migrate_http_reference
- result_viewer/plugin.py
- LGPIOLightSensor
- coerce_option_value
- FixtureHTTP
- Message
- save
- useAppAccent.ts
- pluginDevelopment.ts
- .execute_published
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- pinMessage
- scripts
- RC522Tests
- .test_shutdown_waits_for_in_flight_poll_before_closing_devices
- dev-frontend.sh
- deviceNameTaken
- useAppTheme.ts
- useGpioModeLabel
- deviceLabelTop
- on_event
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
4. `PluginV2Tests` - 39 edges
5. `initialize_database()` - 28 edges
6. `gpio_hooks()` - 23 edges
7. `RoadmapTests` - 22 edges
8. `run_test()` - 20 edges
9. `request_sample()` - 19 edges
10. `RC522` - 19 edges

## Surprising Connections (you probably didn't know these)
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `device_ids()` --calls--> `connect()`  [EXTRACTED]
  backend/test_workflows.py → backend/db.py
- `HardwareManager` --uses--> `DeviceDirection`  [INFERRED]
  backend/hardware.py → backend/plugins/base.py
- `HardwareManager` --uses--> `Instance`  [INFERRED]
  backend/hardware.py → backend/plugins/v2.py

## Import Cycles
- None detected.

## Communities (154 total, 42 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (114): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+106 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "main.py"
Cohesion: 0.07
Nodes (38): DiagnosticHandler, record_log(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction() (+30 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (43): action, actions, activeFile, { ask }, busy, Device, device, devices (+35 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "connect"
Cohesion: 0.09
Nodes (12): connect(), flush_logs(), logs(), persist_logs(), runtimes(), disconnect(), lifespan(), schedule_loop() (+4 more)

### Community 9 - "hardware.vue"
Cohesion: 0.06
Nodes (33): addDevice(), boardRows, busy, chosenDevice, closeDeviceModal(), deviceKinds, deviceModalOpen, deviceTypeOptions (+25 more)

### Community 10 - "invalidate"
Cohesion: 0.07
Nodes (36): numericDevicePorts(), addCase(), addField(), addRule(), applyTrigger(), changeBranch(), dismissWorkflowDialog(), insertStep() (+28 more)

### Community 11 - "package.json"
Cohesion: 0.08
Nodes (35): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+27 more)

### Community 13 - "response_map.py"
Cohesion: 0.12
Nodes (16): JavaScriptError, run_js_function(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields() (+8 more)

### Community 14 - "RC522"
Cohesion: 0.12
Nodes (9): release_gpio_pins(), block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), RC522, Reader (+1 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.07
Nodes (31): hasRequestUrl, reviewRequestValue(), add(), availableName(), canBuild, containsBinding(), currentBindingLabel, depth (+23 more)

### Community 16 - "RoadmapTests"
Cohesion: 0.13
Nodes (7): Recording, SensorHistory, store_sample(), RoadmapTests, action(), present(), numeric()

### Community 17 - "usePinpilot.ts"
Cohesion: 0.09
Nodes (31): outputs, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition (+23 more)

### Community 18 - "os"
Cohesion: 0.14
Nodes (14): get_db_path(), node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files() (+6 more)

### Community 19 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "test_response_map.py"
Cohesion: 0.17
Nodes (19): configured_outputs(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "development.py"
Cohesion: 0.15
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 24 - "json"
Cohesion: 0.16
Nodes (11): resolve_credential(), preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path() (+3 more)

### Community 25 - "workflow.ts"
Cohesion: 0.08
Nodes (26): drop(), drag(), selected, applyBinding(), binding, drop(), Binding, bindingFor() (+18 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (17): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+9 more)

### Community 27 - "base.py"
Cohesion: 0.14
Nodes (15): action(), ActionSpec, _Capability, DeviceDirection, DeviceInterface, FieldChoice, FieldCondition, _FieldMetadata (+7 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (24): action, active, busy, error, execute(), fields, hold(), holdQueue (+16 more)

### Community 29 - "requestWork"
Cohesion: 0.14
Nodes (25): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), load(), loadWorkflowFromRoute() (+17 more)

### Community 30 - "Any"
Cohesion: 0.14
Nodes (19): BoardSelection, button_callback(), checked_device_name(), create_device(), device_listing(), DeviceCreate, devices(), ensure_result_viewer() (+11 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.13
Nodes (23): active, choose(), closeMenu(), emit, enabledOptions, floating, highlight(), listId (+15 more)

### Community 32 - "credentials.py"
Cohesion: 0.11
Nodes (7): create_credential(), CredentialInput, delete_credential(), list_credentials(), parse_credential(), save_credential(), update_credential()

### Community 33 - "Workflows"
Cohesion: 0.16
Nodes (4): initialize_database(), WorkflowControlsTests, device_ids(), Workflows

### Community 35 - "plugins/__init__.py"
Cohesion: 0.16
Nodes (16): delete_device(), detach_device(), get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "auth.py"
Cohesion: 0.20
Nodes (9): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+1 more)

### Community 38 - "login"
Cohesion: 0.12
Nodes (14): create_first_admin(), web_setup_enabled(), auth_session(), health(), list_activity(), login(), mqtt_status(), PinPilotStaticFiles (+6 more)

### Community 39 - ".validate"
Cohesion: 0.20
Nodes (13): ancestors(), dump(), graph(), iteration_owners(), map_values(), recorded(), redact(), reference() (+5 more)

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "test_hardware.py"
Cohesion: 0.19
Nodes (7): board_info(), _match_model(), _read_model(), validate_pin_use(), PinRole, MotionSensorTests, PluginDeclarationTests

### Community 42 - "projects.py"
Cohesion: 0.19
Nodes (16): device_name_keys(), project_import(), project_preview(), get_device_definition(), configuration_options(), public_options(), _public_value(), clean_configuration() (+8 more)

### Community 43 - "workflows.py"
Cohesion: 0.16
Nodes (13): topic_name(), field_value(), numeric_ports(), validate_threshold(), Case, coerce_binding(), Publish, resolve_action_input() (+5 more)

### Community 44 - "run_test"
Cohesion: 0.18
Nodes (8): run_test(), callback(), resolve(), Instance, redact(), clean(), collect(), lookup()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "dropShownOutput"
Cohesion: 0.13
Nodes (20): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), conditionMissingSources, conditionValueType, declaredOutput(), dropShownOutput() (+12 more)

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "pages/index.vue"
Cohesion: 0.12
Nodes (18): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, componentTypes, devices, enabledWorkflows, hardware (+10 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "v2.py"
Cohesion: 0.20
Nodes (12): action_inputs(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), fields(), _named(), _path() (+4 more)

### Community 52 - "Draft"
Cohesion: 0.24
Nodes (5): device_ids(), Draft, _public(), _row(), SaveDraft

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "label"
Cohesion: 0.13
Nodes (17): connector(), layout, addBranches, appendAfterSelected(), bindingLabel(), chooseAdd(), label(), nextStepOptions (+9 more)

### Community 56 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 57 - "definitionFor"
Cohesion: 0.18
Nodes (16): actionOptions, capabilities(), currentDefinition, deviceActions(), latestTriggerReading(), matchesPicker(), parseSample(), pickerSections (+8 more)

### Community 58 - "ai/plugin.py"
Cohesion: 0.25
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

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

### Community 64 - "timed_triggers.py"
Cohesion: 0.23
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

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

### Community 75 - "cli.py"
Cohesion: 0.22
Nodes (5): main(), prompt_password(), run_admin(), RecoveryTests, WebhookTests

### Community 77 - "worker.py"
Cohesion: 0.31
Nodes (6): Context, main(), invoke(), notify(), respond(), send()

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
Cohesion: 0.20
Nodes (10): canTestStep, capability(), hasEffects, inputFields, inspecting, inspectsOutput(), loggedStep, runResult (+2 more)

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
Cohesion: 0.22
Nodes (8): publishedSourcePorts(), definition, device, editing, outputs, route, store, { t }

### Community 90 - "draftRow"
Cohesion: 0.31
Nodes (9): deviceRow(), deviceWirePath(), draftLabelTextY(), draftLabelTop(), draftRow(), draftWirePath(), pinRowY(), pinWirePath() (+1 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 93 - "HttpJsonSource"
Cohesion: 0.32
Nodes (3): create_http_json(), HttpJsonSource, HttpSourceValidationTests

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

### Community 98 - "stage"
Cohesion: 0.48
Nodes (4): install(), prepare(), stage(), main()

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "pinAvailable"
Cohesion: 0.38
Nodes (7): changeDeviceKind(), defaultsFor(), openEdit(), openPin(), pinAvailable(), selectablePins, selectPin()

### Community 102 - "DeviceDefinition"
Cohesion: 0.33
Nodes (3): DeviceDefinition, event(), EventSpec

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

### Community 111 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 112 - "ancestors"
Cohesion: 0.33
Nodes (6): activeStepInputs(), ancestors(), containsInvalidBinding(), invalidBindings, predecessors, replayStep()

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

### Community 130 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 133 - "deviceLabelTop"
Cohesion: 1.00
Nodes (3): deviceLabelHeight(), deviceLabelTextY(), deviceLabelTop()

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1086 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `main.py`, `PluginV2Tests`, `RoadmapTests`, `os`, `json`, `Any`, `credentials.py`, `Workflows`, `test_v2.py`, `plugins/__init__.py`, `auth.py`, `login`, `.validate`, `projects.py`, `workflows.py`, `Draft`, `ai/plugin.py`, `timed_triggers.py`, `cli.py`, `migrate_http_reference`, `.execute_published`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `Instance`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.01639344262295082 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `main.py`, `test_v2.py`, `PluginV2Tests`, `test_hardware.py`, `run_test`, `RoadmapTests`, `test_response_map.py`, `base.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `ask()` connect `ask` to `invalidate`, `requestWork`, `emit`, `ProjectTransfer.vue`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._