# Graph Report - PinPilot  (2026-12-21)

## Corpus Check
- 551 files · ~257,863 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3806 nodes · 7644 edges · 235 communities (162 shown, 73 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 416 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5774a627`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- plugins.py
- supervisor.py
- with
- driver_runtime.py
- script_source/plugin.py
- history.vue
- LCD1602
- hardware.vue
- PinPilotStaticFiles
- dependencies
- PluginV2Tests
- Panel.vue
- json
- AppSelect.vue
- service.py
- TelegramBot
- response_map.py
- HardwareInterfaceTests
- FileLoggerRuntime
- sdk.py
- default.vue
- test_response_map.py
- file_logger/web/Panel.vue
- http_json/web/Panel.vue
- result_viewer/web/Panel.vue
- FixtureHTTP
- WorkflowValue.vue
- WorkflowInputRow.vue
- request.py
- pico_interface/plugin.py
- index.ts
- JsCodeEditor.vue
- test_email_client.py
- WorkflowOutput.vue
- PluginQuickControl.vue
- HardwareManager
- PluginPanel.vue
- preview.cjs
- plugins.vue
- http_json/plugin.py
- HardwarePinout.vue
- system_clock/web/Panel.vue
- HardwareWiring.vue
- WorkflowCanvas.vue
- refactor.test.mjs
- useSourceBuilder
- email_client/web/Panel.vue
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- cpu_temperature/web/Panel.vue
- RoadmapTests
- PluginPanel.vue
- source-panels.test.mjs
- workflows.py
- json
- PluginDetailsDialog.vue
- useHardwareEditor
- Pico
- downloads/main.py
- starter-projects.vue
- JsTransformEditor.vue
- pages/index.vue
- PluginActionRunner.vue
- workflow.ts
- pinpilot.ts
- guide.ts
- compilerOptions
- PluginView
- credentials.py
- EdgeStream
- t
- setup.vue
- MailActions
- ref
- AppCodeEditor.vue
- ai/web/Panel.vue
- telegram_bot/web/Panel.vue
- AppDataGrid.vue
- PluginFields.vue
- base.py
- ai/plugin.py
- rc522/plugin.py
- gpiozero_factory.py
- JsonNode.vue
- dev-backend.sh
- run_test
- panels.mjs
- AiModelPicker.vue
- useWorkflowOutputs
- cpu_temperature/plugin.py
- InterfaceLED
- package.py
- system_clock/plugin.py
- hardware.py
- RC522
- DavActions
- file_reader/plugin.py
- test_hardware.py
- ScriptFilesEditor.vue
- extension.ts
- [[chapter]].vue
- ActivityFeed.vue
- v2.py
- AppDialog.vue
- connect
- package.py
- FieldMapper.vue
- definitionFor
- file_reader/web/Panel.vue
- JsonTree.vue
- AnalogInput
- RemoteButton
- bluetooth_le/web/Panel.vue
- PluginCapabilityFields.vue
- AppButton.vue
- Message
- FakeSMTP
- useAppAccent.ts
- main.ts
- AppModal.vue
- EditorFileTabs.vue
- AppDropzone.vue
- devices.py
- scripts
- useWorkflowGraph
- serial_usb/web/Panel.vue
- dev-frontend.sh
- DriverRuntime
- useAppTheme.ts
- useGpioModeLabel
- refreshMail
- PWMController
- build-deb.sh
- install.sh
- pi-dev.sh
- redact
- test_interfaces.py
- CredentialPicker.vue
- HttpRequestLayout.vue
- gpiozero
- ActivityLog
- useWorkflowHistory
- uln2003_interface/plugin.py
- ref_node_assert
- email_client/plugin.py
- Element
- BluetoothLE
- SharedI2cPins.vue
- devDependencies
- assign
- workflowEditor.ts
- ProjectTransfer.vue
- useSensorHistory
- led_char_display/plugin.py
- setup.js
- re
- utils/formatCode.ts
- devices.ts
- system_monitor/plugin.py
- network_monitor/plugin.py
- PluginPackageUpload.vue
- SerialUSB
- TwoFactorSettings.vue
- MonitorSourcesTests
- history.ts
- AppMenu.vue
- useHomeFavorites
- detail.vue
- gpio_reference/plugin.py
- WorkflowWebhookRequest.vue
- L293D
- process_runner.py
- ShiftRegister
- diagnostics.vue
- DeviceFavoriteButton.vue
- AppSwitch.vue
- safeHtml
- HardwareDeviceDialog.vue
- WorkflowEditorHeader.vue
- WorkflowList.vue
- WorkflowRunHistory.vue
- WorkflowStepConfiguration.vue
- WorkflowStepDialog.vue
- WorkflowStepInputs.vue
- saveCurrentNote
- WorkflowStepOutput.vue
- WorkflowStepPicker.vue
- WorkflowWebhookDialog.vue
- WorkflowWorkspace.vue
- file_reader/web/Panel.vue
- BoardPinout.vue
- formatDate
- AppInput.vue
- run
- AppCheckbox.vue
- system_monitor/web/Panel.vue
- PluginControls.vue
- LifespanTests
- .enroll
- contributes
- pluginPanelBuild.ts
- run_python.py
- build.mjs
- dht22/plugin.py
- Worker
- useWorkflowLabels
- useSourcesWorkspace
- coerce_options
- usePluginCatalog.ts
- HealthTests
- test_hardware.py

## God Nodes (most connected - your core abstractions)
1. `connect()` - 98 edges
2. `statement()` - 93 edges
3. `useWorkflowEditor()` - 88 edges
4. `vue` - 65 edges
5. `HardwareManager` - 50 edges
6. `Workflows` - 50 edges
7. `PluginV2Tests` - 46 edges
8. `LCD1602` - 35 edges
9. `initialize_database()` - 33 edges
10. `useSourceBuilder()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginActionRunner.vue
- `comparisonOptions()` --calls--> `label`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginQuickControl.vue
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/file_logger/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/http_json/web/Panel.vue → frontend/app/plugin-ui/index.ts

## Import Cycles
- None detected.

## Communities (235 total, 73 thin omitted)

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

### Community 2 - "plugins.py"
Cohesion: 0.10
Nodes (19): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), preview_package(), uninstall_plugin() (+11 more)

### Community 3 - "supervisor.py"
Cohesion: 0.16
Nodes (11): InfraredReceiver, open_device(), release_gpio_pins(), main(), access(), invoke(), notify(), respond() (+3 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (7): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_gpio_interface()

### Community 6 - "script_source/plugin.py"
Cohesion: 0.23
Nodes (11): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+3 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 11 - "dependencies"
Cohesion: 0.10
Nodes (27): dependencies, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-html@^6.4.12, @codemirror/lang-json@^6.0.2, @codemirror/lang-python@^6.2.1, @codemirror/lang-vue@^0.1.3 (+19 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (53): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+45 more)

### Community 14 - "json"
Cohesion: 0.08
Nodes (35): auth_session(), login(), logout(), manage_two_factor(), set_session_cookie(), setup(), claim_developer_gpio(), expire_gpio_claim() (+27 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.11
Nodes (26): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+18 more)

### Community 16 - "service.py"
Cohesion: 0.07
Nodes (31): delete_device(), activate(), DiagnosticHandler, flush_logs(), logs(), persist_logs(), record_log(), runtimes() (+23 more)

### Community 17 - "TelegramBot"
Cohesion: 0.12
Nodes (7): _format_sender(), open_device(), _parse_allowed_chat_ids(), resolve(), TelegramBot, RecordingContext, TelegramBotTests

### Community 18 - "response_map.py"
Cohesion: 0.15
Nodes (13): _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field(), _reduce_values(), resolve_field() (+5 more)

### Community 20 - "FileLoggerRuntime"
Cohesion: 0.11
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "sdk.py"
Cohesion: 0.20
Nodes (8): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, ResolveOverrides, SPIClaim

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_response_map.py"
Cohesion: 0.22
Nodes (17): normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports(), test_configured_outputs() (+9 more)

### Community 24 - "file_logger/web/Panel.vue"
Cohesion: 0.09
Nodes (21): available, busy, clear(), completed, confirming, disabled, error, level (+13 more)

### Community 25 - "http_json/web/Panel.vue"
Cohesion: 0.09
Nodes (19): available, busy, completed, disabled, error, formats, json(), { locale, t } (+11 more)

### Community 26 - "result_viewer/web/Panel.vue"
Cohesion: 0.09
Nodes (19): available, busy, completed, disabled, error, json(), { locale, t }, mode (+11 more)

### Community 28 - "WorkflowValue.vue"
Cohesion: 0.08
Nodes (33): drop(), add(), applyBinding(), availableName(), binding, canBuild, containsBinding(), currentBindingLabel (+25 more)

### Community 29 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 30 - "request.py"
Cohesion: 0.19
Nodes (8): encode_body(), request_with_inputs(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value()

### Community 31 - "pico_interface/plugin.py"
Cohesion: 0.25
Nodes (3): firmware_settings(), open_device(), resolve()

### Community 32 - "index.ts"
Cohesion: 0.06
Nodes (15): emit, open, path, paths, props, range, element, applyTheme() (+7 more)

### Community 33 - "JsCodeEditor.vue"
Cohesion: 0.09
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 34 - "test_email_client.py"
Cohesion: 0.12
Nodes (3): EmailClientPluginTests, FakeIMAP, RecordingContext

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "PluginQuickControl.vue"
Cohesion: 0.11
Nodes (21): active, busy, error, execute(), fields, hold(), holdQueue, inputs (+13 more)

### Community 37 - "HardwareManager"
Cohesion: 0.11
Nodes (6): validate_pin_use(), HardwareManager, EmailClientApiTests, MotionSensorTests, on_event(), PinAllocationTests

### Community 38 - "PluginPanel.vue"
Cohesion: 0.17
Nodes (16): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+8 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "http_json/plugin.py"
Cohesion: 0.16
Nodes (8): build_ports(), fields_from_options(), port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview(), extract_paths()

### Community 42 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 43 - "system_clock/web/Panel.vue"
Cohesion: 0.12
Nodes (13): available, busy, completed, disabled, error, { locale, t }, options, ports (+5 more)

### Community 44 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (24): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+16 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.08
Nodes (25): boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag(), keyboardZoom() (+17 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.06
Nodes (9): docs, kind, props, hardwareEditorKey, workflowEditorKey, appRoot, Document, fixtures (+1 more)

### Community 47 - "useSourceBuilder"
Cohesion: 0.10
Nodes (19): useSourceBuilder(), addFieldFromTree(), bodyText(), confirmDiscard(), defaultsFromSchema(), initialOptions(), mappingType(), nextStep() (+11 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.03
Nodes (51): account, activeFolder, activeNoteUid, activeTab, available, availableTabs, bodyMode, busy (+43 more)

### Community 49 - "settings.vue"
Cohesion: 0.11
Nodes (16): accent, accents, activeTab, appearance, appearanceFields, boardModelOptions, gpioMode, { gpioModeLabel } (+8 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.08
Nodes (28): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, activationEvents, categories, description (+20 more)

### Community 52 - "cpu_temperature/web/Panel.vue"
Cohesion: 0.12
Nodes (15): available, busy, completed, disabled, error, formatted, { locale, t }, options (+7 more)

### Community 53 - "RoadmapTests"
Cohesion: 0.15
Nodes (5): ServiceCliTests, invoke(), RoadmapTests, action(), present()

### Community 54 - "PluginPanel.vue"
Cohesion: 0.11
Nodes (15): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+7 more)

### Community 55 - "source-panels.test.mjs"
Cohesion: 0.12
Nodes (14): invoke(), submit(), submit(), apiErrorMessage(), errorHelpKind(), errors, open(), plugins (+6 more)

### Community 56 - "workflows.py"
Cohesion: 0.05
Nodes (45): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+37 more)

### Community 57 - "json"
Cohesion: 0.06
Nodes (12): api_request(), main(), positive_timeout(), run_service(), main(), initialize_database(), migrate_http_reference(), retire_plugin_timers() (+4 more)

### Community 58 - "PluginDetailsDialog.vue"
Cohesion: 0.11
Nodes (17): capabilities, current, definition, device, emit, instance, instanceId, instances (+9 more)

### Community 59 - "useHardwareEditor"
Cohesion: 0.17
Nodes (21): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), gpioSignalLabel(), occupiesGpio(), openCreate() (+13 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.09
Nodes (21): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve() (+13 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 64 - "pages/index.vue"
Cohesion: 0.08
Nodes (25): activeWorkflows, deviceLink(), deviceProblems, devices, enabled, { favoriteIds, saveFavorites }, favorites, { gpioModeLabel } (+17 more)

### Community 65 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 66 - "workflow.ts"
Cohesion: 0.11
Nodes (13): capabilityIcons, ComparisonRule, ConditionMode, OutputPath, Route, stepIcons, StepKind, StepPosition (+5 more)

### Community 67 - "pinpilot.ts"
Cohesion: 0.10
Nodes (19): ActivityEntry, Board, DeviceControl, DeviceStatus, FieldMapping, HardwareInterface, HardwarePinConnection, PinpilotState (+11 more)

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, lib, module, moduleResolution, outDir, resolveJsonModule, rootDir (+5 more)

### Community 70 - "PluginView"
Cohesion: 0.23
Nodes (3): activate(), PluginView, visit()

### Community 71 - "credentials.py"
Cohesion: 0.22
Nodes (7): cipher(), create_credential(), CredentialInput, parse_credential(), resolve_credential(), save_credential(), update_credential()

### Community 73 - "t"
Cohesion: 0.19
Nodes (19): action(), clearSearch(), confirmDelete(), createContact(), loadContacts(), loadEvents(), loadMessages(), loadNotes() (+11 more)

### Community 74 - "setup.vue"
Cohesion: 0.08
Nodes (20): usePinpilot(), appMark, busy, code, codeInput, error, password, store (+12 more)

### Community 75 - "MailActions"
Cohesion: 0.28
Nodes (3): MailActions, _extract_flags(), _parse_folder_line()

### Community 76 - "ref"
Cohesion: 0.07
Nodes (13): { data: health }, { repositoryUrl, licenseText }, chart, fitReadings, { locale }, props, props, { search: pluginSearch, matches: matchingSources } (+5 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.11
Nodes (17): code, configuration, formatError, formatting, highlighting, host, props, codemirror@^6.0.2 (+9 more)

### Community 78 - "ai/web/Panel.vue"
Cohesion: 0.10
Nodes (18): available, busy, completed, context, disabled, error, generate(), json() (+10 more)

### Community 79 - "telegram_bot/web/Panel.vue"
Cohesion: 0.05
Nodes (40): advanced, bot, callbackId, callbackText, canSend, caption, chatAction, chatActions (+32 more)

### Community 80 - "AppDataGrid.vue"
Cohesion: 0.16
Nodes (11): cell(), columns, order, props, sorted, emit, props, resolvedColumns (+3 more)

### Community 81 - "PluginFields.vue"
Cohesion: 0.17
Nodes (10): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+2 more)

### Community 82 - "base.py"
Cohesion: 0.11
Nodes (18): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+10 more)

### Community 83 - "ai/plugin.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "run_test"
Cohesion: 0.12
Nodes (20): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+12 more)

### Community 89 - "panels.mjs"
Cohesion: 0.16
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (11): canLoad, choices, error, loaded, loading, matches, model, models (+3 more)

### Community 91 - "useWorkflowOutputs"
Cohesion: 0.23
Nodes (15): Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inputSourceLabel(), inspectionValue() (+7 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "package.py"
Cohesion: 0.17
Nodes (5): DevicePlugin, _field_specs(), _named(), Package, PluginTextTests

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "hardware.py"
Cohesion: 0.08
Nodes (25): _cpu_times(), health(), list_activity(), mqtt_status(), project_import(), project_preview(), select_board(), system_overview() (+17 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "test_hardware.py"
Cohesion: 0.16
Nodes (10): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+2 more)

### Community 101 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 102 - "extension.ts"
Cohesion: 0.17
Nodes (12): Files, Mode, panelExample(), PluginType, isPythonBindings(), isPythonIdentifier(), PluginDraft, pluginTemplate() (+4 more)

### Community 103 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 104 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 105 - "v2.py"
Cohesion: 0.20
Nodes (13): attribution(), _field_spec(), field_value(), _https_url(), merge_options(), _path(), public_options(), _public_value() (+5 more)

### Community 106 - "AppDialog.vue"
Cohesion: 0.24
Nodes (9): backdrop(), close(), dialog, emit, open, props, dismiss(), emit (+1 more)

### Community 107 - "connect"
Cohesion: 0.07
Nodes (20): two_factor_status(), numeric(), TimedTriggers, trigger_config(), validate_threshold(), run_admin(), MqttBridge, set_setting() (+12 more)

### Community 108 - "package.py"
Cohesion: 0.18
Nodes (12): configuration_options(), _control_specs(), _localized_text(), _pin_ui(), _status_output(), _status_spec(), declarations(), records() (+4 more)

### Community 109 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 110 - "definitionFor"
Cohesion: 0.17
Nodes (12): definition, props, status, { t, locale }, tree, action, definitionFor(), endpointsFor() (+4 more)

### Community 111 - "file_reader/web/Panel.vue"
Cohesion: 0.06
Nodes (22): checkedAt, latency, panel, target, command, manualResult, output, panel (+14 more)

### Community 112 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 115 - "bluetooth_le/web/Panel.vue"
Cohesion: 0.10
Nodes (15): canAccess, characteristic, data, deviceConfigured, devices, foundDevices, foundServices, latest (+7 more)

### Community 116 - "PluginCapabilityFields.vue"
Cohesion: 0.18
Nodes (12): CapabilityField, CapabilityValue, describeType(), fields, formatValue(), props, rows, { t, locale } (+4 more)

### Community 117 - "AppButton.vue"
Cohesion: 0.07
Nodes (19): element, element, count, page, props, generatedId, panel, props (+11 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.12
Nodes (17): generatedPanel(), fields(), api, componentSelect, files, initialize(), localizedDevice(), render() (+9 more)

### Community 122 - "AppModal.vue"
Cohesion: 0.29
Nodes (6): blockedRoots, emit, handleKey(), modalStack, overlay, panel

### Community 123 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, filename, finishRename(), props, renaming, selected

### Community 124 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 125 - "devices.py"
Cohesion: 0.10
Nodes (31): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+23 more)

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "useWorkflowGraph"
Cohesion: 0.24
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 128 - "serial_usb/web/Panel.vue"
Cohesion: 0.10
Nodes (15): canWrite, data, discovered, encoding, ending, endings, formats, maxBytes (+7 more)

### Community 130 - "DriverRuntime"
Cohesion: 0.23
Nodes (4): DriverRuntime, handle(), open_device(), ErrorReportingTests

### Community 133 - "refreshMail"
Cohesion: 0.67
Nodes (3): handleMessage(), loadFolders(), refreshMail()

### Community 146 - "redact"
Cohesion: 0.21
Nodes (6): action_inputs(), fields(), redact(), clean(), collect(), Instance

### Community 147 - "test_interfaces.py"
Cohesion: 0.27
Nodes (3): open_device(), open_device(), RotaryPotentiometer

### Community 148 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 150 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 154 - "gpiozero"
Cohesion: 0.15
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 157 - "uln2003_interface/plugin.py"
Cohesion: 0.26
Nodes (3): open_device(), Stepper, ULN2003

### Community 158 - "ref_node_assert"
Cohesion: 0.25
Nodes (5): browser, components, listeners, { locale, t, stop }, sdk

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 160 - "Element"
Cohesion: 0.20
Nodes (3): Element, mount(), renderer

### Community 161 - "BluetoothLE"
Cohesion: 0.31
Nodes (3): BluetoothLE, bounded(), open_device()

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "devDependencies"
Cohesion: 0.11
Nodes (13): [source, resultFile, errorFile, maxResultChars], sourceUrl, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, vite@^8.3.5, @vitejs/plugin-vue@^6.0.10 (+5 more)

### Community 165 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

### Community 166 - "ProjectTransfer.vue"
Cohesion: 0.05
Nodes (37): { confirmation, finish }, route, { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing (+29 more)

### Community 167 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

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
Nodes (18): recordingCount, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts(), publishedSourcePorts(), rgbHex() (+10 more)

### Community 173 - "system_monitor/plugin.py"
Cohesion: 0.39
Nodes (4): cpu_ticks(), open_device(), preview(), SystemMonitor

### Community 174 - "network_monitor/plugin.py"
Cohesion: 0.29
Nodes (4): check(), NetworkMonitor, open_device(), preview()

### Community 175 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 177 - "TwoFactorSettings.vue"
Cohesion: 0.17
Nodes (10): action, busy, code, { data, status, refresh }, enrollment, message, password, recoveryCodes (+2 more)

### Community 178 - "MonitorSourcesTests"
Cohesion: 0.31
Nodes (3): open_device(), SSH, MonitorSourcesTests

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 182 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 183 - "useHomeFavorites"
Cohesion: 0.48
Nodes (6): useHomeFavorites(), load(), saveFavorites(), storageKey(), toggleFavorite(), moveFavorite()

### Community 185 - "detail.vue"
Cohesion: 0.14
Nodes (13): sourceCount, hardware, sources, definition, device, editing, outputs, route (+5 more)

### Community 186 - "gpio_reference/plugin.py"
Cohesion: 0.17
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 187 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 189 - "L293D"
Cohesion: 0.14
Nodes (5): L293D, open_device(), read_driver(), InterfaceMeasurement, InterfaceOutput

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 196 - "DeviceFavoriteButton.vue"
Cohesion: 0.50
Nodes (3): { favoriteIds, toggleFavorite }, props, selected

### Community 211 - "file_reader/web/Panel.vue"
Cohesion: 0.10
Nodes (18): run(), request(), available, busy, completed, disabled, error, { locale, t } (+10 more)

### Community 214 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 215 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 216 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 217 - "run"
Cohesion: 0.22
Nodes (10): confirmAction(), getCommands(), getWebhook(), identify(), parseArray(), poll(), run(), send() (+2 more)

### Community 218 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 219 - "system_monitor/web/Panel.vue"
Cohesion: 0.29
Nodes (5): bytes(), metrics, number(), panel, uptime

### Community 220 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 222 - ".enroll"
Cohesion: 0.28
Nodes (3): totp(), TotpCompatibilityTests, TwoFactorTests

### Community 223 - "contributes"
Cohesion: 0.33
Nodes (6): contributes, commands, views, viewsContainers, pinpilot, activitybar

### Community 224 - "pluginPanelBuild.ts"
Cohesion: 0.28
Nodes (7): PluginDraftFile, buildPanel(), buildPluginPanel(), Files, resolveFile(), mediaTypes, pluginPanelPreview()

### Community 227 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 229 - "useWorkflowLabels"
Cohesion: 0.33
Nodes (5): automaticLayout, usesSharedValue(), useWorkflowLabels(), branchLabel(), branchOptions()

### Community 234 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 237 - "test_hardware.py"
Cohesion: 0.10
Nodes (8): MPU6050, open_device(), LGPIOLightSensor, HttpSourceValidationTests, LightSensorTests, MPU6050Tests, RC522Tests, RotaryEncoderTests

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1675 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `file_reader/web/Panel.vue` to `serial_usb/web/Panel.vue`, `dependencies`, `Panel.vue`, `AppSelect.vue`, `file_logger/web/Panel.vue`, `http_json/web/Panel.vue`, `result_viewer/web/Panel.vue`, `useWorkflowHistory`, `index.ts`, `system_clock/web/Panel.vue`, `refactor.test.mjs`, `email_client/web/Panel.vue`, `cpu_temperature/web/Panel.vue`, `AppMenu.vue`, `AppCodeEditor.vue`, `ai/web/Panel.vue`, `telegram_bot/web/Panel.vue`, `AppDataGrid.vue`, `PluginFields.vue`, `file_reader/web/Panel.vue`, `AppInput.vue`, `AppCheckbox.vue`, `system_monitor/web/Panel.vue`, `useWorkflowOutputs`, `pluginPanelBuild.ts`, `AppDialog.vue`, `bluetooth_le/web/Panel.vue`, `AppButton.vue`, `AppModal.vue`, `AppDropzone.vue`, `useWorkflowGraph`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `useWorkflowEditor()` connect `useWorkflowEditor` to `refactor.test.mjs`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `plugins.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0990990990990991 - nodes in this community are weakly interconnected._
- **Why does `useSourceBuilder()` connect `useSourceBuilder` to `refactor.test.mjs`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._