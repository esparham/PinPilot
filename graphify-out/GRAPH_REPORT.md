# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 393 files · ~214,251 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3228 nodes · 6606 edges · 202 communities (138 shown, 64 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 419 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f6d5eade`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- os
- devDependencies
- with
- driver_runtime.py
- Package
- history.vue
- LCD1602
- hardware.vue
- useHardwareEditor
- dependencies
- PluginV2Tests
- Panel.vue
- credentials.py
- WorkflowValue.vue
- backend/auth.py
- refactor.test.mjs
- http_json/plugin.py
- pinpilot.ts
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- connect
- downloads/main.py
- WorkflowInputRow.vue
- JsCodeEditor.vue
- RoadmapTests
- PluginQuickControl.vue
- bindingValue
- db.py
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
- plugins.py
- projects.py
- JsTransformEditor.vue
- useSensorHistory
- WorkflowCanvas.vue
- service.py
- test_response_map.py
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- useSourcesWorkspace
- asyncio
- PluginActionRunner.vue
- useSourceBuilder
- v2.py
- useWorkflowHistory
- package.py
- supervisor.py
- PluginDetailsDialog.vue
- timed_triggers.py
- starter-projects.vue
- gpio_reference/plugin.py
- request.py
- JsonTree.vue
- workflow.ts
- devices.py
- guide.ts
- compilerOptions
- HardwarePinout.vue
- board.py
- FieldMapper.vue
- t
- setup.vue
- api/models.py
- ref
- AppCodeEditor.vue
- Workflows
- AppCheckbox.vue
- automation/models.py
- PluginPanel.vue
- base.py
- PluginCapabilityFields.vue
- rc522/plugin.py
- gpiozero_factory.py
- lifespan
- dev-backend.sh
- FakeIMAP
- panels.mjs
- CredentialSettings.vue
- MqttBridge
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
- execution.py
- usePluginCatalog.ts
- ActivityFeed.vue
- vue
- infrared_receiver/plugin.py
- AnalogInput
- RemoteButton
- sdk.py
- AppDataGrid.vue
- HardwareInterfaceTests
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
- Element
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
- email_client/plugin.py
- source_hooks
- useWorkflowGraph
- SharedI2cPins.vue
- interface_drivers.py
- WorkflowStepPicker.vue
- WorkflowWebhookDialog.vue
- MailActions
- WorkflowWorkspace.vue
- redact
- setup.js
- dav.py
- formatCode
- devices.ts
- CredentialPicker.vue
- PWMController
- DavActions
- AiSource
- test_hardware.py
- run.mjs
- ActivityLog
- list_activity
- FixtureHTTP
- check.mjs
- FakeSMTP
- detail.vue
- coerce_options
- PinPilotStaticFiles
- delete_device
- Step
- led_char_display/plugin.py
- EmailClientApiTests
- AppTabs.vue
- HistoryChart.vue
- diagnostics.vue

## God Nodes (most connected - your core abstractions)
1. `connect()` - 93 edges
2. `useWorkflowEditor()` - 88 edges
3. `statement()` - 85 edges
4. `t()` - 71 edges
5. `Workflows` - 50 edges
6. `HardwareManager` - 50 edges
7. `PluginV2Tests` - 46 edges
8. `LCD1602` - 35 edges
9. `vue` - 33 edges
10. `useHardwareEditor()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `timeLabel()` --calls--> `t()`  [INFERRED]
  frontend/app/components/ActivityFeed.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `changeJson()` --calls--> `t()`  [INFERRED]
  frontend/app/components/PluginFields.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/PluginActionRunner.vue
- `refresh()` --calls--> `t()`  [INFERRED]
  frontend/app/pages/diagnostics.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `loadModels()` --calls--> `t()`  [INFERRED]
  frontend/app/components/AiModelPicker.vue → backend/plugins/data_sources/email_client/web/Panel.vue

## Import Cycles
- None detected.

## Communities (202 total, 64 thin omitted)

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

### Community 2 - "os"
Cohesion: 0.15
Nodes (13): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+5 more)

### Community 3 - "devDependencies"
Cohesion: 0.15
Nodes (16): @codemirror/lang-html@^6.4.12, @codemirror/lang-json@^6.0.2, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, vite@^8.3.5, name (+8 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.08
Nodes (3): gpio_hooks(), manifest_spec(), factory_for()

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 10 - "useHardwareEditor"
Cohesion: 0.12
Nodes (28): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), definitionFor(), endpointsFor(), freeEndpoints() (+20 more)

### Community 11 - "dependencies"
Cohesion: 0.10
Nodes (20): dependencies, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-vue@^0.1.3, @codemirror/language@^6.13.1, @lezer/highlight@^1.2.5, nuxt@^4.0.0 (+12 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (53): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+45 more)

### Community 14 - "credentials.py"
Cohesion: 0.22
Nodes (5): create_credential(), CredentialInput, parse_credential(), save_credential(), update_credential()

### Community 15 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 16 - "backend/auth.py"
Cohesion: 0.13
Nodes (19): auth_session(), login(), logout(), set_session_cookie(), setup(), receive_webhook(), webhook_credentials(), webhook_token() (+11 more)

### Community 17 - "refactor.test.mjs"
Cohesion: 0.09
Nodes (5): hardwareEditorKey, workflowEditorKey, appRoot, Document, fixtures

### Community 18 - "http_json/plugin.py"
Cohesion: 0.13
Nodes (10): build_ports(), fields_from_options(), MappingError, port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview() (+2 more)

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
Cohesion: 0.08
Nodes (27): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+19 more)

### Community 23 - "connect"
Cohesion: 0.10
Nodes (18): select_board(), numeric(), _row(), logs(), runtimes(), set_setting(), stored_devices(), delete_credential() (+10 more)

### Community 24 - "downloads/main.py"
Cohesion: 0.09
Nodes (19): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+11 more)

### Community 25 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.08
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 27 - "RoadmapTests"
Cohesion: 0.22
Nodes (3): RoadmapTests, action(), present()

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "bindingValue"
Cohesion: 0.23
Nodes (12): drop(), applyBinding(), binding, containsBinding(), currentBindingLabel, drop(), isObject, sample (+4 more)

### Community 30 - "db.py"
Cohesion: 0.08
Nodes (10): main(), prompt_password(), run_admin(), encode(), filter_clause(), get_db_path(), DefaultStatePathTests, HealthTests (+2 more)

### Community 31 - "AppSelect.vue"
Cohesion: 0.11
Nodes (25): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+17 more)

### Community 32 - "index.ts"
Cohesion: 0.05
Nodes (7): open, range, applyTheme(), installedFonts, onPanelMessage(), receive(), PanelTheme

### Community 33 - "useWorkflowOutputs"
Cohesion: 0.23
Nodes (13): Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inspectionValue(), outputAt() (+5 more)

### Community 34 - "response_map.py"
Cohesion: 0.18
Nodes (12): _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field(), _reduce_values(), resolve_field(), run_js_transform() (+4 more)

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "diagnostics.vue"
Cohesion: 0.08
Nodes (24): { confirmation, finish }, route, remove(), { ask }, busy, download(), error, explain() (+16 more)

### Community 37 - "development.py"
Cohesion: 0.14
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+7 more)

### Community 38 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (12): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+4 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "plugins.py"
Cohesion: 0.11
Nodes (18): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), preview_package(), uninstall_plugin() (+10 more)

### Community 42 - "projects.py"
Cohesion: 0.12
Nodes (17): project_import(), project_preview(), validate_pin_use(), connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), get_device_definition() (+9 more)

### Community 43 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 44 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "service.py"
Cohesion: 0.10
Nodes (20): configured_outputs(), DiagnosticHandler, record_log(), action_output(), action_slot(), callback(), device_listing(), disconnect() (+12 more)

### Community 47 - "test_response_map.py"
Cohesion: 0.19
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.03
Nodes (55): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+47 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (17): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+9 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.06
Nodes (35): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, components, activationEvents, categories (+27 more)

### Community 53 - "asyncio"
Cohesion: 0.23
Nodes (8): claim_developer_gpio(), expire_gpio_claim(), owned_gpio_claim(), read_developer_gpio(), release_developer_gpio(), write_developer_gpio(), GpioWrite, get_board()

### Community 54 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 55 - "useSourceBuilder"
Cohesion: 0.10
Nodes (19): useSourceBuilder(), addFieldFromTree(), bodyText(), confirmDiscard(), defaultsFromSchema(), initialOptions(), mappingType(), nextStep() (+11 more)

### Community 56 - "v2.py"
Cohesion: 0.17
Nodes (18): action_inputs(), attribution(), _control_specs(), field_value(), fields(), _https_url(), merge_options(), _path() (+10 more)

### Community 58 - "package.py"
Cohesion: 0.18
Nodes (8): DevicePlugin, configuration_options(), _field_spec(), _field_specs(), _localized_text(), _named(), _pin_ui(), declarations()

### Community 59 - "supervisor.py"
Cohesion: 0.10
Nodes (9): resolve(), main(), access(), invoke(), notify(), respond(), send(), Context (+1 more)

### Community 60 - "PluginDetailsDialog.vue"
Cohesion: 0.11
Nodes (17): capabilities, current, definition, device, emit, instance, instanceId, instances (+9 more)

### Community 61 - "timed_triggers.py"
Cohesion: 0.16
Nodes (8): interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold(), valid_webhook_url(), numeric_ports(), ScheduleClockTests

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 63 - "gpio_reference/plugin.py"
Cohesion: 0.17
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 64 - "request.py"
Cohesion: 0.13
Nodes (13): encode_body(), request_with_inputs(), create_ai(), list_models(), local_base_url(), provider_request(), _json_option(), redact_response() (+5 more)

### Community 65 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 66 - "workflow.ts"
Cohesion: 0.12
Nodes (13): capabilityIcons, ComparisonRule, ConditionMode, OutputPath, Route, stepIcons, StepKind, StepPosition (+5 more)

### Community 67 - "devices.py"
Cohesion: 0.23
Nodes (16): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+8 more)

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
Cohesion: 0.15
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 72 - "FieldMapper.vue"
Cohesion: 0.12
Nodes (15): controls, emit, header, props, { t }, add(), duplicateNames, emit (+7 more)

### Community 73 - "t"
Cohesion: 0.14
Nodes (29): action(), availableTabs, clearSearch(), confirmDelete(), createContact(), handleMessage(), loadContacts(), loadEvents() (+21 more)

### Community 74 - "setup.vue"
Cohesion: 0.09
Nodes (19): usePinpilot(), appMark, busy, error, password, store, submit(), { t } (+11 more)

### Community 75 - "api/models.py"
Cohesion: 0.15
Nodes (14): AiModelsPayload, BoardSelection, BusTransaction, GpioClaim, HttpPreviewPayload, HttpResolvePayload, HttpTransformPayload, LoginPayload (+6 more)

### Community 76 - "ref"
Cohesion: 0.06
Nodes (18): { data: health }, { repositoryUrl, licenseText }, definition, props, status, { t }, hasActions, headingId (+10 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.12
Nodes (14): code, configuration, host, props, codemirror@^6.0.2, @codemirror/lang-javascript@^6.2.5, @codemirror/lang-python@^6.2.1, @codemirror/state@^6.7.6 (+6 more)

### Community 78 - "Workflows"
Cohesion: 0.11
Nodes (7): Workflows, deliver(), device_name_keys(), initialize_database(), WorkflowControlsTests, device_ids(), sample_burst()

### Community 79 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 80 - "automation/models.py"
Cohesion: 0.18
Nodes (9): Case, Draft, Publish, Rule, SaveDraft, StepPosition, TestRun, device_ids() (+1 more)

### Community 81 - "PluginPanel.vue"
Cohesion: 0.07
Nodes (30): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+22 more)

### Community 82 - "base.py"
Cohesion: 0.12
Nodes (18): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+10 more)

### Community 83 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "lifespan"
Cohesion: 0.15
Nodes (10): TimedTriggers, trigger_config(), flush_logs(), persist_logs(), get_setting(), lifespan(), schedule_loop(), telemetry_loop() (+2 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "FakeIMAP"
Cohesion: 0.12
Nodes (3): EmailClientPluginTests, FakeIMAP, RecordingContext

### Community 89 - "panels.mjs"
Cohesion: 0.15
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "HardwareManager"
Cohesion: 0.12
Nodes (4): HardwareManager, MotionSensorTests, on_event(), PinAllocationTests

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
Cohesion: 0.22
Nodes (3): Converter, open_device(), InterfaceSPI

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

### Community 108 - "execution.py"
Cohesion: 0.15
Nodes (25): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+17 more)

### Community 109 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 110 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 111 - "vue"
Cohesion: 0.08
Nodes (15): failedSource, dialog, open, element, [model, modifiers], props, value, element (+7 more)

### Community 112 - "infrared_receiver/plugin.py"
Cohesion: 0.12
Nodes (6): InfraredReceiver, open_device(), release_gpio_pins(), EdgeStream, InterfaceEncoder, InfraredReceiverTests

### Community 115 - "sdk.py"
Cohesion: 0.21
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 116 - "AppDataGrid.vue"
Cohesion: 0.24
Nodes (7): order, props, sorted, emit, TableColumn, TableRow, TableSort

### Community 117 - "HardwareInterfaceTests"
Cohesion: 0.05
Nodes (8): firmware_settings(), open_device(), Pico, open_device(), ShiftRegister, open_device(), RotaryPotentiometer, HardwareInterfaceTests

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

### Community 130 - "Element"
Cohesion: 0.20
Nodes (3): Element, mount(), renderer

### Community 133 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 137 - "detail.vue"
Cohesion: 0.18
Nodes (11): active, enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows, store (+3 more)

### Community 148 - "mpu6050/plugin.py"
Cohesion: 0.23
Nodes (3): MPU6050, open_device(), MPU6050Tests

### Community 154 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 155 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 160 - "source_hooks"
Cohesion: 0.16
Nodes (7): ResultViewer, DriverRuntime, handle(), open_device(), resolve(), source_hooks(), open_device()

### Community 161 - "useWorkflowGraph"
Cohesion: 0.22
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "interface_drivers.py"
Cohesion: 0.16
Nodes (5): read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput, open_gpio_interface()

### Community 166 - "MailActions"
Cohesion: 0.28
Nodes (3): MailActions, _extract_flags(), _parse_folder_line()

### Community 168 - "redact"
Cohesion: 0.27
Nodes (4): redact(), clean(), collect(), Instance

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "dav.py"
Cohesion: 0.14
Nodes (11): _decode_header_value(), _decode_payload(), _extract_uid(), _format_ics_dt(), _format_iso_date(), _parse_addresses(), _parse_ics_events(), _parse_vcard() (+3 more)

### Community 171 - "formatCode"
Cohesion: 0.29
Nodes (7): formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web, @babel/generator, @babel/parser

### Community 172 - "devices.ts"
Cohesion: 0.21
Nodes (17): recordingCount, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts(), publishedSourcePorts(), rgbHex() (+9 more)

### Community 173 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 176 - "AiSource"
Cohesion: 0.33
Nodes (3): AiSource, preview(), AiCredentialTests

### Community 177 - "test_hardware.py"
Cohesion: 0.11
Nodes (6): DHTSensor, open_device(), LGPIOLightSensor, DHTTests, LightSensorTests, RC522Tests

### Community 178 - "run.mjs"
Cohesion: 0.25
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, @vitejs/plugin-vue@^6.0.10, @vitejs/plugin-vue

### Community 182 - "list_activity"
Cohesion: 0.29
Nodes (3): health(), list_activity(), mqtt_status()

### Community 184 - "check.mjs"
Cohesion: 0.33
Nodes (3): browser, components, sdk

### Community 186 - "detail.vue"
Cohesion: 0.14
Nodes (13): sourceCount, hardware, sources, definition, device, editing, outputs, route (+5 more)

### Community 189 - "delete_device"
Cohesion: 0.40
Nodes (4): delete_device(), activate(), detach_device(), require_disconnected()

### Community 193 - "AppTabs.vue"
Cohesion: 0.33
Nodes (4): active, id, props, value

### Community 194 - "HistoryChart.vue"
Cohesion: 0.40
Nodes (4): chart, fitReadings, { locale }, props

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1328 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **64 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `PluginFields.vue`, `devDependencies`, `AppMenu.vue`, `dependencies`, `Panel.vue`, `refactor.test.mjs`, `AppDropzone.vue`, `AppSelect.vue`, `index.ts`, `useWorkflowGraph`, `useWorkflowOutputs`, `email_client/web/Panel.vue`, `useWorkflowHistory`, `AppTabs.vue`, `AppCodeEditor.vue`, `AppCheckbox.vue`, `AppButton.vue`, `AppModal.vue`, `AppDataGrid.vue`, `main.ts`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `PluginFields.vue`, `detail.vue`, `WorkflowValue.vue`, `HardwareWiring.vue`, `default.vue`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `bindingValue`, `WorkflowOutput.vue`, `diagnostics.vue`, `AiModelPicker.vue`, `formatCode`, `JsTransformEditor.vue`, `CredentialPicker.vue`, `email_client/web/Panel.vue`, `settings.vue`, `PluginActionRunner.vue`, `detail.vue`, `starter-projects.vue`, `JsonTree.vue`, `diagnostics.vue`, `FieldMapper.vue`, `setup.vue`, `ref`, `PluginPanel.vue`, `PluginCapabilityFields.vue`, `CredentialSettings.vue`, `HttpRequestLayout.vue`, `ScriptFilesEditor.vue`, `[[chapter]].vue`, `JsonNode.vue`, `ActivityFeed.vue`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 56 INFERRED edges - model-reasoned connections that need verification._
- **Should `os` be split into smaller, more focused modules?**
  _Cohesion score 0.14942528735632185 - nodes in this community are weakly interconnected._