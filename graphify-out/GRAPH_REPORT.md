# Graph Report - PinPilot  (2026-12-19)

## Corpus Check
- 483 files · ~237,262 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .woff2 2, .example 1)

## Summary
- 3535 nodes · 7185 edges · 225 communities (155 shown, 70 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 410 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `751b48e1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- sourceBuilder.ts
- connect
- infrared_receiver/plugin.py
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
- http_json/plugin.py
- file_logger/web/Panel.vue
- http_json/web/Panel.vue
- result_viewer/web/Panel.vue
- FixtureHTTP
- WorkflowValue.vue
- bindingValue
- os
- main
- index.ts
- JsCodeEditor.vue
- test_email_client.py
- WorkflowOutput.vue
- PluginQuickControl.vue
- Workflows
- plugins.py
- preview.cjs
- plugins.vue
- PWMController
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
- vue
- MqttBridge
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
- board.py
- ScriptFilesEditor.vue
- extension.ts
- [[chapter]].vue
- ActivityFeed.vue
- gpio_reference/plugin.py
- AppDialog.vue
- workflows.py
- AppButton.vue
- create_credential
- definitionFor
- vue
- JsonTree.vue
- AnalogInput
- RemoteButton
- v2.py
- PluginCapabilityFields.vue
- interface_drivers.py
- Message
- FakeSMTP
- useAppAccent.ts
- main.ts
- AppModal.vue
- EditorFileTabs.vue
- AppDropzone.vue
- Worker
- scripts
- pluginPanelBuild.ts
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
- render
- ActivityLog
- useWorkflowHistory
- result_viewer/plugin.py
- ref_node_assert
- email_client/plugin.py
- AppCheckbox.vue
- main
- SharedI2cPins.vue
- frontend/package.json
- test_hardware.py
- workflowEditor.ts
- ProjectTransfer.vue
- useSensorHistory
- lifespan
- setup.js
- re
- utils/formatCode.ts
- devices.ts
- automation/models.py
- RC522
- PluginPackageUpload.vue
- usePluginCatalog.ts
- TwoFactorSettings.vue
- script_source/plugin.py
- history.ts
- sdk.py
- localizePluginMetadata
- AppInput.vue
- SensorHistory
- WorkflowWebhookRequest.vue
- BoardPinout.vue
- pages/index.vue
- validate_pin_use
- diagnostics.vue
- Element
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
- installation.py
- .enroll
- formatDate
- dht22/plugin.py
- HardwareDeviceControls.vue
- run.mjs
- HistoryChart.vue
- EmailClientApiTests
- LifespanTests
- useHardwareEditor.ts
- on_event
- assign

## God Nodes (most connected - your core abstractions)
1. `connect()` - 98 edges
2. `statement()` - 93 edges
3. `useWorkflowEditor()` - 88 edges
4. `vue` - 53 edges
5. `HardwareManager` - 51 edges
6. `Workflows` - 50 edges
7. `PluginV2Tests` - 46 edges
8. `LCD1602` - 35 edges
9. `initialize_database()` - 33 edges
10. `HardwareInterfaceTests` - 30 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginActionRunner.vue
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/file_logger/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/http_json/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/result_viewer/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `comparisonOptions()` --calls--> `label`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginQuickControl.vue

## Import Cycles
- None detected.

## Communities (225 total, 70 thin omitted)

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

### Community 2 - "connect"
Cohesion: 0.11
Nodes (18): delete_device(), device_ids(), _public(), _row(), run_admin(), logs(), runtimes(), detach_device() (+10 more)

### Community 3 - "infrared_receiver/plugin.py"
Cohesion: 0.15
Nodes (4): InfraredReceiver, release_gpio_pins(), EdgeStream, InterfaceEncoder

### Community 4 - "with"
Cohesion: 0.05
Nodes (47): if, needs, permissions, runs-on, steps, strategy, runs-on, steps (+39 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.06
Nodes (9): InterfaceDisplay, open_device(), gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), open_device() (+1 more)

### Community 6 - "workflows.py"
Cohesion: 0.18
Nodes (22): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+14 more)

### Community 8 - "LCD1602"
Cohesion: 0.09
Nodes (5): _cells(), LCD1602, _normalize(), open_device(), InterfaceI2C

### Community 11 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3, @codemirror/state@^6.7.6, nuxt@^4.0.0, @nuxtjs/i18n@^10.7.0 (+10 more)

### Community 13 - "Panel.vue"
Cohesion: 0.07
Nodes (53): action(), applied, available, backup(), backups, busy, chooseCollection(), clear() (+45 more)

### Community 14 - "json"
Cohesion: 0.09
Nodes (29): auth_session(), login(), logout(), manage_two_factor(), set_session_cookie(), setup(), two_factor_status(), receive_webhook() (+21 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.11
Nodes (26): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+18 more)

### Community 16 - "devices.py"
Cohesion: 0.07
Nodes (39): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), simulate_button() (+31 more)

### Community 17 - "test_response_map.py"
Cohesion: 0.19
Nodes (18): coerce_options(), normalise_fields(), resolve_fields(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 18 - "response_map.py"
Cohesion: 0.16
Nodes (12): _as_text(), _coerce(), _is_valid_port_name(), legacy_fields(), normalise_field(), _reduce_values(), resolve_field(), run_js_transform() (+4 more)

### Community 19 - "HardwareInterfaceTests"
Cohesion: 0.06
Nodes (6): Pico, open_device(), ShiftRegister, open_device(), RotaryPotentiometer, HardwareInterfaceTests

### Community 20 - "FileLoggerRuntime"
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
Nodes (10): build_ports(), fields_from_options(), MappingError, port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, preview() (+2 more)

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

### Community 30 - "os"
Cohesion: 0.09
Nodes (10): node_executable(), run_node(), drain_output(), run_process(), main(), firmware_settings(), open_device(), resolve() (+2 more)

### Community 31 - "main"
Cohesion: 0.16
Nodes (7): main(), positive_timeout(), main(), ServiceCliTests, invoke(), RecoveryTests, WebhookTests

### Community 32 - "index.ts"
Cohesion: 0.07
Nodes (10): emit, open, range, element, applyTheme(), installedFonts, onPanelMessage(), receive() (+2 more)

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

### Community 37 - "Workflows"
Cohesion: 0.10
Nodes (7): Workflows, deliver(), device_name_keys(), initialize_database(), WorkflowControlsTests, device_ids(), sample_burst()

### Community 38 - "plugins.py"
Cohesion: 0.12
Nodes (17): copy_plugin(), develop_plugin(), install_package(), list_plugins(), plugin_asset(), plugin_download(), preview_package(), uninstall_plugin() (+9 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 42 - "projects.py"
Cohesion: 0.09
Nodes (17): health(), list_activity(), mqtt_status(), project_import(), project_preview(), select_board(), connected_definition(), InterfaceBinding (+9 more)

### Community 43 - "system_clock/web/Panel.vue"
Cohesion: 0.12
Nodes (13): available, busy, completed, disabled, error, { locale, t }, options, ports (+5 more)

### Community 44 - "useHardwareEditor"
Cohesion: 0.15
Nodes (21): useHardwareEditor(), addDevice(), changeDeviceKind(), closeDeviceModal(), defaultsFor(), endpointsFor(), freeEndpoints(), gpioSignalLabel() (+13 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.07
Nodes (30): automaticLayout, boundedPosition(), { branchLabel, branchOptions, runStatusLabel, stepLabel }, connector(), emit, expandButton, expanded, finishDrag() (+22 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.09
Nodes (5): workflowEditorKey, appRoot, Document, fixtures, testLocale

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
Cohesion: 0.22
Nodes (3): RoadmapTests, action(), present()

### Community 54 - "PluginPanel.vue"
Cohesion: 0.07
Nodes (31): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+23 more)

### Community 55 - "source-panels.test.mjs"
Cohesion: 0.11
Nodes (13): docs, kind, props, errorHelpKind(), errors, open(), plugins, publicRoot (+5 more)

### Community 56 - "Package"
Cohesion: 0.13
Nodes (9): DevicePlugin, _field_specs(), _named(), _path(), declarations(), Package, load_translations(), resolve_metadata() (+1 more)

### Community 57 - "json"
Cohesion: 0.07
Nodes (8): api_request(), run_service(), unexpected_error(), encode(), filter_clause(), require_user(), CredentialInput, HealthTests

### Community 58 - "PluginDetailsDialog.vue"
Cohesion: 0.11
Nodes (17): capabilities, current, definition, device, emit, instance, instanceId, instances (+9 more)

### Community 59 - "HardwareManager"
Cohesion: 0.18
Nodes (3): HardwareManager, MotionSensorTests, PinAllocationTests

### Community 60 - "service.py"
Cohesion: 0.10
Nodes (23): activate(), DiagnosticHandler, record_log(), action_output(), action_slot(), callback(), device_listing(), disconnect_revoked_sessions() (+15 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.09
Nodes (19): checked_key(), Database, now(), open_device(), record(), resolve(), clear_input(), clear_pwm() (+11 more)

### Community 62 - "starter-projects.vue"
Cohesion: 0.13
Nodes (11): assigned, busy, error, freePins, occupiedPins, recipe, recipeId, recipes (+3 more)

### Community 63 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 64 - "detail.vue"
Cohesion: 0.14
Nodes (13): sourceCount, hardware, sources, definition, device, editing, outputs, route (+5 more)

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

### Community 71 - "vue"
Cohesion: 0.09
Nodes (15): id, open, failedSource, element, id, model, props, value (+7 more)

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
Nodes (14): { data: health }, { repositoryUrl, licenseText }, hasActions, headingId, open, props, runner, props (+6 more)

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
Cohesion: 0.11
Nodes (19): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+11 more)

### Community 83 - "AiSource"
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

### Community 88 - "development.py"
Cohesion: 0.11
Nodes (20): build(), check_path(), copy_package(), draft_files(), DraftAsset, DraftConfiguration, DraftFiles, DraftTest (+12 more)

### Community 89 - "panels.mjs"
Cohesion: 0.16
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
Cohesion: 0.18
Nodes (9): encode_body(), request_with_inputs(), _json_option(), redact_response(), request_options(), request_sample(), select_json_path(), transform_value() (+1 more)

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

### Community 100 - "board.py"
Cohesion: 0.18
Nodes (9): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+1 more)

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

### Community 105 - "gpio_reference/plugin.py"
Cohesion: 0.17
Nodes (4): ButtonDevice, LEDDevice, open_device(), InterfaceSwitch

### Community 106 - "AppDialog.vue"
Cohesion: 0.24
Nodes (9): backdrop(), close(), dialog, emit, open, props, dismiss(), emit (+1 more)

### Community 107 - "workflows.py"
Cohesion: 0.16
Nodes (8): interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), validate_threshold(), valid_webhook_url(), numeric_ports(), ScheduleClockTests

### Community 108 - "AppButton.vue"
Cohesion: 0.07
Nodes (18): element, element, path, paths, props, count, page, props (+10 more)

### Community 109 - "create_credential"
Cohesion: 0.40
Nodes (3): create_credential(), parse_credential(), update_credential()

### Community 110 - "definitionFor"
Cohesion: 0.32
Nodes (8): tree, action, definitionFor(), openEdit(), openInterfacePin(), upstreamWires(), wiresFor(), add()

### Community 111 - "vue"
Cohesion: 0.10
Nodes (18): run(), request(), available, busy, completed, disabled, error, { locale, t } (+10 more)

### Community 112 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 115 - "v2.py"
Cohesion: 0.17
Nodes (17): action_inputs(), attribution(), configuration_options(), _control_specs(), _field_spec(), field_value(), fields(), _https_url() (+9 more)

### Community 116 - "PluginCapabilityFields.vue"
Cohesion: 0.24
Nodes (9): CapabilityField, CapabilityValue, describeType(), formatValue(), props, rows, { t, locale }, typeLabels (+1 more)

### Community 117 - "interface_drivers.py"
Cohesion: 0.09
Nodes (7): Converter, open_device(), read_driver(), InterfaceBusDevice, InterfaceMeasurement, InterfaceOutput, InterfaceSPI

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.13
Nodes (9): generatedPanel(), fields(), api, componentSelect, files, settingIds, tabs, themeStyle (+1 more)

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

### Community 127 - "pluginPanelBuild.ts"
Cohesion: 0.28
Nodes (7): PluginDraftFile, buildPanel(), buildPluginPanel(), Files, resolveFile(), mediaTypes, pluginPanelPreview()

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
Cohesion: 0.27
Nodes (4): redact(), clean(), collect(), Instance

### Community 148 - "CredentialPicker.vue"
Cohesion: 0.33
Nodes (5): { data, status }, model, options, props, { t }

### Community 150 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 154 - "render"
Cohesion: 0.43
Nodes (6): initialize(), render(), status(), theme(), translations(), value()

### Community 158 - "ref_node_assert"
Cohesion: 0.25
Nodes (5): browser, components, listeners, { locale, t, stop }, sdk

### Community 159 - "email_client/plugin.py"
Cohesion: 0.29
Nodes (4): EmailClient, open_device(), resolve(), resolve_server_settings()

### Community 160 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 161 - "main"
Cohesion: 0.23
Nodes (9): open_device(), main(), access(), invoke(), notify(), respond(), send(), Context (+1 more)

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "frontend/package.json"
Cohesion: 0.15
Nodes (16): @codemirror/autocomplete@^6.20.4, @codemirror/lang-html@^6.4.12, devDependencies, esbuild-wasm@^0.27.3, tailwindcss@^4.1.0, @tailwindcss/vite@^4.1.0, @vitejs/plugin-vue@^6.0.10, name (+8 more)

### Community 164 - "test_hardware.py"
Cohesion: 0.11
Nodes (7): MPU6050, open_device(), LGPIOLightSensor, LightSensorTests, MPU6050Tests, RC522Tests, RotaryEncoderTests

### Community 165 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

### Community 166 - "ProjectTransfer.vue"
Cohesion: 0.05
Nodes (37): { confirmation, finish }, route, { ask }, busy, closeForm(), Credential, { data, status, refresh }, editing (+29 more)

### Community 167 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

### Community 168 - "lifespan"
Cohesion: 0.14
Nodes (12): TimedTriggers, trigger_config(), interface_order(), flush_logs(), persist_logs(), disconnect(), lifespan(), schedule_loop() (+4 more)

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

### Community 173 - "automation/models.py"
Cohesion: 0.20
Nodes (8): Case, Draft, Publish, Rule, SaveDraft, Step, StepPosition, TestRun

### Community 175 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 176 - "usePluginCatalog.ts"
Cohesion: 0.60
Nodes (4): pluginError(), usePluginCatalog(), installPlugin(), uninstallPlugin()

### Community 177 - "TwoFactorSettings.vue"
Cohesion: 0.12
Nodes (14): invoke(), action, busy, code, { data, status, refresh }, enrollment, message, password (+6 more)

### Community 178 - "script_source/plugin.py"
Cohesion: 0.25
Nodes (9): open_device(), preview(), resolve(), run(), script_files(), script_source(), ScriptSource, check_python_enabled() (+1 more)

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 182 - "sdk.py"
Cohesion: 0.29
Nodes (7): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, SPIClaim

### Community 183 - "localizePluginMetadata"
Cohesion: 0.67
Nodes (3): fields, fields, localizePluginMetadata()

### Community 185 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 186 - "SensorHistory"
Cohesion: 0.25
Nodes (5): numeric(), polling_interval(), Recording, SensorHistory, store_sample()

### Community 187 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 189 - "BoardPinout.vue"
Cohesion: 0.33
Nodes (5): controls, emit, header, props, { t }

### Community 190 - "pages/index.vue"
Cohesion: 0.18
Nodes (11): active, enabledWorkflows, hardwareDefinition(), outputs, problems, publishedPorts, recentWorkflows, store (+3 more)

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 196 - "Element"
Cohesion: 0.20
Nodes (3): Element, mount(), renderer

### Community 211 - "installation.py"
Cohesion: 0.27
Nodes (5): extract_archive(), install(), prepare(), register(), stage()

### Community 215 - "formatDate"
Cohesion: 0.50
Nodes (4): emailContact(), formatDate(), formatEventDate(), openCompose()

### Community 216 - "dht22/plugin.py"
Cohesion: 0.25
Nodes (3): DHTSensor, open_device(), DHTTests

### Community 217 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t, locale }

### Community 218 - "run.mjs"
Cohesion: 0.20
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

### Community 219 - "HistoryChart.vue"
Cohesion: 0.40
Nodes (4): chart, fitReadings, { locale }, props

## Knowledge Gaps
- **7 isolated node(s):** `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_MQTT_HOST` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1536 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **70 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `useWorkflowGraph`, `dependencies`, `Panel.vue`, `AppSelect.vue`, `file_logger/web/Panel.vue`, `http_json/web/Panel.vue`, `result_viewer/web/Panel.vue`, `useWorkflowHistory`, `AppCheckbox.vue`, `index.ts`, `frontend/package.json`, `system_clock/web/Panel.vue`, `refactor.test.mjs`, `email_client/web/Panel.vue`, `cpu_temperature/web/Panel.vue`, `AppInput.vue`, `AppCodeEditor.vue`, `ai/web/Panel.vue`, `AppMenu.vue`, `AppDataGrid.vue`, `PluginFields.vue`, `useWorkflowOutputs`, `useHardwareEditor.ts`, `AppDialog.vue`, `AppButton.vue`, `vue`, `AppModal.vue`, `AppDropzone.vue`, `pluginPanelBuild.ts`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 61 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 61 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PATH`, `PINPILOT_GPIO_MODE`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.05067920585161965 - nodes in this community are weakly interconnected._
- **Why does `HardwareManager` connect `HardwareManager` to `DriverRuntime`, `board.py`, `test_hardware.py`, `projects.py`, `PluginV2Tests`, `test_response_map.py`, `EmailClientApiTests`, `HardwareInterfaceTests`, `RoadmapTests`, `development.py`, `json`, `service.py`, `validate_pin_use`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `connect` be split into smaller, more focused modules?**
  _Cohesion score 0.10975609756097561 - nodes in this community are weakly interconnected._
- **Why does `useWorkflowEditor()` connect `useWorkflowEditor` to `refactor.test.mjs`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._