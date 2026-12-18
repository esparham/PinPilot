# Graph Report - PinPilot  (2026-12-18)

## Corpus Check
- 398 files · ~219,053 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3294 nodes · 6726 edges · 211 communities (138 shown, 73 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 448 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `69952ec0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- os
- devDependencies
- with
- driver_runtime.py
- connect
- history.vue
- LCD1602
- hardware.vue
- db.py
- dependencies
- PluginV2Tests
- Panel.vue
- security/auth.py
- AppSelect.vue
- devices.py
- response_map.py
- HttpJsonSource
- HardwareManager
- file_logger/plugin.py
- HardwareWiring.vue
- default.vue
- test_response_map.py
- sqlite_database/plugin.py
- WorkflowValue.vue
- JsCodeEditor.vue
- FixtureHTTP
- PluginQuickControl.vue
- bindingValue
- service.py
- AppButton.vue
- index.ts
- workflows.py
- test_email_client.py
- WorkflowOutput.vue
- ProjectTransfer.vue
- json
- RC522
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
- Package
- Pico
- HardwareInterfaceTests
- AppDataGrid.vue
- downloads/main.py
- starter-projects.vue
- run_python.py
- json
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
- source_hooks
- InterfaceLED
- AiSource
- system_clock/plugin.py
- AppMenu.vue
- ui-components.test.mjs
- DavActions
- file_reader/plugin.py
- .add_device
- JsonTree.vue
- PluginCapabilityFields.vue
- [[chapter]].vue
- FakeSMTP
- interface_drivers.py
- AppModal.vue
- EditorFileTabs.vue
- AppDropzone.vue
- useSensorHistory
- InterfaceSPI
- vue
- worker.py
- AnalogInput
- RemoteButton
- installation.py
- CredentialPicker.vue
- sdk.py
- Message
- HttpRequestLayout.vue
- useAppAccent.ts
- main.ts
- .add_package_instance
- WorkflowInputRow.vue
- AppCheckbox.vue
- MqttBridge
- scripts
- pico_interface/plugin.py
- PluginPanel.vue
- dev-frontend.sh
- DriverRuntime
- useAppTheme.ts
- useGpioModeLabel
- cli.py
- validate
- build-deb.sh
- install.sh
- pi-dev.sh
- HistoryChart.vue
- useSourcesWorkspace
- PluginPackageUpload.vue
- BoardPinout.vue
- run.mjs
- ActivityLog
- useWorkflowHistory
- backend/main.py
- usePluginCatalog.ts
- email_client/plugin.py
- ShiftRegister
- WorkflowWebhookRequest.vue
- SharedI2cPins.vue
- AppTextarea.vue
- AppSwitch.vue
- workflowEditor.ts
- coerce_options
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
- dht22/plugin.py
- WorkflowStepInputs.vue
- history.ts
- detail.vue
- InterfaceOutput
- LEDDevice
- detail.vue
- WorkflowStepOutput.vue
- WorkflowStepPicker.vue
- AppPopover.vue
- diagnostics.vue
- WorkflowWebhookDialog.vue
- WorkflowWorkspace.vue
- HardwareDeviceControls.vue
- AppToast.vue
- RotaryPotentiometer
- Worker
- ButtonDevice
- led_char_display/plugin.py
- PluginControls.vue
- AppInput.vue
- AppTabs.vue
- useAppearancePreferences.ts
- .test_shutdown_waits_for_in_flight_poll_before_closing_devices

## God Nodes (most connected - your core abstractions)
1. `connect()` - 93 edges
2. `useWorkflowEditor()` - 88 edges
3. `statement()` - 85 edges
4. `t()` - 71 edges
5. `HardwareManager` - 50 edges
6. `Workflows` - 50 edges
7. `PluginV2Tests` - 45 edges
8. `vue` - 39 edges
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

## Communities (211 total, 73 thin omitted)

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

### Community 2 - "os"
Cohesion: 0.17
Nodes (13): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+5 more)

### Community 3 - "devDependencies"
Cohesion: 0.15
Nodes (16): @codemirror/autocomplete@^6.20.4, @codemirror/lang-html@^6.4.12, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, @vitejs/plugin-vue@^6.0.10, name (+8 more)

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.08
Nodes (4): gpio_hooks(), open_device(), factory_for(), open_gpio_interface()

### Community 6 - "connect"
Cohesion: 0.08
Nodes (20): numeric(), TimedTriggers, trigger_config(), device_ids(), _public(), _row(), get_setting(), schedule_loop() (+12 more)

### Community 8 - "LCD1602"
Cohesion: 0.06
Nodes (10): open_device(), PWMController, _cells(), LCD1602, _normalize(), open_device(), MPU6050, open_device() (+2 more)

### Community 10 - "db.py"
Cohesion: 0.08
Nodes (14): interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold(), prompt_password(), run_admin(), logs() (+6 more)

### Community 11 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/state@^6.7.6, nuxt@^4.0.0, @nuxtjs/i18n@^10.7.0 (+10 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (53): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+45 more)

### Community 14 - "security/auth.py"
Cohesion: 0.09
Nodes (26): auth_session(), login(), logout(), set_session_cookie(), setup(), LoginPayload, SetupPayload, receive_webhook() (+18 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.11
Nodes (26): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+18 more)

### Community 16 - "devices.py"
Cohesion: 0.07
Nodes (35): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+27 more)

### Community 17 - "response_map.py"
Cohesion: 0.13
Nodes (16): _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+8 more)

### Community 18 - "HttpJsonSource"
Cohesion: 0.20
Nodes (5): port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, HttpSourceValidationTests

### Community 19 - "HardwareManager"
Cohesion: 0.17
Nodes (4): HardwareManager, EmailClientApiTests, MotionSensorTests, on_event()

### Community 20 - "file_logger/plugin.py"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "HardwareWiring.vue"
Cohesion: 0.11
Nodes (25): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+17 more)

### Community 22 - "default.vue"
Cohesion: 0.07
Nodes (29): activeId, activePaletteId, activePaletteItem, appMark, closePalette(), filteredPalette, { gpioModeLabel }, hardwareCount (+21 more)

### Community 23 - "test_response_map.py"
Cohesion: 0.18
Nodes (19): coerce_options(), normalise_fields(), resolve_fields(), configured_outputs(), check(), check_raises(), main(), test_array_fanout() (+11 more)

### Community 24 - "sqlite_database/plugin.py"
Cohesion: 0.21
Nodes (8): checked_key(), Database, encode(), filter_clause(), now(), open_device(), record(), resolve()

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

### Community 30 - "service.py"
Cohesion: 0.09
Nodes (28): delete_device(), activate(), preview_package(), DiagnosticHandler, flush_logs(), persist_logs(), record_log(), scrub() (+20 more)

### Community 31 - "AppButton.vue"
Cohesion: 0.12
Nodes (10): element, element, path, paths, props, count, page, props (+2 more)

### Community 32 - "index.ts"
Cohesion: 0.07
Nodes (9): emit, open, range, element, applyTheme(), installedFonts, onPanelMessage(), receive() (+1 more)

### Community 33 - "workflows.py"
Cohesion: 0.06
Nodes (38): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+30 more)

### Community 34 - "test_email_client.py"
Cohesion: 0.12
Nodes (3): EmailClientPluginTests, FakeIMAP, RecordingContext

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "ProjectTransfer.vue"
Cohesion: 0.08
Nodes (25): { confirmation, finish }, route, remove(), { ask }, busy, download(), error, explain() (+17 more)

### Community 37 - "json"
Cohesion: 0.12
Nodes (11): build(), check_path(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, import_archive(), imported_draft() (+3 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "plugins.py"
Cohesion: 0.11
Nodes (19): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), uninstall_plugin(), DeviceDirection (+11 more)

### Community 42 - "projects.py"
Cohesion: 0.10
Nodes (21): get_board(), health(), list_activity(), mqtt_status(), project_import(), project_preview(), select_board(), interface_order() (+13 more)

### Community 43 - "PluginDetailsDialog.vue"
Cohesion: 0.11
Nodes (17): capabilities, current, definition, device, emit, instance, instanceId, instances (+9 more)

### Community 44 - "useHardwareEditor"
Cohesion: 0.12
Nodes (28): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), definitionFor(), endpointsFor(), freeEndpoints() (+20 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.08
Nodes (6): appRoot, Document, Element, fixtures, mount(), renderer

### Community 47 - "useSourceBuilder"
Cohesion: 0.10
Nodes (19): useSourceBuilder(), addFieldFromTree(), bodyText(), confirmDiscard(), defaultsFromSchema(), initialOptions(), mappingType(), nextStep() (+11 more)

### Community 48 - "email_client/web/Panel.vue"
Cohesion: 0.03
Nodes (55): account, activeFolder, activeNoteUid, activeTab, available, bodyMode, busy, compose (+47 more)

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
Cohesion: 0.21
Nodes (3): RoadmapTests, action(), present()

### Community 54 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (15): code, codeEditor, duplicateName, emit, evaluate(), hasData, namedPorts, nameOverride() (+7 more)

### Community 55 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (15): busy, canRun, choices, inputs, invoke(), message, operation, operations (+7 more)

### Community 56 - "v2.py"
Cohesion: 0.19
Nodes (18): action_inputs(), attribution(), configuration_options(), _control_specs(), _field_spec(), _field_specs(), field_value(), fields() (+10 more)

### Community 57 - "Package"
Cohesion: 0.19
Nodes (3): DevicePlugin, declarations(), Package

### Community 60 - "AppDataGrid.vue"
Cohesion: 0.16
Nodes (11): cell(), columns, order, props, sorted, emit, props, resolvedColumns (+3 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.13
Nodes (14): clear_input(), clear_pwm(), diagnostics(), EdgeInput, exchange(), output(), prepare(), pwm_write() (+6 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (13): assigned, busy, create(), error, freePins, occupiedPins, pinLabel(), recipe (+5 more)

### Community 64 - "json"
Cohesion: 0.18
Nodes (9): encode_body(), request_with_inputs(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path() (+1 more)

### Community 65 - "PluginFields.vue"
Cohesion: 0.09
Nodes (21): array(), changeItem(), changeJson(), editorLanguage(), errors, fieldId, model, props (+13 more)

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
Cohesion: 0.11
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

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
Cohesion: 0.08
Nodes (9): { data: health }, { repositoryUrl, licenseText }, props, { search: pluginSearch, matches: matchingSources }, sourceTag(), emit, Option, {
  workflowDialogOpen, busy, message, error, announce, draft,
  current, stage, triggerSourceToCreate, newSourceName, triggerSourceCopy, triggerSourceSaved,
  closeTriggerSourceBuilder, sourceBuilder
} (+1 more)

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
Cohesion: 0.20
Nodes (9): accent, appearance, appMark, { localeProperties, t }, savedAccent, savedAppearance, savedTheme, selectedAccent (+1 more)

### Community 82 - "base.py"
Cohesion: 0.12
Nodes (18): action(), ActionSpec, _Capability, DeviceDefinition, DeviceInterface, event(), EventSpec, FieldChoice (+10 more)

### Community 83 - "CredentialSettings.vue"
Cohesion: 0.14
Nodes (13): { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing, formOpen, formTitle (+5 more)

### Community 84 - "rc522/plugin.py"
Cohesion: 0.13
Nodes (8): block_sector(), data_blocks(), is_data(), hex_bytes(), InterfaceReset, open_device(), Reader, resolve()

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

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

### Community 92 - "source_hooks"
Cohesion: 0.15
Nodes (7): CpuTemperatureSource, create_cpu_temperature(), preview(), ResultViewer, resolve(), source_hooks(), open_device()

### Community 94 - "AiSource"
Cohesion: 0.23
Nodes (8): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), manifest_spec(), AiCredentialTests

### Community 95 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 96 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 97 - "ui-components.test.mjs"
Cohesion: 0.17
Nodes (6): browser, components, sdk, hostRoot, publicRoot, server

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
Cohesion: 0.09
Nodes (10): open_device(), InfraredReceiver, open_device(), release_gpio_pins(), EdgeStream, InterfaceEncoder, InterfaceMeasurement, InterfaceSwitch (+2 more)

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

### Community 110 - "InterfaceSPI"
Cohesion: 0.17
Nodes (4): Converter, open_device(), InterfaceBusDevice, InterfaceSPI

### Community 111 - "vue"
Cohesion: 0.11
Nodes (8): id, open, failedSource, descriptionId, dismissed, hardwareEditorKey, workflowEditorKey, vue

### Community 112 - "worker.py"
Cohesion: 0.27
Nodes (6): main(), access(), invoke(), notify(), respond(), send()

### Community 115 - "installation.py"
Cohesion: 0.31
Nodes (6): _path(), extract_archive(), install(), prepare(), register(), stage()

### Community 116 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 117 - "sdk.py"
Cohesion: 0.18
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

### Community 123 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 124 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "pico_interface/plugin.py"
Cohesion: 0.22
Nodes (3): firmware_settings(), open_device(), resolve()

### Community 128 - "PluginPanel.vue"
Cohesion: 0.15
Nodes (18): font, codeEditor, editor, editorError, editorTitle, editorValue, emit, finishEdit() (+10 more)

### Community 133 - "cli.py"
Cohesion: 0.25
Nodes (4): main(), main(), RecoveryTests, WebhookTests

### Community 137 - "validate"
Cohesion: 0.24
Nodes (7): copy_package(), DraftTest, run_test(), callback(), stage(), validate(), DevelopmentTests

### Community 146 - "HistoryChart.vue"
Cohesion: 0.40
Nodes (4): chart, fitReadings, { locale }, props

### Community 148 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 150 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 154 - "run.mjs"
Cohesion: 0.20
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

### Community 158 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 161 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "AppTextarea.vue"
Cohesion: 0.33
Nodes (5): element, id, model, props, value

### Community 165 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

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
Cohesion: 0.21
Nodes (17): recordingCount, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource(), numericDevicePorts(), publishedSourcePorts(), rgbHex() (+9 more)

### Community 177 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 182 - "detail.vue"
Cohesion: 0.25
Nodes (7): definition, editing, outputs, route, sourcePanel, store, { t }

### Community 186 - "detail.vue"
Cohesion: 0.12
Nodes (17): active, sourceCount, enabledWorkflows, hardware, hardwareDefinition(), outputs, problems, publishedPorts (+9 more)

### Community 191 - "AppPopover.vue"
Cohesion: 0.33
Nodes (4): generatedId, panel, props, trigger

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (21): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+13 more)

### Community 198 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t }

### Community 200 - "AppToast.vue"
Cohesion: 0.50
Nodes (4): close(), emit, open, props

### Community 206 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 207 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 208 - "AppTabs.vue"
Cohesion: 0.33
Nodes (4): enabled, id, props, value

### Community 209 - "useAppearancePreferences.ts"
Cohesion: 0.40
Nodes (3): appearanceOptions, AppearancePreferences, fontOptions

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1370 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `devDependencies`, `dependencies`, `Panel.vue`, `AppSelect.vue`, `useWorkflowHistory`, `AppButton.vue`, `index.ts`, `AppTextarea.vue`, `refactor.test.mjs`, `email_client/web/Panel.vue`, `AppDataGrid.vue`, `AppPopover.vue`, `PluginFields.vue`, `AppToast.vue`, `AppCodeEditor.vue`, `AppInput.vue`, `AppTabs.vue`, `AppDialog.vue`, `useWorkflowOutputs`, `AppMenu.vue`, `AppModal.vue`, `AppDropzone.vue`, `main.ts`, `AppCheckbox.vue`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `t` to `HardwareWiring.vue`, `BoardPinout.vue`, `default.vue`, `WorkflowValue.vue`, `JsCodeEditor.vue`, `PluginQuickControl.vue`, `bindingValue`, `WorkflowOutput.vue`, `ProjectTransfer.vue`, `utils/formatCode.ts`, `email_client/web/Panel.vue`, `settings.vue`, `JsTransformEditor.vue`, `PluginActionRunner.vue`, `detail.vue`, `detail.vue`, `starter-projects.vue`, `PluginFields.vue`, `diagnostics.vue`, `HardwareDeviceControls.vue`, `JsonNode.vue`, `t`, `setup.vue`, `AiModelPicker.vue`, `ScriptFilesEditor.vue`, `PluginPanel.vue`, `CredentialSettings.vue`, `ActivityFeed.vue`, `JsonTree.vue`, `PluginCapabilityFields.vue`, `[[chapter]].vue`, `CredentialPicker.vue`, `HttpRequestLayout.vue`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `t()` (e.g. with `app.vue` and `timeLabel()`) actually correct?**
  _`t()` has 56 INFERRED edges - model-reasoned connections that need verification._
- **Should `devDependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.14705882352941177 - nodes in this community are weakly interconnected._