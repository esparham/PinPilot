# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 340 files · ~212,218 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3130 nodes · 6249 edges · 195 communities (139 shown, 56 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 438 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `92f85151`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- script_source/plugin.py
- devDependencies
- with
- driver_runtime.py
- PluginV2Tests
- history.vue
- LCD1602
- hardware.vue
- useHardwareEditor
- dependencies
- test_response_map.py
- Panel.vue
- auth.py
- WorkflowValue.vue
- Any
- refactor.test.mjs
- http_json/plugin.py
- pinpilot.ts
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- HardwareInterfaceTests
- downloads/main.py
- WorkflowInputRow.vue
- JsCodeEditor.vue
- on_event
- PluginQuickControl.vue
- bindingValue
- json
- AppSelect.vue
- index.ts
- useWorkflowOutputs
- response_map.py
- WorkflowOutput.vue
- diagnostics.vue
- development.py
- AiModelPicker.vue
- preview.cjs
- plugins.vue
- plugins/__init__.py
- projects.py
- JsTransformEditor.vue
- useSensorHistory
- WorkflowCanvas.vue
- test_v2.py
- ProjectTransfer.vue
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- useSourcesWorkspace
- backend/main.py
- PluginActionRunner.vue
- useSourceBuilder
- connect
- useWorkflowHistory
- RoadmapTests
- v2.py
- PluginDetailsDialog.vue
- workflows.py
- starter-projects.vue
- interface_drivers.py
- json
- JsonTree.vue
- workflow.ts
- create_device
- guide.ts
- compilerOptions
- HardwarePinout.vue
- board.py
- FieldMapper.vue
- t
- setup.vue
- run_test
- ref
- AppCodeEditor.vue
- _public
- AppCheckbox.vue
- DriverRuntime
- PluginPanel.vue
- base.py
- PluginCapabilityFields.vue
- rc522/plugin.py
- gpiozero_factory.py
- HardwareDeviceControls.vue
- dev-backend.sh
- ButtonDevice
- panels.mjs
- BoardPinout.vue
- ActivityLog
- cpu_temperature/plugin.py
- InterfaceLED
- HardwareManager
- system_clock/plugin.py
- EditorFileTabs.vue
- HttpRequestLayout.vue
- workflowEditor.ts
- file_reader/plugin.py
- AppButton.vue
- InterfaceSPI
- ScriptFilesEditor.vue
- [[chapter]].vue
- RC522
- PluginPackageUpload.vue
- AppModal.vue
- JsonNode.vue
- .validate
- usePluginCatalog.ts
- ActivityFeed.vue
- vue
- Context
- AnalogInput
- RemoteButton
- sdk.py
- AppDataGrid.vue
- EmailClientApiTests
- Message
- useAppAccent.ts
- main.ts
- HardwareDeviceDialog.vue
- WorkflowWebhookRequest.vue
- WorkflowEditorHeader.vue
- WorkflowList.vue
- scripts
- WorkflowRunHistory.vue
- PluginFields.vue
- dev-frontend.sh
- lifespan
- useAppTheme.ts
- useGpioModeLabel
- AppMenu.vue
- detail.vue
- build-deb.sh
- install.sh
- pi-dev.sh
- AppSwitch.vue
- WorkflowStepConfiguration.vue
- mpu6050/plugin.py
- AppDropzone.vue
- history.ts
- WorkflowStepDialog.vue
- WorkflowStepInputs.vue
- WorkflowStepOutput.vue
- EmailClient
- visit
- useWorkflowGraph
- SharedI2cPins.vue
- run.mjs
- WorkflowStepPicker.vue
- WorkflowWebhookDialog.vue
- FakeSMTP
- WorkflowWorkspace.vue
- cli.py
- setup.js
- email_client/plugin.py
- formatCode
- devices.ts
- CredentialPicker.vue
- PWMController
- check.mjs
- build.mjs
- test_hardware.py
- contributes
- scrub
- ._dav_request
- FixtureHTTP
- FakeIMAP
- Step
- ._list_notes
- scripts
- Response
- HttpJsonSource
- lifespan
- led_char_display/plugin.py
- InterfaceOutput
- AppTabs.vue
- HistoryChart.vue

## God Nodes (most connected - your core abstractions)
1. `useWorkflowEditor()` - 88 edges
2. `connect()` - 87 edges
3. `t()` - 71 edges
4. `HardwareManager` - 52 edges
5. `Workflows` - 46 edges
6. `PluginV2Tests` - 46 edges
7. `LCD1602` - 35 edges
8. `vue` - 33 edges
9. `HardwareInterfaceTests` - 31 edges
10. `useHardwareEditor()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `submit()` --calls--> `t()`  [INFERRED]
  frontend/app/pages/login.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `submit()` --calls--> `t()`  [INFERRED]
  frontend/app/pages/setup.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `timeLabel()` --calls--> `t()`  [INFERRED]
  frontend/app/components/ActivityFeed.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `changeJson()` --calls--> `t()`  [INFERRED]
  frontend/app/components/PluginFields.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/PluginActionRunner.vue

## Import Cycles
- None detected.

## Communities (195 total, 56 thin omitted)

### Community 0 - "useWorkflowEditor"
Cohesion: 0.05
Nodes (76): useWorkflowEditor(), addCase(), addField(), addRule(), allowShownOutputDrop(), announce(), appendAfterSelected(), applyTrigger() (+68 more)

### Community 1 - "sourceBuilder.ts"
Cohesion: 0.23
Nodes (11): emit, props, {
  requestClose, hasScriptEditor, isHttp, httpSteps, step, canAdvance,
  advanceHint, message, messageLevel, previewError, options, fieldByName,
  actionBinding, actionText, textInput, workflowOnly, setHttpCredential,
  savedRequestValue, bodyFormat, workflowBodyFormat, bodyText, setBody, name,
  duplicateName, canTest, previewLoading, testRequest, preview, dirty,
  canSave, busy, testWorkflowRequest, fields, mappedPaths, addFieldFromTree,
  livePorts, fieldErrors, transformPorts, transformPending, invalidTransformNames, publishedPorts,
  portPreview, publishedCount, reviewRequestValue, pinCount, pins, fixedPins,
  validPanel, hasSetupFields, schema, isAi, actionPrompt, runtimeStatus,
  otherActionFields, testSource, genericPreview, genericPorts, portType, declaredOutputs,
  previousStep, isLastStep, nextStep, nextLabel, configurationForm, save
}, Device, DeviceDefinition, SourceBuilderEvents, SourceBuilderProps, Binding (+3 more)

### Community 2 - "script_source/plugin.py"
Cohesion: 0.10
Nodes (16): get_db_path(), JavaScriptError, run_js_function(), node_executable(), run_node(), open_device(), preview(), resolve() (+8 more)

### Community 3 - "devDependencies"
Cohesion: 0.17
Nodes (11): devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, vite@^8.3.5, @vitejs/plugin-vue@^6.0.10, esbuild-wasm, tailwindcss (+3 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (8): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), open_gpio_interface()

### Community 6 - "PluginV2Tests"
Cohesion: 0.07
Nodes (11): DevicePlugin, declarations(), PluginV2Tests, _https_url(), _localized_text(), Package, _path(), _pin_ui() (+3 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 10 - "useHardwareEditor"
Cohesion: 0.12
Nodes (28): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), definitionFor(), endpointsFor(), freeEndpoints() (+20 more)

### Community 11 - "dependencies"
Cohesion: 0.10
Nodes (27): dependencies, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-html@^6.4.12, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/language@^6.13.1 (+19 more)

### Community 12 - "test_response_map.py"
Cohesion: 0.15
Nodes (19): coerce_option_value(), coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "auth.py"
Cohesion: 0.11
Nodes (17): create_session(), hash_password(), require_user(), revoke_session(), secret_key(), session_user(), socket_is_authenticated(), verify_password() (+9 more)

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "Any"
Cohesion: 0.09
Nodes (27): ai_models(), AiModelsPayload, bus_transaction(), BusTransaction, control_output(), DeviceAction, DeviceCommand, emit_activity() (+19 more)

### Community 17 - "refactor.test.mjs"
Cohesion: 0.07
Nodes (8): hardwareEditorKey, workflowEditorKey, appRoot, Document, Element, fixtures, mount(), renderer

### Community 18 - "http_json/plugin.py"
Cohesion: 0.18
Nodes (8): dynamic_outputs(), preview(), extract_paths(), build_ports(), fields_from_options(), MappingError, port_definitions(), run_js_transform()

### Community 19 - "pinpilot.ts"
Cohesion: 0.11
Nodes (18): ActivityEntry, Board, DeviceControl, DeviceStatus, FieldMapping, HardwareInterface, HardwarePinConnection, PinpilotState (+10 more)

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.09
Nodes (25): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+17 more)

### Community 23 - "HardwareInterfaceTests"
Cohesion: 0.06
Nodes (8): firmware_settings(), open_device(), Pico, open_device(), ShiftRegister, open_device(), RotaryPotentiometer, HardwareInterfaceTests

### Community 24 - "downloads/main.py"
Cohesion: 0.09
Nodes (19): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+11 more)

### Community 25 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "bindingValue"
Cohesion: 0.23
Nodes (12): drop(), applyBinding(), binding, containsBinding(), currentBindingLabel, drop(), isObject, sample (+4 more)

### Community 30 - "json"
Cohesion: 0.11
Nodes (7): migrate_http_reference(), retire_plugin_timers(), logs(), runtimes(), main(), encode(), filter_clause()

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.05
Nodes (8): open, range, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme, sendPanelMessage()

### Community 33 - "useWorkflowOutputs"
Cohesion: 0.23
Nodes (13): Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inspectionValue(), outputAt() (+5 more)

### Community 34 - "response_map.py"
Cohesion: 0.20
Nodes (10): select_json_path(), _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field(), _reduce_values(), resolve_field() (+2 more)

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.05
Nodes (41): { confirmation, finish }, route, { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing (+33 more)

### Community 37 - "development.py"
Cohesion: 0.14
Nodes (16): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+8 more)

### Community 38 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (12): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+4 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "plugins/__init__.py"
Cohesion: 0.17
Nodes (15): get_setting(), install_package(), list_plugins(), uninstall_plugin(), builtin_directories(), check_package(), configured_outputs(), load_packages() (+7 more)

### Community 42 - "projects.py"
Cohesion: 0.12
Nodes (22): device_name_keys(), device_listing(), project_import(), project_preview(), socket_connect(), get_device_definition(), connected_definition(), interface_order() (+14 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 44 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "test_v2.py"
Cohesion: 0.12
Nodes (3): initialize_database(), DeviceSetupTests, ScheduleClockTests

### Community 47 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.03
Nodes (55): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+47 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (17): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+9 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.11
Nodes (21): @types/node, @types/vscode, typescript, @vscode/vsce, activationEvents, categories, description, devDependencies (+13 more)

### Community 53 - "backend/main.py"
Cohesion: 0.09
Nodes (22): web_setup_enabled(), action_slot(), auth_session(), BoardSelection, claim_developer_gpio(), delete_device(), detach_device(), devices() (+14 more)

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 55 - "useSourceBuilder"
Cohesion: 0.10
Nodes (19): useSourceBuilder(), addFieldFromTree(), bodyText(), confirmDiscard(), defaultsFromSchema(), initialOptions(), mappingType(), nextStep() (+11 more)

### Community 56 - "connect"
Cohesion: 0.11
Nodes (6): WorkflowControlsTests, device_ids(), sample_burst(), Draft, Workflows, deliver()

### Community 58 - "RoadmapTests"
Cohesion: 0.22
Nodes (3): RoadmapTests, action(), present()

### Community 59 - "v2.py"
Cohesion: 0.15
Nodes (12): action_inputs(), _control_specs(), _field_spec(), _field_specs(), field_value(), fields(), install(), _named() (+4 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 61 - "workflows.py"
Cohesion: 0.17
Nodes (10): topic_name(), resolve(), numeric_ports(), interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold() (+2 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 63 - "interface_drivers.py"
Cohesion: 0.10
Nodes (6): LEDDevice, open_device(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

### Community 64 - "json"
Cohesion: 0.11
Nodes (14): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), _json_option(), redact_response() (+6 more)

### Community 65 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 66 - "workflow.ts"
Cohesion: 0.12
Nodes (13): capabilityIcons, ComparisonRule, ConditionMode, OutputPath, Route, stepIcons, StepKind, StepPosition (+5 more)

### Community 67 - "create_device"
Cohesion: 0.14
Nodes (20): button_callback(), callback(), checked_device_name(), create_device(), DeviceConfig, DeviceCreate, dispatch_event(), deliver() (+12 more)

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, lib, module, moduleResolution, outDir, resolveJsonModule, rootDir (+5 more)

### Community 70 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 71 - "board.py"
Cohesion: 0.18
Nodes (9): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+1 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (10): add(), duplicateNames, emit, props, reduceOptions, remove(), sampleText(), { t } (+2 more)

### Community 73 - "t"
Cohesion: 0.13
Nodes (31): action(), availableTabs, clearSearch(), confirmDelete(), createContact(), handleMessage(), loadContacts(), loadEvents() (+23 more)

### Community 74 - "setup.vue"
Cohesion: 0.09
Nodes (19): usePinpilot(), appMark, busy, error, password, store, submit(), { t } (+11 more)

### Community 75 - "run_test"
Cohesion: 0.17
Nodes (8): run_test(), callback(), resolve(), Instance, redact(), clean(), collect(), lookup()

### Community 76 - "ref"
Cohesion: 0.07
Nodes (14): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, props (+6 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

### Community 78 - "_public"
Cohesion: 0.23
Nodes (6): device_ids(), is_manual_trigger(), _public(), Publish, _row(), SaveDraft

### Community 79 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 80 - "DriverRuntime"
Cohesion: 0.36
Nodes (4): DriverRuntime, handle(), open_device(), read_driver()

### Community 81 - "PluginPanel.vue"
Cohesion: 0.07
Nodes (30): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+22 more)

### Community 82 - "base.py"
Cohesion: 0.11
Nodes (18): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), FieldChoice (+10 more)

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 89 - "panels.mjs"
Cohesion: 0.15
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "HardwareManager"
Cohesion: 0.14
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 97 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 98 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "AppButton.vue"
Cohesion: 0.12
Nodes (8): emit, element, element, page, generatedId, current, open, pressed

### Community 101 - "InterfaceSPI"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 102 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 103 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 105 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 106 - "AppModal.vue"
Cohesion: 0.20
Nodes (9): dismiss(), emit, open, blockedRoots, emit, handleKey(), modalStack, overlay (+1 more)

### Community 107 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 108 - ".validate"
Cohesion: 0.23
Nodes (8): ancestors(), walk(), graph(), iteration_owners(), map_values(), reference(), TestRun, check_manual_binding()

### Community 109 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 110 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 111 - "vue"
Cohesion: 0.08
Nodes (15): failedSource, dialog, open, element, [model, modifiers], props, value, element (+7 more)

### Community 112 - "Context"
Cohesion: 0.15
Nodes (11): release_gpio_pins(), InfraredReceiver, open_device(), Context, InfraredReceiverTests, main(), access(), invoke() (+3 more)

### Community 115 - "sdk.py"
Cohesion: 0.26
Nodes (9): EventSpec, _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, ResolveOverrides (+1 more)

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.05
Nodes (36): activate(), Files, PluginView, visit(), Mode, panelExample(), PluginType, isPythonBindings() (+28 more)

### Community 123 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 128 - "PluginFields.vue"
Cohesion: 0.17
Nodes (11): array(), changeItem(), changeJson(), editorLanguage(), errors, fieldId, model, props (+3 more)

### Community 130 - "lifespan"
Cohesion: 0.09
Nodes (12): connect(), disconnect(), schedule_loop(), telemetry_loop(), MqttBridge, polling_interval(), Recording, SensorHistory (+4 more)

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "detail.vue"
Cohesion: 0.09
Nodes (23): active, sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts (+15 more)

### Community 148 - "mpu6050/plugin.py"
Cohesion: 0.24
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 159 - "EmailClient"
Cohesion: 0.24
Nodes (3): EmailClient, _parse_folder_line(), _quote_mailbox()

### Community 160 - "visit"
Cohesion: 0.29
Nodes (10): dump(), recorded(), redact(), step_name(), validate_logic(), report_step(), run_merges(), visit() (+2 more)

### Community 161 - "useWorkflowGraph"
Cohesion: 0.22
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 166 - "FakeSMTP"
Cohesion: 0.11
Nodes (6): open_device(), resolve(), resolve_server_settings(), EmailClientPluginTests, FakeSMTP, RecordingContext

### Community 168 - "cli.py"
Cohesion: 0.21
Nodes (6): create_first_admin(), main(), prompt_password(), run_admin(), RecoveryTests, WebhookTests

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "email_client/plugin.py"
Cohesion: 0.15
Nodes (6): _format_ics_dt(), _parse_addresses(), _parse_ics_events(), _parse_vcard(), _unescape_dav_value(), _unfold_dav_lines()

### Community 171 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 172 - "devices.ts"
Cohesion: 0.18
Nodes (19): outputs, recordingCount, outputs, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts() (+11 more)

### Community 173 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 175 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 176 - "build.mjs"
Cohesion: 0.33
Nodes (3): esbuild, components, esbuild@^0.27.3

### Community 177 - "test_hardware.py"
Cohesion: 0.12
Nodes (6): LGPIOLightSensor, DHTSensor, open_device(), DHTTests, LightSensorTests, RC522Tests

### Community 178 - "contributes"
Cohesion: 0.33
Nodes (6): contributes, commands, views, viewsContainers, pinpilot, activitybar

### Community 181 - "scrub"
Cohesion: 0.20
Nodes (8): DiagnosticHandler, record_log(), scrub(), action_output(), copy_plugin(), develop_plugin(), invoke_workflow_action(), issue()

### Community 185 - "Step"
Cohesion: 0.24
Nodes (4): Case, Rule, Step, StepPosition

### Community 186 - "._list_notes"
Cohesion: 0.43
Nodes (5): _decode_header_value(), _decode_payload(), _extract_flags(), _extract_uid(), _format_iso_date()

### Community 187 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, compile, package, test, vscode:prepublish

### Community 188 - "Response"
Cohesion: 0.25
Nodes (5): logout(), PinPilotStaticFiles, receive_webhook(), webhook_credentials(), webhook_token()

### Community 189 - "HttpJsonSource"
Cohesion: 0.32
Nodes (3): create_http_json(), HttpJsonSource, HttpSourceValidationTests

### Community 190 - "lifespan"
Cohesion: 0.33
Nodes (4): flush_logs(), persist_logs(), lifespan(), LifespanTests

### Community 193 - "AppTabs.vue"
Cohesion: 0.33
Nodes (4): active, id, props, value

### Community 194 - "HistoryChart.vue"
Cohesion: 0.40
Nodes (4): chart, fitReadings, { locale }, props

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1275 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `AppMenu.vue`, `dependencies`, `Panel.vue`, `refactor.test.mjs`, `AppDropzone.vue`, `AppSelect.vue`, `index.ts`, `useWorkflowGraph`, `useWorkflowOutputs`, `email_client/web/Panel.vue`, `useWorkflowHistory`, `AppTabs.vue`, `AppCodeEditor.vue`, `AppCheckbox.vue`, `AppButton.vue`, `AppModal.vue`, `AppDataGrid.vue`, `main.ts`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `PluginFields.vue`, `detail.vue`, `WorkflowValue.vue`, `HardwareWiring.vue`, `default.vue`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `bindingValue`, `WorkflowOutput.vue`, `diagnostics.vue`, `AiModelPicker.vue`, `formatCode`, `JsTransformEditor.vue`, `CredentialPicker.vue`, `ProjectTransfer.vue`, `email_client/web/Panel.vue`, `settings.vue`, `PluginActionRunner.vue`, `starter-projects.vue`, `JsonTree.vue`, `FieldMapper.vue`, `setup.vue`, `PluginPanel.vue`, `PluginCapabilityFields.vue`, `HardwareDeviceControls.vue`, `BoardPinout.vue`, `HttpRequestLayout.vue`, `ScriptFilesEditor.vue`, `[[chapter]].vue`, `JsonNode.vue`, `ActivityFeed.vue`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 56 INFERRED edges - model-reasoned connections that need verification._
- **Should `script_source/plugin.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10365853658536585 - nodes in this community are weakly interconnected._