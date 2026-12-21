# Graph Report - PinPilot  (2026-12-21)

## Corpus Check
- 487 files · ~239,421 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3557 nodes · 7219 edges · 223 communities (149 shown, 74 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 405 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e71a7bb5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- plugins.py
- supervisor.py
- with
- driver_runtime.py
- workflows.py
- history.vue
- LCD1602
- hardware.vue
- PinPilotStaticFiles
- dependencies
- PluginV2Tests
- Panel.vue
- json
- AppSelect.vue
- devices.py
- test_response_map.py
- response_map.py
- HardwareInterfaceTests
- FileLoggerRuntime
- HardwareWiring.vue
- default.vue
- HttpJsonSource
- file_logger/web/Panel.vue
- http_json/web/Panel.vue
- result_viewer/web/Panel.vue
- FixtureHTTP
- WorkflowValue.vue
- bindingValue
- pico_interface/plugin.py
- interface_drivers.py
- index.ts
- JsCodeEditor.vue
- test_email_client.py
- WorkflowOutput.vue
- PluginQuickControl.vue
- PluginPanel.vue
- workflows.py
- preview.cjs
- plugins.vue
- pluginPanelBuild.ts
- projects.py
- system_clock/web/Panel.vue
- useHardwareEditor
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
- Package
- json
- PluginDetailsDialog.vue
- HardwareManager
- service.py
- downloads/main.py
- starter-projects.vue
- JsTransformEditor.vue
- detail.vue
- PluginActionRunner.vue
- workflow.ts
- pinpilot.ts
- guide.ts
- compilerOptions
- PluginView
- AppTextarea.vue
- credentials.py
- t
- setup.vue
- MailActions
- ref
- AppCodeEditor.vue
- ai/web/Panel.vue
- AppMenu.vue
- AppDataGrid.vue
- PluginFields.vue
- base.py
- AiSource
- rc522/plugin.py
- gpiozero_factory.py
- JsonNode.vue
- dev-backend.sh
- development.py
- panels.mjs
- AiModelPicker.vue
- useWorkflowOutputs
- cpu_temperature/plugin.py
- InterfaceLED
- AiSource
- system_clock/plugin.py
- HardwarePinout.vue
- FieldMapper.vue
- DavActions
- file_reader/plugin.py
- test_hardware.py
- ScriptFilesEditor.vue
- extension.ts
- [[chapter]].vue
- ActivityFeed.vue
- validate_pin_use
- AppDialog.vue
- connect
- AppButton.vue
- source_hooks
- Pico
- vue
- JsonTree.vue
- AnalogInput
- RemoteButton
- v2.py
- PluginCapabilityFields.vue
- package.py
- Message
- FakeSMTP
- useAppAccent.ts
- main.ts
- AppModal.vue
- EditorFileTabs.vue
- AppDropzone.vue
- Worker
- scripts
- apiErrorMessage
- coerce_options
- dev-frontend.sh
- DriverRuntime
- useAppTheme.ts
- useGpioModeLabel
- refreshMail
- useWorkflowGraph
- build-deb.sh
- install.sh
- pi-dev.sh
- redact
- useSourcesWorkspace
- CredentialPicker.vue
- HttpRequestLayout.vue
- test_interfaces.py
- ActivityLog
- useWorkflowHistory
- uln2003_interface/plugin.py
- ref_node_assert
- email_client/plugin.py
- validate
- main
- SharedI2cPins.vue
- frontend/package.json
- BoardPinout.vue
- workflowEditor.ts
- ProjectTransfer.vue
- useSensorHistory
- led_char_display/plugin.py
- setup.js
- re
- utils/formatCode.ts
- devices.ts
- AppToast.vue
- validate_package.py
- PluginPackageUpload.vue
- usePluginCatalog.ts
- TwoFactorSettings.vue
- script_source/plugin.py
- history.ts
- dht22/plugin.py
- test_hardware.py
- test_interfaces.py
- LEDDevice
- WorkflowWebhookRequest.vue
- L293D
- EmailClientApiTests
- assign
- diagnostics.vue
- ButtonDevice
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
- PluginControls.vue
- .enroll
- formatDate
- AppInput.vue
- HardwareDeviceControls.vue
- run.mjs
- run_python.py
- load_packages
- LifespanTests
- on_event

## God Nodes (most connected - your core abstractions)
1. `connect()` - 98 edges
2. `statement()` - 93 edges
3. `useWorkflowEditor()` - 88 edges
4. `vue` - 53 edges
5. `HardwareManager` - 50 edges
6. `Workflows` - 50 edges
7. `PluginV2Tests` - 46 edges
8. `LCD1602` - 35 edges
9. `initialize_database()` - 33 edges
10. `useHardwareEditor()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginActionRunner.vue
- `comparisonOptions()` --calls--> `label`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginQuickControl.vue
- `request()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/cpu_temperature/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/file_reader/web/Panel.vue → frontend/app/plugin-ui/index.ts

## Import Cycles
- None detected.

## Communities (223 total, 74 thin omitted)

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
Cohesion: 0.09
Nodes (15): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), preview_package(), uninstall_plugin() (+7 more)

### Community 3 - "supervisor.py"
Cohesion: 0.16
Nodes (8): main(), access(), invoke(), notify(), respond(), send(), Context, InfraredReceiverTests

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.08
Nodes (3): gpio_hooks(), open_device(), open_gpio_interface()

### Community 6 - "workflows.py"
Cohesion: 0.07
Nodes (33): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+25 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 11 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/state@^6.7.6, nuxt@^4.0.0, @nuxtjs/i18n@^10.7.0 (+10 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (53): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+45 more)

### Community 14 - "json"
Cohesion: 0.11
Nodes (28): auth_session(), login(), logout(), manage_two_factor(), set_session_cookie(), setup(), two_factor_status(), receive_webhook() (+20 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.11
Nodes (26): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+18 more)

### Community 16 - "devices.py"
Cohesion: 0.07
Nodes (40): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+32 more)

### Community 17 - "test_response_map.py"
Cohesion: 0.19
Nodes (18): normalise_fields(), resolve_fields(), configured_outputs(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 18 - "response_map.py"
Cohesion: 0.15
Nodes (14): _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+6 more)

### Community 20 - "FileLoggerRuntime"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.10
Nodes (26): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+18 more)

### Community 22 - "default.vue"
Cohesion: 0.08
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "HttpJsonSource"
Cohesion: 0.24
Nodes (4): create_http_json(), dynamic_outputs(), HttpJsonSource, HttpSourceValidationTests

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
Nodes (25): add(), availableName(), canBuild, currentBindingLabel, depth, draftName, entries, entryField (+17 more)

### Community 29 - "bindingValue"
Cohesion: 0.16
Nodes (12): drop(), editorRevision, emit, model, props, applyBinding(), binding, containsBinding() (+4 more)

### Community 30 - "pico_interface/plugin.py"
Cohesion: 0.25
Nodes (3): firmware_settings(), open_device(), resolve()

### Community 31 - "interface_drivers.py"
Cohesion: 0.16
Nodes (5): open_device(), read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceSwitch

### Community 32 - "index.ts"
Cohesion: 0.06
Nodes (14): emit, open, model, props, value, selected, range, element (+6 more)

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
Cohesion: 0.13
Nodes (19): busy, error, execute(), fields, hold(), holdQueue, inputs, parameter (+11 more)

### Community 37 - "PluginPanel.vue"
Cohesion: 0.17
Nodes (16): codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit(), frame (+8 more)

### Community 38 - "workflows.py"
Cohesion: 0.09
Nodes (11): interval_seconds(), next_occurrence(), schedule_dates(), trigger_config(), validate_schedule(), validate_threshold(), valid_webhook_url(), MqttBridge (+3 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "pluginPanelBuild.ts"
Cohesion: 0.28
Nodes (7): PluginDraftFile, buildPanel(), buildPluginPanel(), Files, resolveFile(), mediaTypes, pluginPanelPreview()

### Community 42 - "projects.py"
Cohesion: 0.12
Nodes (19): health(), list_activity(), mqtt_status(), project_import(), project_preview(), select_board(), get_device_definition(), plugin_summaries() (+11 more)

### Community 43 - "system_clock/web/Panel.vue"
Cohesion: 0.12
Nodes (13): available, busy, completed, disabled, error, { locale, t }, options, ports (+5 more)

### Community 44 - "useHardwareEditor"
Cohesion: 0.14
Nodes (27): action, useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), definitionFor(), endpointsFor() (+19 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.06
Nodes (8): hardwareEditorKey, appRoot, Document, Element, fixtures, mount(), renderer, testLocale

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
Cohesion: 0.06
Nodes (36): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, components, indexURL, activationEvents (+28 more)

### Community 52 - "cpu_temperature/web/Panel.vue"
Cohesion: 0.12
Nodes (15): available, busy, completed, disabled, error, formatted, { locale, t }, options (+7 more)

### Community 53 - "RoadmapTests"
Cohesion: 0.21
Nodes (3): RoadmapTests, action(), present()

### Community 54 - "PluginPanel.vue"
Cohesion: 0.11
Nodes (15): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+7 more)

### Community 55 - "source-panels.test.mjs"
Cohesion: 0.16
Nodes (9): errors, open(), plugins, publicRoot, send(), server, hostRoot, publicRoot (+1 more)

### Community 56 - "Package"
Cohesion: 0.17
Nodes (5): DevicePlugin, _field_spec(), _field_specs(), _named(), Package

### Community 57 - "json"
Cohesion: 0.06
Nodes (21): api_request(), main(), positive_timeout(), prompt_password(), run_admin(), run_service(), encode(), filter_clause() (+13 more)

### Community 58 - "PluginDetailsDialog.vue"
Cohesion: 0.12
Nodes (16): capabilities, current, definition, device, emit, instance, instanceId, instances (+8 more)

### Community 60 - "service.py"
Cohesion: 0.07
Nodes (33): delete_device(), activate(), TimedTriggers, DiagnosticHandler, flush_logs(), logs(), persist_logs(), record_log() (+25 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.09
Nodes (18): checked_key(), Database, now(), open_device(), resolve(), clear_input(), clear_pwm(), diagnostics() (+10 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 64 - "detail.vue"
Cohesion: 0.09
Nodes (23): active, sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts (+15 more)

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

### Community 71 - "AppTextarea.vue"
Cohesion: 0.33
Nodes (5): element, id, model, props, value

### Community 72 - "credentials.py"
Cohesion: 0.18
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
Cohesion: 0.06
Nodes (14): { data: health }, { repositoryUrl, licenseText }, chart, fitReadings, { locale }, props, props, { search: pluginSearch, matches: matchingSources } (+6 more)

### Community 77 - "AppCodeEditor.vue"
Cohesion: 0.10
Nodes (19): code, configuration, formatError, formatting, highlighting, host, props, codemirror@^6.0.2 (+11 more)

### Community 78 - "ai/web/Panel.vue"
Cohesion: 0.10
Nodes (18): available, busy, completed, context, disabled, error, generate(), json() (+10 more)

### Community 79 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 80 - "AppDataGrid.vue"
Cohesion: 0.16
Nodes (11): cell(), columns, order, props, sorted, emit, props, resolvedColumns (+3 more)

### Community 81 - "PluginFields.vue"
Cohesion: 0.17
Nodes (10): array(), changeItem(), editorLanguage(), errors, fieldId, model, props, set() (+2 more)

### Community 82 - "base.py"
Cohesion: 0.09
Nodes (25): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+17 more)

### Community 83 - "AiSource"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 84 - "rc522/plugin.py"
Cohesion: 0.07
Nodes (12): Converter, open_device(), block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device() (+4 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, factory_for(), create(), hex_rgb_channels(), invoke_driver(), MockBus (+4 more)

### Community 86 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "development.py"
Cohesion: 0.15
Nodes (13): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+5 more)

### Community 89 - "panels.mjs"
Cohesion: 0.15
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (11): canLoad, choices, error, loaded, loading, matches, model, models (+3 more)

### Community 91 - "useWorkflowOutputs"
Cohesion: 0.25
Nodes (14): Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inspectionValue(), iterationSample() (+6 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "AiSource"
Cohesion: 0.16
Nodes (10): encode_body(), request_with_inputs(), preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample() (+2 more)

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "HardwarePinout.vue"
Cohesion: 0.17
Nodes (11): capabilityRole(), connectedRoles, dual, emit, labelledHeader, occupied, pins, props (+3 more)

### Community 97 - "FieldMapper.vue"
Cohesion: 0.21
Nodes (9): add(), duplicateNames, emit, props, reduceOptions, remove(), { t }, typeOptions (+1 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "test_hardware.py"
Cohesion: 0.17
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

### Community 106 - "AppDialog.vue"
Cohesion: 0.24
Nodes (9): backdrop(), close(), dialog, emit, open, props, dismiss(), emit (+1 more)

### Community 107 - "connect"
Cohesion: 0.09
Nodes (15): numeric(), is_manual_trigger(), device_ids(), _public(), _row(), deliver(), delete_credential(), list_credentials() (+7 more)

### Community 108 - "AppButton.vue"
Cohesion: 0.05
Nodes (24): id, open, failedSource, element, element, path, paths, props (+16 more)

### Community 109 - "source_hooks"
Cohesion: 0.20
Nodes (5): ResultViewer, resolve(), manifest_spec(), source_hooks(), open_device()

### Community 111 - "vue"
Cohesion: 0.10
Nodes (18): run(), request(), available, busy, completed, disabled, error, { locale, t } (+10 more)

### Community 112 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 115 - "v2.py"
Cohesion: 0.15
Nodes (19): attribution(), configuration_options(), _control_specs(), _https_url(), _localized_text(), merge_options(), _path(), _pin_ui() (+11 more)

### Community 116 - "PluginCapabilityFields.vue"
Cohesion: 0.18
Nodes (12): CapabilityField, CapabilityValue, describeType(), fields, formatValue(), props, rows, { t, locale } (+4 more)

### Community 117 - "package.py"
Cohesion: 0.21
Nodes (4): declarations(), load_translations(), resolve_metadata(), resolve_text()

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

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "apiErrorMessage"
Cohesion: 0.22
Nodes (8): docs, kind, props, invoke(), submit(), submit(), apiErrorMessage(), errorHelpKind()

### Community 130 - "DriverRuntime"
Cohesion: 0.26
Nodes (3): DriverRuntime, handle(), ErrorReportingTests

### Community 133 - "refreshMail"
Cohesion: 0.67
Nodes (3): handleMessage(), loadFolders(), refreshMail()

### Community 137 - "useWorkflowGraph"
Cohesion: 0.24
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 146 - "redact"
Cohesion: 0.21
Nodes (7): action_inputs(), field_value(), fields(), redact(), clean(), collect(), Instance

### Community 148 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 150 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 157 - "uln2003_interface/plugin.py"
Cohesion: 0.26
Nodes (3): open_device(), Stepper, ULN2003

### Community 158 - "ref_node_assert"
Cohesion: 0.25
Nodes (5): browser, components, listeners, { locale, t, stop }, sdk

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 160 - "validate"
Cohesion: 0.42
Nodes (4): copy_package(), DraftTest, validate(), DevelopmentTests

### Community 161 - "main"
Cohesion: 0.14
Nodes (5): InfraredReceiver, open_device(), release_gpio_pins(), EdgeStream, InterfaceEncoder

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "frontend/package.json"
Cohesion: 0.15
Nodes (16): @codemirror/autocomplete@^6.20.4, @codemirror/lang-html@^6.4.12, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, @vitejs/plugin-vue@^6.0.10, name (+8 more)

### Community 164 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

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
Cohesion: 0.17
Nodes (20): outputs, recordingCount, outputs, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts() (+12 more)

### Community 173 - "AppToast.vue"
Cohesion: 0.50
Nodes (4): close(), emit, open, props

### Community 175 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 176 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 177 - "TwoFactorSettings.vue"
Cohesion: 0.17
Nodes (10): action, busy, code, { data, status, refresh }, enrollment, message, password, recoveryCodes (+2 more)

### Community 178 - "script_source/plugin.py"
Cohesion: 0.13
Nodes (15): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+7 more)

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 182 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 183 - "test_hardware.py"
Cohesion: 0.09
Nodes (9): connected_definition(), interface_order(), InterfaceBinding, resolve_binding(), LGPIOLightSensor, LightSensorTests, MotionSensorTests, RC522Tests (+1 more)

### Community 185 - "test_interfaces.py"
Cohesion: 0.27
Nodes (3): open_device(), open_device(), RotaryPotentiometer

### Community 187 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 189 - "L293D"
Cohesion: 0.23
Nodes (3): L293D, open_device(), InterfaceOutput

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 211 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 214 - ".enroll"
Cohesion: 0.28
Nodes (3): totp(), TotpCompatibilityTests, TwoFactorTests

### Community 215 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 216 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 217 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t, locale }

### Community 218 - "run.mjs"
Cohesion: 0.20
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1541 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **74 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `AppButton.vue` to `useWorkflowGraph`, `dependencies`, `Panel.vue`, `AppSelect.vue`, `file_logger/web/Panel.vue`, `http_json/web/Panel.vue`, `result_viewer/web/Panel.vue`, `useWorkflowHistory`, `index.ts`, `frontend/package.json`, `pluginPanelBuild.ts`, `system_clock/web/Panel.vue`, `AppToast.vue`, `refactor.test.mjs`, `email_client/web/Panel.vue`, `cpu_temperature/web/Panel.vue`, `AppTextarea.vue`, `ref`, `AppCodeEditor.vue`, `ai/web/Panel.vue`, `AppMenu.vue`, `AppDataGrid.vue`, `PluginFields.vue`, `AppInput.vue`, `useWorkflowOutputs`, `AppDialog.vue`, `vue`, `AppModal.vue`, `AppDropzone.vue`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `useWorkflowEditor()` connect `useWorkflowEditor` to `ref`, `refactor.test.mjs`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `plugins.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08502024291497975 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `DriverRuntime`, `test_interfaces.py`, `test_hardware.py`, `validate_pin_use`, `PluginV2Tests`, `HardwareInterfaceTests`, `RoadmapTests`, `test_hardware.py`, `json`, `service.py`, `EmailClientApiTests`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._