# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 303 files · ~207,290 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3357 nodes · 6677 edges · 185 communities (138 shown, 47 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 466 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e454eea1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- script_source/plugin.py
- frontend/package.json
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- Pico
- dependencies
- test_response_map.py
- Panel.vue
- auth.py
- WorkflowValue.vue
- backend/main.py
- usePinpilot.ts
- ButtonDevice
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- http_json/plugin.py
- downloads/main.py
- dropShownOutput
- JsCodeEditor.vue
- base.py
- PluginQuickControl.vue
- t
- workflows.py
- AppSelect.vue
- index.ts
- timed_triggers.py
- response_map.py
- ShiftRegister
- diagnostics.vue
- development.py
- branchOptions
- preview.cjs
- plugins.vue
- plugins/__init__.py
- projects.py
- JsTransformEditor.vue
- diagnostics.py
- WorkflowCanvas.vue
- interface_drivers.py
- ProjectTransfer.vue
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- invalidate
- v2.py
- PluginActionRunner.vue
- AppTabs.vue
- connect
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- HardwareInterfaceTests
- starter-projects.vue
- SensorHistory
- json
- JsonTree.vue
- workflow.ts
- ask
- guide.ts
- compilerOptions
- HardwarePinout.vue
- WorkflowOutput.vue
- FieldMapper.vue
- run
- login.vue
- run_test
- t
- AppCodeEditor.vue
- PluginControls.vue
- setup.vue
- DriverRuntime
- PluginPanel.vue
- sdk.py
- PluginCapabilityFields.vue
- rc522/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- EdgeStream
- panels.mjs
- AiSource
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- HardwareManager
- system_clock/plugin.py
- EditorFileTabs.vue
- HttpRequestLayout.vue
- led_char_display/plugin.py
- file_reader/plugin.py
- AppButton.vue
- worker.py
- ScriptFilesEditor.vue
- [[chapter]].vue
- db.py
- AppCheckbox.vue
- AppModal.vue
- JsonNode.vue
- removeStep
- bindingValue
- ActivityFeed.vue
- vue
- Context
- AnalogInput
- RemoteButton
- addDevice
- AppDataGrid.vue
- bindingKey
- Message
- useAppAccent.ts
- main.ts
- definitionFor
- WorkflowWebhookRequest.vue
- loadMessages
- freeEndpoints
- scripts
- pinMessage
- PluginFields.vue
- dev-frontend.sh
- RotaryPotentiometer
- useAppTheme.ts
- useGpioModeLabel
- AppMenu.vue
- detail.vue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- ancestors
- coerce_options
- AppDropzone.vue
- HardwareManager
- Worker
- AiModelPicker.vue
- run_python.py
- EmailClient
- LEDDevice
- SharedI2cPins.vue
- terminalPin
- test_v2.py
- FakeSMTP
- resetFor
- setup.js
- email_client/plugin.py
- CredentialPicker.vue
- WorkflowInputRow.vue
- board.py
- ._dav_request
- FakeIMAP
- ._list_notes
- formatDate
- AppAccordion.vue
- AppRangeSlider.vue
- request
- emit
- safeHtml
- HardwareDeviceControls.vue
- save
- bodyText

## God Nodes (most connected - your core abstractions)
1. `t()` - 141 edges
2. `connect()` - 87 edges
3. `HardwareManager` - 50 edges
4. `Workflows` - 46 edges
5. `PluginV2Tests` - 45 edges
6. `LCD1602` - 35 edges
7. `EmailClient` - 30 edges
8. `initialize_database()` - 28 edges
9. `HardwareInterfaceTests` - 26 edges
10. `Package` - 24 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/PluginActionRunner.vue
- `timeLabel()` --calls--> `t()`  [INFERRED]
  frontend/app/components/ActivityFeed.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `loadModels()` --calls--> `t()`  [INFERRED]
  frontend/app/components/AiModelPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `options` --calls--> `t()`  [INFERRED]
  frontend/app/components/CredentialPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `reduceOptions` --calls--> `t()`  [INFERRED]
  frontend/app/components/FieldMapper.vue → backend/plugins/data_sources/email_client/web/Panel.vue

## Import Cycles
- None detected.

## Communities (185 total, 47 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (118): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+110 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (56): actionBinding(), actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave (+48 more)

### Community 2 - "script_source/plugin.py"
Cohesion: 0.12
Nodes (14): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+6 more)

### Community 3 - "frontend/package.json"
Cohesion: 0.12
Nodes (13): [source, resultFile, errorFile, maxResultChars], sourceUrl, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, vite@^8.3.5, @vitejs/plugin-vue@^6.0.10 (+5 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (6): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks()

### Community 7 - "history.vue"
Cohesion: 0.05
Nodes (40): outputStateLabel(), { ask }, changing, chart, date(), emptyHistoryMessage, error, expandedSampleId (+32 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 10 - "Pico"
Cohesion: 0.18
Nodes (3): firmware_settings(), open_device(), Pico

### Community 11 - "dependencies"
Cohesion: 0.08
Nodes (38): formatCode(), dependencies, @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1 (+30 more)

### Community 12 - "test_response_map.py"
Cohesion: 0.17
Nodes (18): configured_outputs(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "auth.py"
Cohesion: 0.09
Nodes (16): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+8 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "backend/main.py"
Cohesion: 0.04
Nodes (83): web_setup_enabled(), scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload, auth_session(), BoardSelection (+75 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.06
Nodes (42): outputs, duplicateName, ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl (+34 more)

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

### Community 23 - "http_json/plugin.py"
Cohesion: 0.13
Nodes (9): resolve_http_fields(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), build_ports(), fields_from_options(), port_definitions() (+1 more)

### Community 24 - "downloads/main.py"
Cohesion: 0.09
Nodes (21): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+13 more)

### Community 25 - "dropShownOutput"
Cohesion: 0.12
Nodes (20): addField(), allowShownOutputDrop(), bindingChoices, bindingLabel(), boundSample(), canDropShownOutput(), conditionValueType, declaredOutput() (+12 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "base.py"
Cohesion: 0.07
Nodes (25): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+17 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "t"
Cohesion: 0.13
Nodes (26): announce(), capture(), clearWorkflow(), discardDraft(), ensureSelectedSource(), explain(), load(), loadWorkflowFromRoute() (+18 more)

### Community 30 - "workflows.py"
Cohesion: 0.09
Nodes (29): topic_name(), numeric_ports(), ancestors(), walk(), Case, coerce_binding(), dump(), graph() (+21 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.06
Nodes (7): value, value, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme

### Community 33 - "timed_triggers.py"
Cohesion: 0.09
Nodes (11): disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates() (+3 more)

### Community 34 - "response_map.py"
Cohesion: 0.13
Nodes (14): JavaScriptError, run_js_function(), evaluate_http_transform(), _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), MappingError (+6 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

### Community 37 - "development.py"
Cohesion: 0.14
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+7 more)

### Community 38 - "branchOptions"
Cohesion: 0.13
Nodes (20): automaticLayout, addBranches, invalidMerges, iterationPath, label(), logStatus(), loopScope(), mergeChoices (+12 more)

### Community 39 - "preview.cjs"
Cohesion: 0.08
Nodes (17): browser, components, sdk, assert, commands, context(), disposable(), fs (+9 more)

### Community 40 - "plugins.vue"
Cohesion: 0.11
Nodes (16): activeCategory, activeOrigin, { ask }, busy, filteredPlugins, flash, groupedPlugins, installPlugin() (+8 more)

### Community 41 - "plugins/__init__.py"
Cohesion: 0.20
Nodes (14): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), load_packages(), package_directory() (+6 more)

### Community 42 - "projects.py"
Cohesion: 0.16
Nodes (14): get_device_definition(), connected_definition(), declarations(), interface_order(), InterfaceBinding, resolve_binding(), clean_configuration(), export_draft() (+6 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 44 - "diagnostics.py"
Cohesion: 0.15
Nodes (7): DiagnosticHandler, flush_logs(), logs(), persist_logs(), record_log(), runtimes(), lifespan()

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "interface_drivers.py"
Cohesion: 0.17
Nodes (5): read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput, open_gpio_interface()

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.04
Nodes (50): account, activeFolder, activeNoteUid, activeTab, available, availableTabs, bodyMode, busy (+42 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (17): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+9 more)

### Community 50 - "sources/index.vue"
Cohesion: 0.11
Nodes (11): { ask }, builderDefinition, builderKind, builderKindDescription, builderKindName, builderOpen, editing, pickerOpen (+3 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.06
Nodes (35): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, components, activationEvents, categories (+27 more)

### Community 52 - "invalidate"
Cohesion: 0.07
Nodes (31): addCase(), addRule(), appendAfterSelected(), changeBranch(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), defaultOutputBinding() (+23 more)

### Community 53 - "v2.py"
Cohesion: 0.08
Nodes (26): DevicePlugin, action_inputs(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), field_value(), fields() (+18 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 55 - "AppTabs.vue"
Cohesion: 0.33
Nodes (4): active, id, props, value

### Community 56 - "connect"
Cohesion: 0.09
Nodes (14): connect(), device_name_keys(), initialize_database(), WorkflowControlsTests, device_ids(), sample_burst(), device_ids(), Draft (+6 more)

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

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 63 - "SensorHistory"
Cohesion: 0.18
Nodes (6): polling_interval(), Recording, SensorHistory, store_sample(), numeric(), validate_threshold()

### Community 64 - "json"
Cohesion: 0.18
Nodes (10): resolve_credential(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+2 more)

### Community 65 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 66 - "workflow.ts"
Cohesion: 0.11
Nodes (17): Binding, capabilityIcons, ComparisonRule, ConditionMode, FieldChoice, OutputPath, Route, stepIcons (+9 more)

### Community 67 - "ask"
Cohesion: 0.29
Nodes (5): { confirmation, finish }, route, Confirmation, useAppConfirm(), finish()

### Community 68 - "guide.ts"
Cohesion: 0.20
Nodes (10): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+2 more)

### Community 69 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, esModuleInterop, lib, module, outDir, rootDir, skipLibCheck, sourceMap (+3 more)

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.09
Nodes (15): { data: health }, { repositoryUrl, licenseText }, capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied (+7 more)

### Community 71 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (10): add(), duplicateNames, emit, props, reduceOptions, remove(), sampleText(), { t } (+2 more)

### Community 73 - "run"
Cohesion: 0.22
Nodes (16): action(), createContact(), loadContacts(), loadEvents(), loadNotes(), openMessage(), removeContact(), removeCurrentNote() (+8 more)

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (11): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+3 more)

### Community 75 - "run_test"
Cohesion: 0.23
Nodes (4): run_test(), callback(), resolve(), Instance

### Community 76 - "t"
Cohesion: 0.11
Nodes (23): t(), controls, emit, header, props, { t }, remove(), ask() (+15 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.14
Nodes (12): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/state@^6.7.6, @codemirror/view@^6.44.2 (+4 more)

### Community 78 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (10): appMark, busy, confirm, error, password, store, submit(), { t } (+2 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.42
Nodes (3): DriverRuntime, handle(), open_device()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.07
Nodes (30): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+22 more)

### Community 82 - "sdk.py"
Cohesion: 0.26
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.07
Nodes (13): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+5 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.08
Nodes (13): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+5 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "EdgeStream"
Cohesion: 0.17
Nodes (4): open_device(), EdgeStream, InterfaceEncoder, InterfaceSwitch

### Community 89 - "panels.mjs"
Cohesion: 0.16
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AiSource"
Cohesion: 0.20
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "HardwareManager"
Cohesion: 0.19
Nodes (4): HardwareManager, EmailClientApiTests, MotionSensorTests, on_event()

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

### Community 101 - "worker.py"
Cohesion: 0.27
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 102 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 103 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 104 - "db.py"
Cohesion: 0.14
Nodes (7): create_first_admin(), main(), prompt_password(), run_admin(), get_db_path(), migrate_http_reference(), retire_plugin_timers()

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 108 - "removeStep"
Cohesion: 0.18
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), removeCanvasStep(), removeStep(), review(), select(), selectCanvasStep() (+4 more)

### Community 109 - "bindingValue"
Cohesion: 0.18
Nodes (11): hasRequestUrl, reviewRequestValue(), currentBindingLabel, isObject, sample, comparisonBinding, conditionBinding, logicBinding (+3 more)

### Community 110 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 111 - "vue"
Cohesion: 0.15
Nodes (6): failedSource, dialog, open, descriptionId, dismissed, vue

### Community 112 - "Context"
Cohesion: 0.18
Nodes (5): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "bindingKey"
Cohesion: 0.32
Nodes (8): drop(), applyBinding(), binding, containsBinding(), drop(), switchMode(), bindingKey(), readDraggedOutput()

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.05
Nodes (36): activate(), Files, PluginView, visit(), Mode, panelExample(), PluginType, isPythonBindings() (+28 more)

### Community 122 - "definitionFor"
Cohesion: 0.20
Nodes (10): hardwarePinCapability(), currentDefinition, triggerDevices, triggerEvents, attachedDevices, definitionFor(), interfaces, parentPinout (+2 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 124 - "loadMessages"
Cohesion: 0.25
Nodes (8): clearSearch(), confirmDelete(), handleMessage(), loadFolders(), loadMessages(), refreshMail(), selectFolder(), toggleUnreadFilter()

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
Nodes (11): array(), changeItem(), changeJson(), editorLanguage(), errors, fieldId, model, props (+3 more)

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "detail.vue"
Cohesion: 0.25
Nodes (7): definition, device, editing, route, sourcePanel, store, { t }

### Community 147 - "ancestors"
Cohesion: 0.18
Nodes (11): activeStepInputs(), ancestors(), collect(), containsInvalidBinding(), failedConditionPrerequisite, hasGapOnPath, invalidBindings, predecessors (+3 more)

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 157 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (12): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+4 more)

### Community 159 - "EmailClient"
Cohesion: 0.24
Nodes (3): EmailClient, _parse_folder_line(), _quote_mailbox()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

### Community 165 - "test_v2.py"
Cohesion: 0.11
Nodes (5): FixtureHTTP, DeviceSetupTests, LifespanTests, RecoveryTests, WebhookTests

### Community 166 - "FakeSMTP"
Cohesion: 0.11
Nodes (6): open_device(), resolve(), resolve_server_settings(), EmailClientPluginTests, FakeSMTP, RecordingContext

### Community 168 - "resetFor"
Cohesion: 0.25
Nodes (8): addFieldFromTree(), defaultsFromSchema(), initialOptions(), mappingType(), normaliseFields(), resetFor(), snapshot(), useWorkflowResponse()

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "email_client/plugin.py"
Cohesion: 0.15
Nodes (6): _format_ics_dt(), _parse_addresses(), _parse_ics_events(), _parse_vcard(), _unescape_dav_value(), _unfold_dav_lines()

### Community 173 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 174 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 177 - "board.py"
Cohesion: 0.21
Nodes (8): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model()

### Community 186 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 189 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 194 - "emit"
Cohesion: 0.40
Nodes (6): confirmDiscard(), emit, requestClose(), setBody(), testWorkflowRequest(), textInput()

### Community 197 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 199 - "save"
Cohesion: 0.50
Nodes (4): nextStep(), save(), testSource(), validateConfiguration()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1431 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `t()` connect `t` to `PluginFields.vue`, `SourceBuilder.vue`, `automations.vue`, `history.vue`, `hardware.vue`, `detail.vue`, `dependencies`, `WorkflowValue.vue`, `sampleOutput`, `ancestors`, `HardwareWiring.vue`, `default.vue`, `dropShownOutput`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `AiModelPicker.vue`, `t`, `diagnostics.vue`, `terminalPin`, `branchOptions`, `plugins.vue`, `JsTransformEditor.vue`, `CredentialPicker.vue`, `ProjectTransfer.vue`, `email_client/web/Panel.vue`, `settings.vue`, `invalidate`, `PluginActionRunner.vue`, `usesDataSourcesPage`, `CredentialSettings.vue`, `starter-projects.vue`, `request`, `JsonTree.vue`, `emit`, `HardwareDeviceControls.vue`, `save`, `FieldMapper.vue`, `run`, `WorkflowOutput.vue`, `login.vue`, `setup.vue`, `PluginPanel.vue`, `PluginCapabilityFields.vue`, `pages/index.vue`, `HttpRequestLayout.vue`, `ScriptFilesEditor.vue`, `[[chapter]].vue`, `JsonNode.vue`, `removeStep`, `bindingValue`, `ActivityFeed.vue`, `addDevice`, `bindingKey`, `loadMessages`, `pinMessage`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 126 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 126 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015873015873015872 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `vue` to `PluginFields.vue`, `index.ts`, `AppButton.vue`, `AppMenu.vue`, `AppModal.vue`, `dependencies`, `AppCodeEditor.vue`, `Panel.vue`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `AppTabs.vue`, `main.ts`, `AppDropzone.vue`, `AppSelect.vue`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._