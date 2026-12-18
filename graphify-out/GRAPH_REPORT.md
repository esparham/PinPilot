# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 303 files · ~206,962 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3351 nodes · 6667 edges · 199 communities (150 shown, 49 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 472 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `96d71393`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- automations.vue
- SourceBuilder.vue
- plugins/__init__.py
- RC522
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- HardwareInterfaceTests
- dependencies
- ScriptFilesEditor.vue
- Panel.vue
- test_v2.py
- WorkflowValue.vue
- backend/main.py
- usePinpilot.ts
- removeStep
- sampleOutput
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- test_hardware.py
- downloads/main.py
- response_map.py
- JsCodeEditor.vue
- board.py
- PluginQuickControl.vue
- t
- Pico
- AppSelect.vue
- index.ts
- workflows.py
- test_response_map.py
- ShiftRegister
- diagnostics.vue
- os
- workflow.ts
- preview.cjs
- plugins.vue
- v2.py
- projects.py
- JsTransformEditor.vue
- Any
- WorkflowCanvas.vue
- InterfaceSPI
- ProjectTransfer.vue
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- invalidate
- run_test
- PluginActionRunner.vue
- cli.py
- connect
- usesDataSourcesPage
- RoadmapTests
- CredentialSettings.vue
- PluginDetailsDialog.vue
- login
- starter-projects.vue
- frontend/package.json
- json
- JsonTree.vue
- Package
- ask
- guide.ts
- compilerOptions
- HardwarePinout.vue
- WorkflowOutput.vue
- FieldMapper.vue
- run
- login.vue
- exportedDevicePorts
- http_json/plugin.py
- AppCodeEditor.vue
- ref
- setup.vue
- DriverRuntime
- PluginPanel.vue
- post
- PluginCapabilityFields.vue
- rc522/plugin.py
- gpiozero_factory.py
- pages/index.vue
- dev-backend.sh
- interface_drivers.py
- panels.mjs
- AiSource
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- log_activity
- system_clock/plugin.py
- EditorFileTabs.vue
- .add_device
- led_char_display/plugin.py
- file_reader/plugin.py
- AppButton.vue
- connect
- timed_triggers.py
- [[chapter]].vue
- MqttBridge
- dht22/plugin.py
- AppModal.vue
- JsonNode.vue
- HttpRequestLayout.vue
- validate_pin_use
- ActivityFeed.vue
- vue
- .test_copy_keeps_runtime_kind_and_preserves_binary_assets
- AnalogInput
- RemoteButton
- addDevice
- AppDataGrid.vue
- base.py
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
- run.mjs
- useAppTheme.ts
- useGpioModeLabel
- AppMenu.vue
- detail.vue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- ancestors
- app.vue
- AppDropzone.vue
- HardwareManager
- auth.py
- stage
- deviceNameTaken
- EmailClient
- formatCode
- lifespan
- SharedI2cPins.vue
- Worker
- terminalPin
- FixtureHTTP
- FakeSMTP
- InterfaceOutput
- resetFor
- setup.js
- email_client/plugin.py
- PluginControls.vue
- build.mjs
- CredentialPicker.vue
- WorkflowInputRow.vue
- Context
- check.mjs
- development.py
- contributes
- value
- ._dav_request
- LEDDevice
- FakeIMAP
- migrate_http_reference
- ._list_notes
- useAppearancePreferences.ts
- scripts
- formatDate
- AppAccordion.vue
- AppRangeSlider.vue
- AppCheckbox.vue
- request
- emit
- safeHtml
- HardwareDeviceControls.vue
- save
- bodyText

## God Nodes (most connected - your core abstractions)
1. `t()` - 142 edges
2. `connect()` - 87 edges
3. `HardwareManager` - 52 edges
4. `Workflows` - 46 edges
5. `PluginV2Tests` - 45 edges
6. `LCD1602` - 35 edges
7. `EmailClient` - 30 edges
8. `HardwareInterfaceTests` - 29 edges
9. `initialize_database()` - 28 edges
10. `Package` - 25 edges

## Surprising Connections (you probably didn't know these)
- `timeLabel()` --calls--> `t()`  [INFERRED]
  frontend/app/components/ActivityFeed.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `loadModels()` --calls--> `t()`  [INFERRED]
  frontend/app/components/AiModelPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `controls` --calls--> `t()`  [INFERRED]
  frontend/app/components/BoardPinout.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `header` --calls--> `t()`  [INFERRED]
  frontend/app/components/BoardPinout.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `options` --calls--> `t()`  [INFERRED]
  frontend/app/components/CredentialPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue

## Import Cycles
- None detected.

## Communities (199 total, 49 thin omitted)

### Community 0 - "automations.vue"
Cohesion: 0.02
Nodes (120): addAt, { ask }, { branchLabel, branchOptions, stepLabel, runStatusLabel }, buildingConditionData, busy, canCapturePreviousSample, canEditPreviousSample, canUseWebhookSample (+112 more)

### Community 1 - "SourceBuilder.vue"
Cohesion: 0.03
Nodes (56): actionBinding(), actionPrompt, advanceHint, { ask }, bodyFormat, busy, canAdvance, canSave (+48 more)

### Community 2 - "plugins/__init__.py"
Cohesion: 0.20
Nodes (14): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), load_packages(), package_directory() (+6 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (8): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), open_gpio_interface()

### Community 7 - "history.vue"
Cohesion: 0.05
Nodes (42): { ask }, changing, chart, date(), deleteReadings(), emptyHistoryMessage, error, expandedSampleId (+34 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 9 - "hardware.vue"
Cohesion: 0.04
Nodes (50): activeTerminal, activeTerminalId, addingInterface, { ask }, busy, canSave, chosenDevice, componentTypeField (+42 more)

### Community 11 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-html@^6.4.12, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/language@^6.13.1, @lezer/highlight@^1.2.5 (+11 more)

### Community 12 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (51): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+43 more)

### Community 14 - "test_v2.py"
Cohesion: 0.10
Nodes (3): get_db_path(), logs(), runtimes()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.06
Nodes (41): hasRequestUrl, reviewRequestValue(), drop(), selected, add(), applyBinding(), availableName(), binding (+33 more)

### Community 16 - "backend/main.py"
Cohesion: 0.09
Nodes (20): revoke_session(), BoardSelection, claim_developer_gpio(), delete_device(), detach_device(), expire_gpio_claim(), GpioClaim, GpioWrite (+12 more)

### Community 17 - "usePinpilot.ts"
Cohesion: 0.08
Nodes (31): ActivityEntry, Board, configuredStatusText(), definitionFor(), Device, DeviceControl, DeviceDefinition, DeviceStatus (+23 more)

### Community 18 - "removeStep"
Cohesion: 0.21
Nodes (12): applyTrigger(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), removeCanvasStep(), removeStep(), review(), select() (+4 more)

### Community 19 - "sampleOutput"
Cohesion: 0.08
Nodes (33): allowShownOutputDrop(), bindingChoices, boundSample(), canDropShownOutput(), canTestStep, capability(), conditionMissingSources, conditionValueType (+25 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_hardware.py"
Cohesion: 0.13
Nodes (9): DeviceDirection, DeviceInterface, FieldType, option(), output(), PinRole, LGPIOLightSensor, LightSensorTests (+1 more)

### Community 24 - "downloads/main.py"
Cohesion: 0.09
Nodes (20): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+12 more)

### Community 25 - "response_map.py"
Cohesion: 0.13
Nodes (16): JavaScriptError, run_js_function(), preview(), _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name() (+8 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "board.py"
Cohesion: 0.23
Nodes (8): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model()

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "t"
Cohesion: 0.12
Nodes (35): t(), remove(), ask(), announce(), capture(), clearWorkflow(), comparisonOptions, conditionModes (+27 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.06
Nodes (7): value, value, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme

### Community 33 - "workflows.py"
Cohesion: 0.09
Nodes (30): topic_name(), numeric_ports(), validate_threshold(), ancestors(), walk(), Case, coerce_binding(), dump() (+22 more)

### Community 34 - "test_response_map.py"
Cohesion: 0.14
Nodes (20): configured_outputs(), coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main() (+12 more)

### Community 35 - "ShiftRegister"
Cohesion: 0.18
Nodes (4): open_device(), ShiftRegister, open_device(), RotaryPotentiometer

### Community 36 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

### Community 37 - "os"
Cohesion: 0.11
Nodes (16): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+8 more)

### Community 38 - "workflow.ts"
Cohesion: 0.05
Nodes (46): automaticLayout, addBranches, appendAfterSelected(), bindingLabel(), chooseAdd(), chooseAddOnBranch(), invalidMerges, label() (+38 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 40 - "plugins.vue"
Cohesion: 0.11
Nodes (16): activeCategory, activeOrigin, { ask }, busy, filteredPlugins, flash, groupedPlugins, installPlugin() (+8 more)

### Community 41 - "v2.py"
Cohesion: 0.12
Nodes (17): declarations(), action_inputs(), _control_specs(), extract_archive(), _field_spec(), _field_specs(), field_value(), fields() (+9 more)

### Community 42 - "projects.py"
Cohesion: 0.13
Nodes (16): get_device_definition(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), configuration_options(), public_options(), clean_configuration() (+8 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 44 - "Any"
Cohesion: 0.14
Nodes (21): button_callback(), checked_device_name(), create_device(), device_listing(), DeviceConfig, DeviceCreate, devices(), ensure_result_viewer() (+13 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "InterfaceSPI"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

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
Cohesion: 0.11
Nodes (21): @types/node, @types/vscode, typescript, @vscode/vsce, activationEvents, categories, description, devDependencies (+13 more)

### Community 52 - "invalidate"
Cohesion: 0.09
Nodes (24): addCase(), addField(), addRule(), changeBranch(), copySourceToWorkflow(), insertStep(), invalidate(), needsValue() (+16 more)

### Community 53 - "run_test"
Cohesion: 0.19
Nodes (7): run_test(), callback(), resolve(), Instance, redact(), clean(), collect()

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 55 - "cli.py"
Cohesion: 0.14
Nodes (7): create_first_admin(), main(), prompt_password(), run_admin(), main(), RecoveryTests, WebhookTests

### Community 56 - "connect"
Cohesion: 0.09
Nodes (13): device_name_keys(), initialize_database(), DeviceSetupTests, WorkflowControlsTests, sample_burst(), device_ids(), Draft, _public() (+5 more)

### Community 57 - "usesDataSourcesPage"
Cohesion: 0.11
Nodes (22): usesDataSourcesPage(), actionOptions, capabilities(), chosenTriggerSource, copyTriggerSource(), currentSource, deviceActions(), isSharedSource() (+14 more)

### Community 58 - "RoadmapTests"
Cohesion: 0.15
Nodes (7): disconnect(), schedule_loop(), telemetry_loop(), RoadmapTests, action(), present(), TimedTriggers

### Community 59 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 61 - "login"
Cohesion: 0.15
Nodes (12): web_setup_enabled(), auth_session(), develop_plugin(), login(), LoginPayload, PinPilotStaticFiles, receive_webhook(), set_session_cookie() (+4 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 63 - "frontend/package.json"
Cohesion: 0.15
Nodes (16): @codemirror/lang-css@^6.3.1, @nuxtjs/i18n@^10.7.0, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, @vitejs/plugin-vue@^6.0.10, name (+8 more)

### Community 64 - "json"
Cohesion: 0.14
Nodes (13): create_ai(), list_models(), local_base_url(), provider_request(), extract_paths(), _json_option(), redact_response(), request_options() (+5 more)

### Community 65 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 66 - "Package"
Cohesion: 0.17
Nodes (3): DeviceDefinition, DevicePlugin, Package

### Community 67 - "ask"
Cohesion: 0.29
Nodes (5): { confirmation, finish }, route, Confirmation, useAppConfirm(), finish()

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, esModuleInterop, lib, module, outDir, rootDir, skipLibCheck, sourceMap (+3 more)

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 71 - "WorkflowOutput.vue"
Cohesion: 0.12
Nodes (16): drag(), emit, entries, expanded, isObject, label, path, props (+8 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (10): add(), duplicateNames, emit, props, reduceOptions, remove(), sampleText(), { t } (+2 more)

### Community 73 - "run"
Cohesion: 0.22
Nodes (16): action(), createContact(), loadContacts(), loadEvents(), loadNotes(), openMessage(), removeContact(), removeCurrentNote() (+8 more)

### Community 74 - "login.vue"
Cohesion: 0.18
Nodes (11): usePinpilot(), isOlderState(), replaceDevices(), appMark, busy, error, password, store (+3 more)

### Community 75 - "exportedDevicePorts"
Cohesion: 0.40
Nodes (6): outputs, excludeUnusedWorkflowDevices(), exportedDevicePorts(), numericDevicePorts(), recordingCount, sensors

### Community 76 - "http_json/plugin.py"
Cohesion: 0.20
Nodes (5): create_http_json(), dynamic_outputs(), HttpJsonSource, port_definitions(), HttpSourceValidationTests

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

### Community 78 - "ref"
Cohesion: 0.12
Nodes (9): { data: health }, { repositoryUrl, licenseText }, controls, emit, header, props, { t }, emit (+1 more)

### Community 79 - "setup.vue"
Cohesion: 0.18
Nodes (10): appMark, busy, confirm, error, password, store, submit(), { t } (+2 more)

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.15
Nodes (18): font, codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit() (+10 more)

### Community 82 - "post"
Cohesion: 0.11
Nodes (21): scrub(), action_output(), action_slot(), ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output() (+13 more)

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "pages/index.vue"
Cohesion: 0.12
Nodes (16): active, controlActive(), standaloneSources(), sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs (+8 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "interface_drivers.py"
Cohesion: 0.08
Nodes (8): release_gpio_pins(), ButtonDevice, open_device(), InfraredReceiver, EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

### Community 89 - "panels.mjs"
Cohesion: 0.15
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AiSource"
Cohesion: 0.33
Nodes (3): AiSource, preview(), AiCredentialTests

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "log_activity"
Cohesion: 0.15
Nodes (12): DiagnosticHandler, record_log(), callback(), dispatch_event(), emit_activity(), enqueue_event(), deliver(), log_activity() (+4 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "AppButton.vue"
Cohesion: 0.13
Nodes (6): emit, page, generatedId, current, open, pressed

### Community 101 - "connect"
Cohesion: 0.14
Nodes (9): delete_credential(), list_credentials(), connect(), polling_interval(), Recording, SensorHistory, store_sample(), device_ids() (+1 more)

### Community 102 - "timed_triggers.py"
Cohesion: 0.23
Nodes (5): ScheduleClockTests, interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule()

### Community 103 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 105 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "JsonNode.vue"
Cohesion: 0.07
Nodes (25): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+17 more)

### Community 108 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 110 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 111 - "vue"
Cohesion: 0.10
Nodes (11): failedSource, dialog, open, active, id, props, value, descriptionId (+3 more)

### Community 112 - ".test_copy_keeps_runtime_kind_and_preserves_binary_assets"
Cohesion: 0.42
Nodes (4): copy_package(), DraftTest, validate(), DevelopmentTests

### Community 115 - "addDevice"
Cohesion: 0.17
Nodes (16): addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), i2cRoutes, occupiesGpio(), openCreate(), openEdit() (+8 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "base.py"
Cohesion: 0.15
Nodes (19): action(), ActionSpec, _Capability, event(), EventSpec, FieldChoice, FieldCondition, _FieldMetadata (+11 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.05
Nodes (36): isPythonBindings(), isPythonIdentifier(), PluginDraft, PluginDraftFile, pluginTemplate(), pythonBindings(), pythonBindingsFile, updatePythonBindings() (+28 more)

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

### Community 130 - "run.mjs"
Cohesion: 0.25
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "detail.vue"
Cohesion: 0.20
Nodes (9): publishedSourcePorts(), definition, device, editing, outputs, route, sourcePanel, store (+1 more)

### Community 147 - "ancestors"
Cohesion: 0.18
Nodes (11): activeStepInputs(), ancestors(), collect(), containsInvalidBinding(), failedConditionPrerequisite, hasGapOnPath, invalidBindings, predecessors (+3 more)

### Community 148 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "HardwareManager"
Cohesion: 0.19
Nodes (4): HardwareManager, EmailClientApiTests, MotionSensorTests, on_event()

### Community 156 - "auth.py"
Cohesion: 0.14
Nodes (14): create_session(), hash_password(), require_user(), secret_key(), session_user(), socket_is_authenticated(), verify_password(), cipher() (+6 more)

### Community 157 - "stage"
Cohesion: 0.48
Nodes (4): install(), prepare(), stage(), main()

### Community 158 - "deviceNameTaken"
Cohesion: 0.67
Nodes (3): duplicateName, deviceNameTaken(), duplicateName

### Community 159 - "EmailClient"
Cohesion: 0.24
Nodes (3): EmailClient, _parse_folder_line(), _quote_mailbox()

### Community 160 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 161 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 164 - "terminalPin"
Cohesion: 0.67
Nodes (3): interfacePinControls, selectInterfacePin(), terminalPin()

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

### Community 171 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 172 - "build.mjs"
Cohesion: 0.33
Nodes (3): esbuild, components, esbuild@^0.27.3

### Community 173 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 174 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 175 - "Context"
Cohesion: 0.28
Nodes (9): open_device(), Context, InfraredReceiverTests, main(), access(), invoke(), notify(), respond() (+1 more)

### Community 176 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 177 - "development.py"
Cohesion: 0.18
Nodes (11): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+3 more)

### Community 178 - "contributes"
Cohesion: 0.33
Nodes (6): contributes, commands, views, viewsContainers, pinpilot, activitybar

### Community 181 - "value"
Cohesion: 0.50
Nodes (4): outputStateLabel(), previewResult(), recent, value()

### Community 186 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 187 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

### Community 188 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, compile, package, test, vscode:prepublish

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
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1430 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `t()` connect `t` to `PluginFields.vue`, `SourceBuilder.vue`, `automations.vue`, `history.vue`, `hardware.vue`, `detail.vue`, `ScriptFilesEditor.vue`, `WorkflowValue.vue`, `removeStep`, `sampleOutput`, `app.vue`, `HardwareWiring.vue`, `default.vue`, `ancestors`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `formatCode`, `diagnostics.vue`, `terminalPin`, `workflow.ts`, `plugins.vue`, `JsTransformEditor.vue`, `CredentialPicker.vue`, `ProjectTransfer.vue`, `email_client/web/Panel.vue`, `settings.vue`, `invalidate`, `value`, `PluginActionRunner.vue`, `usesDataSourcesPage`, `CredentialSettings.vue`, `starter-projects.vue`, `request`, `JsonTree.vue`, `emit`, `HardwareDeviceControls.vue`, `save`, `FieldMapper.vue`, `run`, `WorkflowOutput.vue`, `login.vue`, `ref`, `setup.vue`, `PluginPanel.vue`, `PluginCapabilityFields.vue`, `pages/index.vue`, `[[chapter]].vue`, `JsonNode.vue`, `HttpRequestLayout.vue`, `ActivityFeed.vue`, `addDevice`, `loadMessages`, `pinMessage`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 127 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 127 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `automations.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.015748031496062992 - nodes in this community are weakly interconnected._
- **Why does `vue` connect `vue` to `PluginFields.vue`, `index.ts`, `AppButton.vue`, `AppMenu.vue`, `AppModal.vue`, `AppCodeEditor.vue`, `Panel.vue`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `main.ts`, `AppDropzone.vue`, `frontend/package.json`, `AppSelect.vue`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `HardwareManager` (e.g. with `DeviceDirection` and `InterfaceBinding`) actually correct?**
  _`HardwareManager` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `SourceBuilder.vue` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._