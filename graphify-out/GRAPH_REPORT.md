# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 420 files · ~227,688 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3466 nodes · 6945 edges · 213 communities (141 shown, 72 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 452 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5c9fce67`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- service.py
- http_json/web/Panel.vue
- with
- driver_runtime.py
- connect
- history.vue
- LCD1602
- hardware.vue
- json
- dependencies
- PluginV2Tests
- Panel.vue
- security/auth.py
- AppSelect.vue
- api/models.py
- response_map.py
- HttpJsonSource
- HardwareManager
- FileLoggerRuntime
- HardwareWiring.vue
- default.vue
- test_response_map.py
- result_viewer/web/Panel.vue
- WorkflowValue.vue
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- bindingValue
- process_runner.py
- AppButton.vue
- index.ts
- ai/web/Panel.vue
- test_email_client.py
- WorkflowOutput.vue
- ProjectTransfer.vue
- development.py
- workflows.py
- preview.cjs
- plugins.vue
- plugins.py
- projects.py
- PluginDetailsDialog.vue
- useHardwareEditor
- WorkflowCanvas.vue
- refactor.test.mjs
- useSourceBuilder
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- test.vue
- RoadmapTests
- JsTransformEditor.vue
- PluginActionRunner.vue
- v2.py
- package.py
- file_logger/web/Panel.vue
- HardwareInterfaceTests
- AppDataGrid.vue
- downloads/main.py
- starter-projects.vue
- RC522
- .add_package_instance
- PluginFields.vue
- workflow.ts
- pinpilot.ts
- guide.ts
- compilerOptions
- JsonNode.vue
- test_hardware.py
- t
- t
- setup.vue
- MailActions
- ref
- AppCodeEditor.vue
- AiModelPicker.vue
- HardwarePinout.vue
- ScriptFilesEditor.vue
- PluginPanel.vue
- base.py
- CredentialSettings.vue
- rc522/plugin.py
- gpiozero_factory.py
- ActivityFeed.vue
- dev-backend.sh
- redact
- panels.mjs
- AppDialog.vue
- useWorkflowOutputs
- cpu_temperature/plugin.py
- InterfaceLED
- AiSource
- system_clock/plugin.py
- AppMenu.vue
- ui-components.test.mjs
- DavActions
- file_reader/plugin.py
- Pico
- JsonTree.vue
- PluginCapabilityFields.vue
- [[chapter]].vue
- FakeSMTP
- interface_drivers.py
- AppModal.vue
- EditorFileTabs.vue
- AppDropzone.vue
- useSensorHistory
- cpu_temperature/web/Panel.vue
- AppTextarea.vue
- script_source/plugin.py
- AnalogInput
- RemoteButton
- file_reader/web/Panel.vue
- CredentialPicker.vue
- sdk.py
- Message
- HttpRequestLayout.vue
- useAppAccent.ts
- main.ts
- system_clock/web/Panel.vue
- WorkflowInputRow.vue
- AppCheckbox.vue
- MqttBridge
- scripts
- test_hardware.py
- Context
- dev-frontend.sh
- DriverRuntime
- useAppTheme.ts
- useGpioModeLabel
- credentials.py
- useWorkflowGraph
- build-deb.sh
- install.sh
- pi-dev.sh
- workflows.py
- useSourcesWorkspace
- PluginPackageUpload.vue
- BoardPinout.vue
- run.mjs
- ActivityLog
- useWorkflowHistory
- interface_drivers.py
- ShiftRegister
- email_client/plugin.py
- Element
- WorkflowWebhookRequest.vue
- SharedI2cPins.vue
- frontend/package.json
- AppSwitch.vue
- workflowEditor.ts
- ask
- HardwareDeviceDialog.vue
- WorkflowEditorHeader.vue
- setup.js
- re
- utils/formatCode.ts
- devices.ts
- WorkflowList.vue
- WorkflowRunHistory.vue
- WorkflowStepConfiguration.vue
- WorkflowStepDialog.vue
- app.vue
- WorkflowStepInputs.vue
- history.ts
- PWMController
- interface_drivers.py
- test_interfaces.py
- detail.vue
- WorkflowStepOutput.vue
- WorkflowStepPicker.vue
- PinPilotStaticFiles
- diagnostics.vue
- WorkflowWebhookDialog.vue
- WorkflowWorkspace.vue
- result_viewer/plugin.py
- HardwareDeviceControls.vue
- pico_interface/plugin.py
- coerce_options
- LEDDevice
- run_python.py
- led_char_display/plugin.py
- useAppearancePreferences.ts
- AppInput.vue
- AppToast.vue
- usePluginCatalog.ts
- EmailClientApiTests
- on_event

## God Nodes (most connected - your core abstractions)
1. `connect()` - 93 edges
2. `useWorkflowEditor()` - 88 edges
3. `statement()` - 85 edges
4. `t()` - 70 edges
5. `vue` - 53 edges
6. `HardwareManager` - 50 edges
7. `Workflows` - 50 edges
8. `PluginV2Tests` - 45 edges
9. `LCD1602` - 35 edges
10. `HardwareInterfaceTests` - 30 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginActionRunner.vue
- `refresh()` --calls--> `t()`  [INFERRED]
  frontend/app/pages/diagnostics.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `selectBoard()` --calls--> `t()`  [INFERRED]
  frontend/app/pages/settings.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `evaluate()` --calls--> `t()`  [INFERRED]
  frontend/app/components/application/JsTransformEditor.vue → backend/plugins/data_sources/email_client/web/Panel.vue
- `invoke()` --calls--> `t()`  [INFERRED]
  frontend/app/components/application/PluginActionRunner.vue → backend/plugins/data_sources/email_client/web/Panel.vue

## Import Cycles
- None detected.

## Communities (213 total, 72 thin omitted)

### Community 0 - "useWorkflowEditor"
Cohesion: 0.05
Nodes (76): useWorkflowEditor(), addCase(), addField(), addRule(), allowShownOutputDrop(), announce(), appendAfterSelected(), applyTrigger() (+68 more)

### Community 1 - "sourceBuilder.ts"
Cohesion: 0.21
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

### Community 2 - "service.py"
Cohesion: 0.07
Nodes (25): delete_device(), activate(), select_board(), TimedTriggers, trigger_config(), DiagnosticHandler, flush_logs(), logs() (+17 more)

### Community 3 - "http_json/web/Panel.vue"
Cohesion: 0.11
Nodes (20): available, busy, completed, disabled, error, formats, json(), locale (+12 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.07
Nodes (7): gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_device(), open_gpio_interface()

### Community 6 - "connect"
Cohesion: 0.07
Nodes (22): Draft, Publish, SaveDraft, numeric(), is_manual_trigger(), device_ids(), _public(), _row() (+14 more)

### Community 8 - "LCD1602"
Cohesion: 0.07
Nodes (8): _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device(), InterfaceI2C, MPU6050Tests

### Community 10 - "json"
Cohesion: 0.07
Nodes (12): main(), prompt_password(), run_admin(), encode(), filter_clause(), get_db_path(), migrate_http_reference(), retire_plugin_timers() (+4 more)

### Community 11 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/state@^6.7.6, nuxt@^4.0.0, @nuxtjs/i18n@^10.7.0 (+10 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (52): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+44 more)

### Community 14 - "security/auth.py"
Cohesion: 0.09
Nodes (24): auth_session(), login(), logout(), set_session_cookie(), setup(), claim_developer_gpio(), expire_gpio_claim(), owned_gpio_claim() (+16 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.11
Nodes (26): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+18 more)

### Community 16 - "api/models.py"
Cohesion: 0.09
Nodes (35): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+27 more)

### Community 17 - "response_map.py"
Cohesion: 0.14
Nodes (14): _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field(), _reduce_values(), resolve_field() (+6 more)

### Community 18 - "HttpJsonSource"
Cohesion: 0.15
Nodes (9): build_ports(), fields_from_options(), port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths() (+1 more)

### Community 19 - "HardwareManager"
Cohesion: 0.19
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 20 - "FileLoggerRuntime"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.07
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_response_map.py"
Cohesion: 0.18
Nodes (18): normalise_fields(), resolve_fields(), configured_outputs(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 24 - "result_viewer/web/Panel.vue"
Cohesion: 0.10
Nodes (20): available, busy, completed, disabled, error, json(), locale, mode (+12 more)

### Community 25 - "WorkflowValue.vue"
Cohesion: 0.09
Nodes (21): add(), availableName(), canBuild, depth, draftName, entries, entryField, fieldPath (+13 more)

### Community 26 - "JsCodeEditor.vue"
Cohesion: 0.09
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 28 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): action, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 29 - "bindingValue"
Cohesion: 0.23
Nodes (12): drop(), applyBinding(), binding, containsBinding(), currentBindingLabel, drop(), isObject, sample (+4 more)

### Community 30 - "process_runner.py"
Cohesion: 0.12
Nodes (8): drain_output(), main(), access(), invoke(), notify(), respond(), send(), main()

### Community 31 - "AppButton.vue"
Cohesion: 0.08
Nodes (15): element, element, path, paths, props, generatedId, panel, props (+7 more)

### Community 32 - "index.ts"
Cohesion: 0.07
Nodes (9): emit, open, range, element, applyTheme(), installedFonts, onPanelMessage(), receive() (+1 more)

### Community 33 - "ai/web/Panel.vue"
Cohesion: 0.11
Nodes (19): available, busy, completed, context, disabled, error, generate(), json() (+11 more)

### Community 34 - "test_email_client.py"
Cohesion: 0.12
Nodes (3): EmailClientPluginTests, FakeIMAP, RecordingContext

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (17): { ask }, busy, download(), error, explain(), mapping, message, pins (+9 more)

### Community 37 - "development.py"
Cohesion: 0.14
Nodes (15): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+7 more)

### Community 38 - "workflows.py"
Cohesion: 0.09
Nodes (29): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+21 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "plugins.py"
Cohesion: 0.11
Nodes (19): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), preview_package(), uninstall_plugin() (+11 more)

### Community 42 - "projects.py"
Cohesion: 0.12
Nodes (19): health(), list_activity(), mqtt_status(), project_import(), project_preview(), interface_order(), InterfaceBinding, resolve_binding() (+11 more)

### Community 43 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 44 - "useHardwareEditor"
Cohesion: 0.12
Nodes (28): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), definitionFor(), endpointsFor(), freeEndpoints() (+20 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.09
Nodes (5): hardwareEditorKey, workflowEditorKey, appRoot, Document, fixtures

### Community 47 - "useSourceBuilder"
Cohesion: 0.10
Nodes (19): useSourceBuilder(), addFieldFromTree(), bodyText(), confirmDiscard(), defaultsFromSchema(), initialOptions(), mappingType(), nextStep() (+11 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.03
Nodes (56): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+48 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (17): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+9 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.06
Nodes (36): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, components, indexURL, activationEvents (+28 more)

### Community 52 - "test.vue"
Cohesion: 0.08
Nodes (23): agreed, alert, { ask }, channels, code, columns, dialog, drawer (+15 more)

### Community 53 - "RoadmapTests"
Cohesion: 0.12
Nodes (12): callback(), emit_activity(), enqueue_event(), deliver(), log_activity(), publish_action(), record_published_reading(), report_worker_stop() (+4 more)

### Community 54 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 55 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 56 - "v2.py"
Cohesion: 0.11
Nodes (26): DeviceDefinition, action_inputs(), attribution(), configuration_options(), _control_specs(), _field_spec(), _field_specs(), field_value() (+18 more)

### Community 57 - "package.py"
Cohesion: 0.15
Nodes (3): DevicePlugin, Package, Worker

### Community 58 - "file_logger/web/Panel.vue"
Cohesion: 0.09
Nodes (22): available, busy, clear(), completed, confirming, disabled, error, level (+14 more)

### Community 60 - "AppDataGrid.vue"
Cohesion: 0.16
Nodes (11): cell(), columns, order, props, sorted, emit, props, resolvedColumns (+3 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.09
Nodes (19): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+11 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 65 - "PluginFields.vue"
Cohesion: 0.17
Nodes (11): array(), changeItem(), changeJson(), editorLanguage(), errors, fieldId, model, props (+3 more)

### Community 66 - "workflow.ts"
Cohesion: 0.12
Nodes (13): capabilityIcons, ComparisonRule, ConditionMode, OutputPath, Route, stepIcons, StepKind, StepPosition (+5 more)

### Community 67 - "pinpilot.ts"
Cohesion: 0.11
Nodes (18): ActivityEntry, Board, DeviceControl, DeviceStatus, FieldMapping, HardwareInterface, HardwarePinConnection, PinpilotState (+10 more)

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, lib, module, moduleResolution, outDir, resolveJsonModule, rootDir (+5 more)

### Community 70 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 71 - "test_hardware.py"
Cohesion: 0.15
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 72 - "t"
Cohesion: 0.21
Nodes (10): add(), duplicateNames, emit, props, reduceOptions, remove(), sampleText(), { t } (+2 more)

### Community 73 - "t"
Cohesion: 0.16
Nodes (27): action(), availableTabs, clearSearch(), confirmDelete(), createContact(), handleMessage(), loadContacts(), loadEvents() (+19 more)

### Community 74 - "setup.vue"
Cohesion: 0.09
Nodes (19): usePinpilot(), appMark, busy, error, password, store, submit(), { t } (+11 more)

### Community 75 - "MailActions"
Cohesion: 0.28
Nodes (3): MailActions, _extract_flags(), _parse_folder_line()

### Community 76 - "ref"
Cohesion: 0.06
Nodes (18): { data: health }, { repositoryUrl, licenseText }, chart, fitReadings, { locale }, props, hasActions, headingId (+10 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.10
Nodes (19): code, configuration, formatError, formatting, highlighting, host, props, codemirror@^6.0.2 (+11 more)

### Community 78 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (12): canLoad, choices, error, loaded, loading, loadModels(), matches, model (+4 more)

### Community 79 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 80 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 81 - "PluginPanel.vue"
Cohesion: 0.15
Nodes (18): font, codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit() (+10 more)

### Community 82 - "base.py"
Cohesion: 0.13
Nodes (16): action(), ActionSpec, _Capability, DeviceInterface, event(), EventSpec, FieldChoice, FieldCondition (+8 more)

### Community 83 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (8): counts, filter, filtered, { locale, t }, now, props, tick, timeLabel()

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "redact"
Cohesion: 0.27
Nodes (4): redact(), clean(), collect(), Instance

### Community 89 - "panels.mjs"
Cohesion: 0.16
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AppDialog.vue"
Cohesion: 0.24
Nodes (9): backdrop(), close(), dialog, emit, open, props, dismiss(), emit (+1 more)

### Community 91 - "useWorkflowOutputs"
Cohesion: 0.23
Nodes (13): Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inspectionValue(), outputAt() (+5 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "AiSource"
Cohesion: 0.11
Nodes (14): encode_body(), request_with_inputs(), AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request() (+6 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 97 - "ui-components.test.mjs"
Cohesion: 0.12
Nodes (12): browser, components, sdk, errors, open(), plugins, publicRoot, send() (+4 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 101 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 102 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t }, typeLabels (+1 more)

### Community 103 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 105 - "interface_drivers.py"
Cohesion: 0.08
Nodes (8): ButtonDevice, open_device(), InfraredReceiver, release_gpio_pins(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch

### Community 106 - "AppModal.vue"
Cohesion: 0.29
Nodes (6): blockedRoots, emit, handleKey(), modalStack, overlay, panel

### Community 107 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 108 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 109 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

### Community 110 - "cpu_temperature/web/Panel.vue"
Cohesion: 0.10
Nodes (18): available, busy, completed, disabled, error, formatted, locale, options (+10 more)

### Community 111 - "AppTextarea.vue"
Cohesion: 0.09
Nodes (14): id, open, failedSource, count, page, props, element, id (+6 more)

### Community 112 - "script_source/plugin.py"
Cohesion: 0.19
Nodes (13): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+5 more)

### Community 115 - "file_reader/web/Panel.vue"
Cohesion: 0.12
Nodes (15): available, busy, completed, disabled, error, locale, options, ports (+7 more)

### Community 116 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 117 - "sdk.py"
Cohesion: 0.29
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 119 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.05
Nodes (36): activate(), Files, PluginView, visit(), Mode, panelExample(), PluginType, isPythonBindings() (+28 more)

### Community 122 - "system_clock/web/Panel.vue"
Cohesion: 0.12
Nodes (15): available, busy, completed, disabled, error, locale, options, ports (+7 more)

### Community 123 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 124 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "test_hardware.py"
Cohesion: 0.09
Nodes (7): DHTSensor, open_device(), LGPIOLightSensor, DHTTests, LightSensorTests, RC522Tests, RotaryEncoderTests

### Community 128 - "Context"
Cohesion: 0.43
Nodes (3): open_device(), Context, InfraredReceiverTests

### Community 133 - "credentials.py"
Cohesion: 0.15
Nodes (8): cipher(), create_credential(), CredentialInput, list_credentials(), parse_credential(), resolve_credential(), save_credential(), update_credential()

### Community 137 - "useWorkflowGraph"
Cohesion: 0.22
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 146 - "workflows.py"
Cohesion: 0.19
Nodes (9): interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold(), valid_webhook_url(), topic_name(), numeric_ports() (+1 more)

### Community 148 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 150 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 154 - "run.mjs"
Cohesion: 0.20
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 160 - "Element"
Cohesion: 0.20
Nodes (3): Element, mount(), renderer

### Community 161 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "frontend/package.json"
Cohesion: 0.15
Nodes (16): @codemirror/autocomplete@^6.20.4, @codemirror/lang-html@^6.4.12, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, @vitejs/plugin-vue@^6.0.10, name (+8 more)

### Community 165 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

### Community 166 - "ask"
Cohesion: 0.20
Nodes (8): { confirmation, finish }, route, remove(), Confirmation, useAppConfirm(), ask(), finish(), remove()

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "re"
Cohesion: 0.14
Nodes (11): _decode_header_value(), _decode_payload(), _extract_uid(), _format_ics_dt(), _format_iso_date(), _parse_addresses(), _parse_ics_events(), _parse_vcard() (+3 more)

### Community 171 - "utils/formatCode.ts"
Cohesion: 0.13
Nodes (10): formatCode(), format(), FormatterWindow, formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web (+2 more)

### Community 172 - "devices.ts"
Cohesion: 0.19
Nodes (18): outputs, recordingCount, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts(), publishedSourcePorts() (+10 more)

### Community 177 - "app.vue"
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 183 - "interface_drivers.py"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 185 - "test_interfaces.py"
Cohesion: 0.27
Nodes (3): open_device(), open_device(), RotaryPotentiometer

### Community 186 - "detail.vue"
Cohesion: 0.08
Nodes (24): active, sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts (+16 more)

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

### Community 200 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 201 - "pico_interface/plugin.py"
Cohesion: 0.25
Nodes (3): firmware_settings(), open_device(), resolve()

### Community 207 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

### Community 208 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 209 - "AppToast.vue"
Cohesion: 0.50
Nodes (4): close(), emit, open, props

### Community 210 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1491 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **72 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `AppTextarea.vue` to `http_json/web/Panel.vue`, `useWorkflowGraph`, `dependencies`, `Panel.vue`, `AppSelect.vue`, `result_viewer/web/Panel.vue`, `useWorkflowHistory`, `AppButton.vue`, `index.ts`, `ai/web/Panel.vue`, `frontend/package.json`, `refactor.test.mjs`, `email_client/web/Panel.vue`, `file_logger/web/Panel.vue`, `AppDataGrid.vue`, `PluginFields.vue`, `AppCodeEditor.vue`, `AppInput.vue`, `AppToast.vue`, `AppDialog.vue`, `useWorkflowOutputs`, `AppMenu.vue`, `AppModal.vue`, `AppDropzone.vue`, `cpu_temperature/web/Panel.vue`, `file_reader/web/Panel.vue`, `main.ts`, `system_clock/web/Panel.vue`, `AppCheckbox.vue`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `HardwareWiring.vue`, `BoardPinout.vue`, `default.vue`, `WorkflowValue.vue`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `bindingValue`, `WorkflowOutput.vue`, `ProjectTransfer.vue`, `ask`, `utils/formatCode.ts`, `email_client/web/Panel.vue`, `app.vue`, `settings.vue`, `JsTransformEditor.vue`, `PluginActionRunner.vue`, `detail.vue`, `starter-projects.vue`, `PluginFields.vue`, `diagnostics.vue`, `JsonNode.vue`, `t`, `HardwareDeviceControls.vue`, `setup.vue`, `AiModelPicker.vue`, `ScriptFilesEditor.vue`, `CredentialSettings.vue`, `ActivityFeed.vue`, `JsonTree.vue`, `PluginCapabilityFields.vue`, `[[chapter]].vue`, `CredentialPicker.vue`, `HttpRequestLayout.vue`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 55 INFERRED edges - model-reasoned connections that need verification._
- **Should `service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06509803921568627 - nodes in this community are weakly interconnected._