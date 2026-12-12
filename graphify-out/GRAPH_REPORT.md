# Graph Report - PinPilot  (2026-12-11)

## Corpus Check
- 196 files · ~146,759 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 3, .example 1, .Dockerfile 1)

## Summary
- 2437 nodes · 4823 edges · 150 communities (119 shown, 31 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 279 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b4b64bcc`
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
- sdk.py
- package.json
- HardwareManager
- ai/plugin.py
- gpiozero_factory.py
- WorkflowValue.vue
- post
- usePinpilot.ts
- v2.py
- test_infrared_receiver.py
- file_logger/plugin.py
- removeStep
- default.vue
- worker.py
- request.py
- RoadmapTests
- JsCodeEditor.vue
- base.py
- PluginQuickControl.vue
- requestWork
- workflow.ts
- AppSelect.vue
- main.py
- board.py
- test_roadmap.py
- plugins/__init__.py
- diagnostics.vue
- development.py
- insertStep
- HttpJsonSource
- plugins.vue
- inspectsOutput
- projects.py
- os
- Worker
- WorkflowCanvas.vue
- Workflows
- ProjectTransfer.vue
- response_map.py
- settings.vue
- sources/index.vue
- Any
- .validate
- JsTransformEditor.vue
- PluginActionRunner.vue
- label
- ref
- insertStep
- run_test
- CredentialSettings.vue
- PluginDetailsDialog.vue
- PluginFields.vue
- starter-projects.vue
- MPU6050
- Draft
- JsonNode.vue
- AiModelPicker.vue
- ask
- guide.ts
- [[chapter]].vue
- gpio_reference/plugin.py
- bindingValue
- FieldMapper.vue
- ScriptFilesEditor.vue
- login.vue
- workflows.py
- db.py
- auth.py
- ActivityFeed.vue
- setup.vue
- DriverRuntime
- app.vue
- JsonTree.vue
- PluginCapabilityFields.vue
- WorkflowOutput.vue
- test_hardware.py
- pages/index.vue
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
- connect
- file_reader/plugin.py
- formatCode
- log_activity
- v2.py
- pages/index.vue
- BaseModel
- execute
- AppModal.vue
- CredentialPicker.vue
- HttpRequestLayout.vue
- resetFor
- emit
- RC522
- manifest
- result_viewer/plugin.py
- pinAvailable
- coerce_option_value
- FixtureHTTP
- Message
- save
- useAppAccent.ts
- pluginDevelopment.ts
- preview_http_source
- WorkflowWebhookRequest.vue
- useAppearancePreferences.ts
- scripts
- pinMessage
- lifespan
- dev-frontend.sh
- useAppTheme.ts
- useGpioModeLabel
- deviceLabelTop
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- bodyText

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
- `definition` --calls--> `definitionFor()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/pages/hardware.vue
- `device` --calls--> `usesDataSourcesPage()`  [INFERRED]
  frontend/app/pages/sources/detail.vue → frontend/app/composables/usePinpilot.ts
- `expectedBindings` --calls--> `pythonBindings()`  [INFERRED]
  frontend/app/pages/plugin-development.vue → frontend/app/utils/pluginDevelopment.ts
- `deleteDraft()` --calls--> `ask()`  [INFERRED]
  frontend/app/pages/plugin-development.vue → frontend/app/composables/useAppConfirm.ts
- `deleteFile()` --calls--> `ask()`  [INFERRED]
  frontend/app/pages/plugin-development.vue → frontend/app/composables/useAppConfirm.ts

## Import Cycles
- None detected.

## Communities (150 total, 31 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (116): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+108 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (53): actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave, canTest (+45 more)

### Community 2 - "test_response_map.py"
Cohesion: 0.20
Nodes (17): normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports(), test_configured_outputs() (+9 more)

### Community 3 - "plugin-development.vue"
Cohesion: 0.04
Nodes (39): action, actions, activeFile, { ask }, busy, Device, device, devices (+31 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (6): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), read_driver()

### Community 6 - "PluginV2Tests"
Cohesion: 0.15
Nodes (3): PluginV2Tests, _status_output(), _status_spec()

### Community 7 - "history.vue"
Cohesion: 0.06
Nodes (37): outputStateLabel(), changing, chart, emptyHistoryMessage, error, expandedSampleId, fitReadings, History (+29 more)

### Community 8 - "LCD1602"
Cohesion: 0.12
Nodes (4): _cells(), LCD1602, _normalize(), open_device()

### Community 9 - "hardware.vue"
Cohesion: 0.06
Nodes (33): addDevice(), boardRows, busy, chosenDevice, closeDeviceModal(), deviceKinds, deviceModalOpen, deviceTypeOptions (+25 more)

### Community 10 - "sdk.py"
Cohesion: 0.27
Nodes (6): _BusPins, GPIOClaim, I2CClaim, OSClaim, _OSPins, SPIClaim

### Community 11 - "package.json"
Cohesion: 0.09
Nodes (30): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/language@^6.13.1 (+22 more)

### Community 12 - "HardwareManager"
Cohesion: 0.15
Nodes (4): HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

### Community 13 - "ai/plugin.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 14 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.10
Nodes (20): add(), availableName(), canBuild, containsBinding(), depth, draftName, entries, entryField (+12 more)

### Community 16 - "post"
Cohesion: 0.11
Nodes (20): action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction (+12 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.09
Nodes (32): outputs, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition (+24 more)

### Community 18 - "v2.py"
Cohesion: 0.12
Nodes (6): extract_archive(), install(), _path(), prepare(), stage(), main()

### Community 19 - "test_infrared_receiver.py"
Cohesion: 0.22
Nodes (5): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "removeStep"
Cohesion: 0.16
Nodes (15): activeStepInputs(), ancestors(), applyTrigger(), containsInvalidBinding(), dismissWorkflowDialog(), invalidBindings, load(), predecessors (+7 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "worker.py"
Cohesion: 0.60
Nodes (5): main(), invoke(), notify(), respond(), send()

### Community 24 - "request.py"
Cohesion: 0.17
Nodes (10): preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+2 more)

### Community 25 - "RoadmapTests"
Cohesion: 0.23
Nodes (3): RoadmapTests, action(), present()

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (15): canFormat, code, configuration, external, formatError, formatLabel, formatting, highlighting (+7 more)

### Community 27 - "base.py"
Cohesion: 0.12
Nodes (14): action(), ActionSpec, _Capability, DeviceDefinition, DeviceInterface, event(), EventSpec, FieldChoice (+6 more)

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

### Community 32 - "main.py"
Cohesion: 0.09
Nodes (21): web_setup_enabled(), auth_session(), copy_plugin(), delete_device(), detach_device(), develop_plugin(), health(), list_activity() (+13 more)

### Community 33 - "board.py"
Cohesion: 0.24
Nodes (6): board_info(), _match_model(), _read_model(), validate_pin_use(), PinRole, PluginDeclarationTests

### Community 34 - "test_roadmap.py"
Cohesion: 0.16
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 35 - "plugins/__init__.py"
Cohesion: 0.15
Nodes (16): get_setting(), install_package(), list_plugins(), uninstall_plugin(), DeviceDirection, builtin_directories(), check_package(), configured_outputs() (+8 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 37 - "development.py"
Cohesion: 0.15
Nodes (14): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+6 more)

### Community 38 - "insertStep"
Cohesion: 0.08
Nodes (30): duplicateName, deviceNameTaken(), addCase(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd(), insertStep() (+22 more)

### Community 39 - "HttpJsonSource"
Cohesion: 0.19
Nodes (7): FieldSpec, output(), create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

### Community 40 - "plugins.vue"
Cohesion: 0.10
Nodes (17): activeCategory, activeOrigin, { ask }, busy, copyError, filteredPlugins, flash, groupedPlugins (+9 more)

### Community 41 - "inspectsOutput"
Cohesion: 0.07
Nodes (36): drag(), addField(), allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), canTestStep, capability() (+28 more)

### Community 42 - "projects.py"
Cohesion: 0.23
Nodes (13): device_name_keys(), get_device_definition(), configuration_options(), public_options(), _public_value(), clean_configuration(), export_draft(), export_project() (+5 more)

### Community 43 - "os"
Cohesion: 0.14
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.14
Nodes (16): automaticPositions, boundedPosition(), { branchLabel, runStatusLabel, stepLabel }, emit, finishDrag(), moveWithKeys(), outgoing, placedPositions (+8 more)

### Community 46 - "Workflows"
Cohesion: 0.15
Nodes (3): WorkflowControlsTests, device_ids(), Workflows

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "response_map.py"
Cohesion: 0.15
Nodes (15): JavaScriptError, run_js_function(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields() (+7 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "Any"
Cohesion: 0.18
Nodes (17): scrub(), BoardSelection, button_callback(), checked_device_name(), create_device(), device_listing(), DeviceCreate, devices() (+9 more)

### Community 52 - ".validate"
Cohesion: 0.17
Nodes (14): ancestors(), dump(), graph(), is_manual_trigger(), iteration_owners(), map_values(), recorded(), redact() (+6 more)

### Community 53 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 55 - "label"
Cohesion: 0.15
Nodes (15): connector(), layout, addBranches, bindingLabel(), label(), nextStepOptions, outputLabel(), parentBranches (+7 more)

### Community 56 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, emit (+1 more)

### Community 57 - "insertStep"
Cohesion: 0.18
Nodes (16): actionOptions, capabilities(), currentDefinition, deviceActions(), latestTriggerReading(), matchesPicker(), matchingReadingSourceTypes, pickerSections (+8 more)

### Community 58 - "run_test"
Cohesion: 0.18
Nodes (8): run_test(), callback(), resolve(), Instance, redact(), clean(), collect(), lookup()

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

### Community 63 - "MPU6050"
Cohesion: 0.22
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 64 - "Draft"
Cohesion: 0.23
Nodes (6): device_ids(), Draft, _public(), Publish, _row(), SaveDraft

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

### Community 71 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 73 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (10): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+2 more)

### Community 75 - "workflows.py"
Cohesion: 0.10
Nodes (6): logs(), runtimes(), topic_name(), main(), reference(), resolve_action_input()

### Community 76 - "db.py"
Cohesion: 0.11
Nodes (11): create_first_admin(), main(), prompt_password(), run_admin(), get_db_path(), initialize_database(), migrate_http_reference(), retire_plugin_timers() (+3 more)

### Community 77 - "auth.py"
Cohesion: 0.12
Nodes (16): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+8 more)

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

### Community 85 - "test_hardware.py"
Cohesion: 0.12
Nodes (6): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests

### Community 86 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): standaloneSources(), usesDataSourcesPage(), sourceCount, sourceTypes, thresholdSourceTypes, componentTypes, devices, hardware (+3 more)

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
Cohesion: 0.17
Nodes (11): drop(), editorRevision, emit, model, props, selected, applyBinding(), binding (+3 more)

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

### Community 98 - "connect"
Cohesion: 0.09
Nodes (11): delete_credential(), connect(), MqttBridge, numeric_ports(), Recording, SensorHistory, store_sample(), numeric() (+3 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 101 - "log_activity"
Cohesion: 0.15
Nodes (12): DiagnosticHandler, record_log(), callback(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity() (+4 more)

### Community 102 - "v2.py"
Cohesion: 0.13
Nodes (11): DevicePlugin, action_inputs(), _control_specs(), _field_spec(), _field_specs(), field_value(), fields(), _named() (+3 more)

### Community 103 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): active, controlActive(), enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows (+3 more)

### Community 104 - "BaseModel"
Cohesion: 0.22
Nodes (5): Case, Rule, Step, StepPosition, TestRun

### Community 105 - "execute"
Cohesion: 0.40
Nodes (5): execute(), generateBindings(), jsonObject(), isPythonBindings(), updatePythonBindings()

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
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), open_device(), RC522, Reader, resolve()

### Community 115 - "pinAvailable"
Cohesion: 0.38
Nodes (7): changeDeviceKind(), defaultsFor(), openEdit(), openPin(), pinAvailable(), selectablePins, selectPin()

### Community 119 - "save"
Cohesion: 0.40
Nodes (5): nextStep(), save(), snapshot(), testSource(), validateConfiguration()

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "pluginDevelopment.ts"
Cohesion: 0.20
Nodes (9): addDraft(), complete(), expectedBindings, isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings() (+1 more)

### Community 122 - "preview_http_source"
Cohesion: 0.33
Nodes (6): HttpPreviewPayload, PackagePreviewPayload, preview_http_source(), preview_package(), merge_options(), coerce_binding()

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 126 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 127 - "pinMessage"
Cohesion: 0.50
Nodes (4): pinButtonLabel(), pinMessage(), pinSelectionHint, pinWarnings

### Community 128 - "lifespan"
Cohesion: 0.22
Nodes (7): flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop(), telemetry_loop(), LifespanTests

### Community 133 - "deviceLabelTop"
Cohesion: 1.00
Nodes (3): deviceLabelHeight(), deviceLabelTextY(), deviceLabelTop()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1095 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `connect()` connect `connect` to `lifespan`, `main.py`, `test_roadmap.py`, `plugins/__init__.py`, `Draft`, `log_activity`, `PluginV2Tests`, `projects.py`, `workflows.py`, `db.py`, `auth.py`, `ai/plugin.py`, `Workflows`, `v2.py`, `Any`, `.validate`, `RoadmapTests`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `Instance`) actually correct?**
  _`HardwareManager` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.016260162601626018 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `main.py`, `board.py`, `test_roadmap.py`, `plugins/__init__.py`, `test_response_map.py`, `PluginV2Tests`, `v2.py`, `test_hardware.py`, `RoadmapTests`, `run_test`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `@codemirror/autocomplete` connect `package.json` to `JsCodeEditor.vue`, `plugin-development.vue`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._