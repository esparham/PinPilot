# Graph Report - PinPilot  (2026-12-28)

## Corpus Check
- 499 files · ~311,741 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .service 2, .woff2 2)

## Summary
- 4173 nodes · 8725 edges · 266 communities (182 shown, 84 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 588 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `964874af`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useWorkflowEditor
- state_machines.py
- plugins.py
- setup.py
- with
- driver_runtime.py
- StateMachineWorkspace.vue
- history.vue
- InterfaceI2C
- hardware.vue
- RoadmapTests
- AppCodeEditor.vue
- PluginV2Tests
- Panel.vue
- connect
- AppSelect.vue
- execution.py
- Pico
- RecordingContext
- time
- FileLoggerRuntime
- WorkflowOutputPin.vue
- default.vue
- frontend/package.json
- file_logger/web/Panel.vue
- http_json/web/Panel.vue
- result_viewer/web/Panel.vue
- StateMachines
- WorkflowValue.vue
- pathlib
- test_response_map.py
- broker.py
- index.ts
- JsCodeEditor.vue
- FakeIMAP
- WorkflowOutput.vue
- HardwarePinout.vue
- hardware_protocols.py
- AppButton.vue
- preview.cjs
- plugins.vue
- script_source/plugin.py
- Workflows
- HardwareInterfaceTests
- HardwareWiring.vue
- WorkflowCanvas.vue
- refactor.test.mjs
- useSourceBuilder
- service.py
- settings.vue
- sources/index.vue
- vscode-extension/package.json
- base.py
- request.py
- announce
- useHardwareEditor
- sourceBuilder.ts
- PluginView
- PluginDetailsDialog.vue
- json
- system_clock/web/Panel.vue
- downloads/main.py
- test_roadmap.py
- JsTransformEditor.vue
- pages/index.vue
- removeStep
- workflow.ts
- pinpilot.ts
- guide.ts
- compilerOptions
- .add_device
- development.py
- invalidate
- hardware.py
- setup.vue
- workflows.py
- ref
- check.mjs
- ai/web/Panel.vue
- AppMenu.vue
- AppDataGrid.vue
- PluginFields.vue
- PluginQuickControl.vue
- steps
- sdk.py
- gpiozero_factory.py
- JsonNode.vue
- dev-backend.sh
- AboutPinPilot.vue
- panels.mjs
- AiModelPicker.vue
- useWorkflowOutputs
- cpu_temperature/plugin.py
- InterfaceLED
- response_map.py
- extension.ts
- sources.py
- useWorkflowGraph
- ButtonDevice
- file_reader/plugin.py
- Context
- ScriptFilesEditor.vue
- PluginMarketplace.vue
- projects.py
- ActivityFeed.vue
- CredentialFormModal.vue
- AppDialog.vue
- driver
- PluginActionRunner.vue
- gpio.py
- action
- vue
- JsonTree.vue
- AnalogInput
- interface_drivers.py
- api/models.py
- PluginCapabilityFields.vue
- test_pico_mqtt.py
- Message
- WorkflowMqttSettings.vue
- useAppAccent.ts
- main.ts
- useSensorHistory
- EditorFileTabs.vue
- AppDropzone.vue
- error_message
- scripts
- hardware.py
- file_reader/web/Panel.vue
- dev-frontend.sh
- DriverRuntime
- useAppTheme.ts
- useGpioModeLabel
- StateMachineAction.vue
- run_test
- build-deb.sh
- install.sh
- pi-dev.sh
- source-panels.test.mjs
- redact
- CredentialPicker.vue
- HttpRequestLayout.vue
- v2.py
- ActivityLog
- useWorkflowHistory
- useWorkspaceNavigation
- detail.vue
- CredentialSettings.vue
- Element
- HttpJsonSource
- SharedI2cPins.vue
- work
- sqlite_database/plugin.py
- workflowEditor.ts
- ProjectTransfer.vue
- system_monitor/plugin.py
- AppModal.vue
- setup.js
- useWorkflowLabels
- initialize_database
- devices.ts
- coerce_options
- cpu_temperature/web/Panel.vue
- PluginPackageUpload.vue
- Package
- TwoFactorSettings.vue
- AppCheckbox.vue
- history.ts
- stateMachine.ts
- useHomeFavorites
- InterfaceOutput
- HardwareDeviceControls.vue
- WorkflowWebhookRequest.vue
- version.py
- AppToast.vue
- devDependencies
- diagnostics.vue
- DeviceFavoriteButton.vue
- AppSwitch.vue
- WorkflowStepRunDetails.vue
- HardwareDeviceDialog.vue
- WorkflowEditorHeader.vue
- WorkflowList.vue
- WorkflowRunHistory.vue
- ref_node_assert
- PinPilotStaticFiles
- WorkflowStepInputs.vue
- useSourcesWorkspace
- WorkflowStepOutput.vue
- HardwarePin.vue
- WorkflowWebhookDialog.vue
- WorkflowWorkspace.vue
- LEDDevice
- runPaletteItem
- AppTextarea.vue
- PluginControls.vue
- newId
- FieldMapper.vue
- AppInput.vue
- dropShownOutput
- run_python.py
- on_event
- WorkspaceCustomization.vue
- pluginPanelBuild.ts
- sendPanelMessage
- automations.vue
- utils/formatCode.ts
- Worker
- AppConfirmation.vue
- EmailClientApiTests
- LifespanTests
- PluginField.vue
- [[chapter]].vue
- WorkflowInputRow.vue
- driver
- EditorFileTab.vue
- PluginPanel.vue
- PicoCommandInput.vue
- pluginCapability.ts
- ShiftRegister
- install-pico-broker.sh
- AppearanceSettingField.vue
- CommandPaletteItem.vue
- CredentialRow.vue
- HardwareTopologyRow.vue
- HelpSearchResult.vue
- HistorySampleRow.vue
- ProjectDeviceMapping.vue
- SourceBuilderStepButton.vue
- TransformOutputRow.vue
- WorkflowLogEntry.vue
- WorkflowRevisionRow.vue
- WorkflowStepPickerOption.vue
- WorkflowTriggerGroup.vue
- PluginCatalogItem.vue
- system_clock/plugin.py
- FixtureHTTP
- WorkflowStepDialog.vue
- FUNDING.yml

## God Nodes (most connected - your core abstractions)
1. `connect()` - 126 edges
2. `statement()` - 102 edges
3. `useWorkflowEditor()` - 91 edges
4. `Workflows` - 63 edges
5. `HardwareInterfaceTests` - 57 edges
6. `HardwareManager` - 55 edges
7. `vue` - 54 edges
8. `PluginV2Tests` - 49 edges
9. `StateMachines` - 42 edges
10. `initialize_database()` - 42 edges

## Surprising Connections (you probably didn't know these)
- `run()` --calls--> `operation`  [INFERRED]
  backend/plugins/data_sources/sqlite_database/web/Panel.vue → frontend/app/components/application/PluginActionRunner.vue
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/cpu_temperature/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/file_reader/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/system_clock/web/Panel.vue → frontend/app/plugin-ui/index.ts
- `run()` --calls--> `sendPanelMessage()`  [INFERRED]
  backend/plugins/data_sources/ai/web/Panel.vue → frontend/app/plugin-ui/index.ts

## Import Cycles
- 2-file cycle: `backend/plugins/__init__.py -> backend/plugins/bundled.py -> backend/plugins/__init__.py`

## Communities (266 total, 84 thin omitted)

### Community 0 - "useWorkflowEditor"
Cohesion: 0.10
Nodes (23): useWorkflowEditor(), capabilities(), capability(), chooseAdd(), chooseAddOnBranch(), copySourceToWorkflow(), copyTriggerSource(), deviceActions() (+15 more)

### Community 1 - "state_machines.py"
Cohesion: 0.15
Nodes (14): Action, Condition, ConditionRule, Machine, PublishMachine, resolve(), binding(), SaveMachine (+6 more)

### Community 2 - "plugins.py"
Cohesion: 0.10
Nodes (16): copy_plugin(), develop_plugin(), install_archive(), install_package(), list_plugins(), marketplace_install(), marketplace_plugins(), plugin_asset() (+8 more)

### Community 3 - "setup.py"
Cohesion: 0.10
Nodes (16): main(), bootsel(), check_monitor(), Failure, lan(), ports(), provision(), mp() (+8 more)

### Community 4 - "with"
Cohesion: 0.06
Nodes (40): if, needs, permissions, secrets, uses, runs-on, steps, GH_TOKEN (+32 more)

### Community 5 - "driver_runtime.py"
Cohesion: 0.12
Nodes (9): ResultViewer, gpio_hooks(), open_device(), resolve(), manifest_spec(), source_hooks(), factory_for(), open_gpio_interface() (+1 more)

### Community 6 - "StateMachineWorkspace.vue"
Cohesion: 0.05
Nodes (39): { ask }, busy, current, details, devices, dirty, draft, draftIsPublished (+31 more)

### Community 8 - "InterfaceI2C"
Cohesion: 0.16
Nodes (3): InterfaceBusDevice, InterfaceI2C, InterfaceSPI

### Community 10 - "RoadmapTests"
Cohesion: 0.16
Nodes (4): RoadmapTests, check_blocked(), action(), present()

### Community 11 - "AppCodeEditor.vue"
Cohesion: 0.10
Nodes (19): code, configuration, formatError, formatting, highlighting, host, props, @codemirror/lang-javascript@^6.2.5 (+11 more)

### Community 12 - "PluginV2Tests"
Cohesion: 0.06
Nodes (30): check(), marketplace_bundled(), marketplace_repair(), repair(), activate_recovery(), activation(), active_location(), installed_update() (+22 more)

### Community 13 - "Panel.vue"
Cohesion: 0.06
Nodes (29): applied, available, backups, busy, collectionName, collectionOpen, collections, confirmation (+21 more)

### Community 14 - "connect"
Cohesion: 0.06
Nodes (29): delete_device(), receive_webhook(), webhook_credentials(), Publish, numeric(), TimedTriggers, trigger_config(), validate_threshold() (+21 more)

### Community 15 - "AppSelect.vue"
Cohesion: 0.10
Nodes (27): model, name, active, choose(), closeMenu(), emit, enabledOptions, floating (+19 more)

### Community 16 - "execution.py"
Cohesion: 0.11
Nodes (28): execute_run(), report_step(), run_merges(), visit(), resolve(), resolve_input(), ancestors(), walk() (+20 more)

### Community 19 - "time"
Cohesion: 0.16
Nodes (17): auth_session(), login(), logout(), manage_two_factor(), set_session_cookie(), setup(), two_factor_status(), create_session() (+9 more)

### Community 20 - "FileLoggerRuntime"
Cohesion: 0.12
Nodes (8): _as_text(), create_file_logger(), _default_log_path(), FileLoggerRuntime, _number(), preview(), _resolve_path(), _SafeFields

### Community 21 - "WorkflowOutputPin.vue"
Cohesion: 0.10
Nodes (24): canEdit, canPin, canUseTemplate, close(), codeEditor, {
  draft,
  busy,
  stepMap,
  displayedResults,
  declaredOutput,
  pinOutput,
  unpinOutput,
}, editing, eligible (+16 more)

### Community 22 - "default.vue"
Cohesion: 0.07
Nodes (24): activeId, activePaletteItem, appMark, filteredPalette, { gpioModeLabel }, hardwareCount, nav, navCounts (+16 more)

### Community 23 - "frontend/package.json"
Cohesion: 0.08
Nodes (34): dependencies, codemirror@^6.0.2, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-css@^6.3.1, @codemirror/lang-html@^6.4.12, @codemirror/lang-json@^6.0.2, @codemirror/lang-vue@^0.1.3 (+26 more)

### Community 24 - "file_logger/web/Panel.vue"
Cohesion: 0.09
Nodes (21): available, busy, clear(), completed, confirming, disabled, error, level (+13 more)

### Community 25 - "http_json/web/Panel.vue"
Cohesion: 0.09
Nodes (20): available, bearerCredential, busy, completed, disabled, error, formats, json() (+12 more)

### Community 26 - "result_viewer/web/Panel.vue"
Cohesion: 0.09
Nodes (19): available, busy, completed, disabled, error, json(), { locale, t }, mode (+11 more)

### Community 27 - "StateMachines"
Cohesion: 0.14
Nodes (11): Event, history_payload(), Preview, public(), row_for(), sql(), StateMachines, deliver() (+3 more)

### Community 28 - "WorkflowValue.vue"
Cohesion: 0.08
Nodes (32): drop(), add(), applyBinding(), availableName(), binding, canBuild, containsBinding(), currentBindingLabel (+24 more)

### Community 29 - "pathlib"
Cohesion: 0.08
Nodes (21): webhook_token(), api_request(), prompt_password(), run_admin(), run_service(), create_first_admin(), hash_password(), require_user() (+13 more)

### Community 30 - "test_response_map.py"
Cohesion: 0.17
Nodes (18): normalise_fields(), resolve_fields(), configured_outputs(), check(), check_raises(), main(), test_array_fanout(), test_build_ports() (+10 more)

### Community 31 - "broker.py"
Cohesion: 0.12
Nodes (18): install_pico_broker(), brew_paths(), configure(), container(), detect(), homebrew(), linux_request(), run() (+10 more)

### Community 32 - "index.ts"
Cohesion: 0.07
Nodes (12): emit, open, range, element, applyTheme(), installedFonts, onPanelMessage(), receive() (+4 more)

### Community 33 - "JsCodeEditor.vue"
Cohesion: 0.09
Nodes (18): canFormat, code, completeJsonValue(), configuration, external, formatError, formatLabel, formatLabels (+10 more)

### Community 34 - "FakeIMAP"
Cohesion: 0.07
Nodes (4): EmailClientPluginTests, FakeIMAP, FakeSMTP, RecordingContext

### Community 35 - "WorkflowOutput.vue"
Cohesion: 0.17
Nodes (12): drag(), emit, entries, expanded, isObject, label, path, props (+4 more)

### Community 36 - "HardwarePinout.vue"
Cohesion: 0.12
Nodes (16): capabilityRole(), connectedRoles, dual, emit, endpointPins, labelledHeader, live, monitorStatus (+8 more)

### Community 37 - "hardware_protocols.py"
Cohesion: 0.08
Nodes (10): _encode_len(), MQTTClient, MQTTException, release_gpio_pins(), byte_data(), HardwareProtocols, integer(), mock_transaction() (+2 more)

### Community 38 - "AppButton.vue"
Cohesion: 0.06
Nodes (19): element, element, path, paths, props, count, page, props (+11 more)

### Community 39 - "preview.cjs"
Cohesion: 0.09
Nodes (14): assert, commands, context(), disposable(), fs, Module, os, panels (+6 more)

### Community 41 - "script_source/plugin.py"
Cohesion: 0.16
Nodes (13): node_executable(), run_node(), open_device(), preview(), resolve(), run(), script_files(), script_source() (+5 more)

### Community 42 - "Workflows"
Cohesion: 0.09
Nodes (6): machine_device_ids(), Workflows, deliver(), WorkflowControlsTests, device_ids(), sample_burst()

### Community 44 - "HardwareWiring.vue"
Cohesion: 0.10
Nodes (27): attachedPins(), childrenByParent, chip(), configuredPins(), emit, interfacePinControls(), props, selected (+19 more)

### Community 45 - "WorkflowCanvas.vue"
Cohesion: 0.06
Nodes (51): { confirmation, finish }, route, armedInput, begin(), { branchOptions }, camera, CanvasNode, commitMove() (+43 more)

### Community 46 - "refactor.test.mjs"
Cohesion: 0.05
Nodes (21): {
  draft,
  selected,
  busy,
  sourceBuilder,
  label,
  parentBranches,
  actionOptions,
  changeBranch,
  setCapability,
  usesPluginForm,
  sharedSourceSettings,
  copySourceToWorkflow,
  selectedSource,
  currentDefinition,
  currentDevice,
  stepOutput,
  inputFields,
  stepInputErrors,
  bindingChoices,
  picked,
  bindingLabel,
  pluginInputSample,
  canTestStep,
  setInput,
  runSelectedStep,
  instanceSettingsPending,
  sourceSaved,
  comparisonEditor,
  recordingReading,
  hasGapOnPath,
  invalidFields,
  invalidMerges,
  pluginSettingsBlockRun,
  conditionModes,
  setConditionMode,
  allowShownOutputDrop,
  dropShownOutput,
  shownBinding,
  bindingKey,
  javascriptCondition,
  sharedValueCondition,
  comparisonRows,
  invalidate,
  removeCase,
  removeRule,
  comparisonOptions,
  groupedCondition,
  caseCondition,
  addRule,
  addCase,
  inspecting,
  expandedFields,
  needsValue,
  setInputExpanded,
  removeField,
  capability,
  scriptedStep,
  transformStep,
  conditionBinding,
  conditionSource,
  inputSourceLabel,
  pathLabel,
  conditionValueType,
  conditionMissingSources,
  fieldName,
  addField,
}, {
  draft,
  current,
  pickerOpen,
  triggerSourceToCreate,
  stage,
  pickerCategory,
  backToPickerCategories,
  dismissWorkflowDialog,
  addAt,
  choosingTrigger,
  triggerChoiceLabel,
  stepMap,
  label,
  busy,
  review,
  trigger,
  pickerSearch,
  triggerGroups,
  triggerChoice,
  selectTriggerDevice,
  matchingReadingSourceTypes,
  workflowIcon,
  triggerDevices,
  triggerName,
  triggerEvents,
  triggerEvent,
  sampledReading,
  selectedEvent,
  triggerSettings,
  setScheduleMode,
  scheduleAmount,
  scheduleUnits,
  scheduleUnit,
  weekdays,
  thresholdSourceTypes,
  thresholdDevice,
  thresholdDevices,
  sourceScopeLabel,
  thresholdPorts,
  selectedThresholdPort,
  thresholdInterface,
  continuousThresholdInterval,
  webhookTrigger,
  webhookDetailsOpen,
  chosenTriggerSource,
  isSharedSource,
  copyTriggerSource,
  triggerSourceChanged,
  triggerChoiceReady,
  triggerConsumers,
  triggerReady,
  manualTrigger,
  subworkflowDefaultsText,
  triggerChanged,
  showSampleEditor,
  specialTriggerSet,
  applyTrigger,
  pickerCategoryId,
  addBranches,
  newRoute,
  insertStep,
  visiblePickerSections,
  openPickerCategory,
  pickerHeading,
  pickerInput,
}, {
  openEdit: editThresholdInterface,
  deviceModalOpen: hardwareDialogOpen,
}, emit, Option, pluginError(), usePluginCatalog(), installPlugin() (+13 more)

### Community 47 - "useSourceBuilder"
Cohesion: 0.05
Nodes (35): bounds, edges, emit, expandButton, expanded, keyboard(), move(), panning (+27 more)

### Community 48 - "service.py"
Cohesion: 0.15
Nodes (24): bus_transaction(), checked_device_name(), control_output(), create_device(), devices(), ensure_result_viewer(), execute_device_action(), pico_discovery() (+16 more)

### Community 49 - "settings.vue"
Cohesion: 0.08
Nodes (24): accent, accents, activeSection, appearance, appearanceFields, boardConflict, boardError, boardModelOptions (+16 more)

### Community 51 - "vscode-extension/package.json"
Cohesion: 0.06
Nodes (36): esbuild, @types/node, @types/vscode, typescript, @vscode/vsce, components, indexURL, activationEvents (+28 more)

### Community 52 - "base.py"
Cohesion: 0.11
Nodes (19): action(), ActionSpec, _Capability, DeviceDefinition, DeviceDirection, DeviceInterface, event(), EventSpec (+11 more)

### Community 53 - "request.py"
Cohesion: 0.16
Nodes (10): encode_body(), request_with_inputs(), preview(), extract_paths(), _json_option(), redact_response(), request_options(), request_sample() (+2 more)

### Community 54 - "announce"
Cohesion: 0.21
Nodes (17): announce(), discardDraft(), explain(), latestTriggerReading(), parseSample(), publish(), removeWorkflow(), requestWork() (+9 more)

### Community 55 - "useHardwareEditor"
Cohesion: 0.06
Nodes (50): { ask }, diagnostics, Discovery, error, events, info, installBroker(), installed (+42 more)

### Community 56 - "sourceBuilder.ts"
Cohesion: 0.21
Nodes (11): emit, props, {
  requestClose,
  hasScriptEditor,
  isHttp,
  httpSteps,
  step,
  canAdvance,
  advanceHint,
  message,
  messageLevel,
  previewError,
  options,
  fieldByName,
  actionBinding,
  actionText,
  textInput,
  workflowOnly,
  setHttpCredential,
  savedRequestValue,
  bodyFormat,
  workflowBodyFormat,
  bodyText,
  setBody,
  name,
  duplicateName,
  canTest,
  previewLoading,
  testRequest,
  preview,
  dirty,
  canSave,
  busy,
  testWorkflowRequest,
  fields,
  mappedPaths,
  addFieldFromTree,
  livePorts,
  fieldErrors,
  transformPorts,
  transformPending,
  invalidTransformNames,
  publishedPorts,
  portPreview,
  publishedCount,
  reviewRequestValue,
  pinCount,
  pins,
  fixedPins,
  validPanel,
  hasSetupFields,
  schema,
  isAi,
  actionPrompt,
  runtimeStatus,
  otherActionFields,
  testSource,
  genericPreview,
  genericPorts,
  portType,
  declaredOutputs,
  previousStep,
  isLastStep,
  nextStep,
  nextLabel,
  configurationForm,
  save,
}, Device, DeviceDefinition, SourceBuilderEvents, SourceBuilderProps, Binding (+3 more)

### Community 57 - "PluginView"
Cohesion: 0.23
Nodes (3): activate(), PluginView, visit()

### Community 58 - "PluginDetailsDialog.vue"
Cohesion: 0.15
Nodes (12): capabilities, current, device, emit, isSharedI2c, kind, opened, outputs (+4 more)

### Community 59 - "json"
Cohesion: 0.04
Nodes (47): activate_package(), _cpu_times(), get_mqtt_settings(), health(), list_activity(), mqtt_settings(), read_mqtt_settings(), reset_mqtt_settings() (+39 more)

### Community 60 - "system_clock/web/Panel.vue"
Cohesion: 0.12
Nodes (13): available, busy, completed, disabled, error, { locale, t }, options, ports (+5 more)

### Community 61 - "downloads/main.py"
Cohesion: 0.07
Nodes (24): Database, after_reply(), board_command(), bounded_int(), byte_data(), clear_input(), clear_pwm(), diagnostics() (+16 more)

### Community 62 - "test_roadmap.py"
Cohesion: 0.23
Nodes (5): interval_seconds(), next_occurrence(), schedule_dates(), validate_schedule(), ScheduleClockTests

### Community 63 - "JsTransformEditor.vue"
Cohesion: 0.13
Nodes (14): code, codeEditor, duplicateName, emit, hasData, namedPorts, nameOverride(), outputNames (+6 more)

### Community 64 - "pages/index.vue"
Cohesion: 0.08
Nodes (25): activeWorkflows, deviceLink(), deviceProblems, devices, enabled, { favoriteIds, saveFavorites }, favorites, { gpioModeLabel } (+17 more)

### Community 65 - "removeStep"
Cohesion: 0.18
Nodes (14): applyTrigger(), clearWorkflow(), closeTriggerSourceBuilder(), dismissWorkflowDialog(), load(), loadWorkflowFromRoute(), removeCanvasStep(), removeStep() (+6 more)

### Community 66 - "workflow.ts"
Cohesion: 0.10
Nodes (15): capabilityIcons, ComparisonRule, ConditionMode, OutputPath, Route, stepIcons, StepKind, StepPosition (+7 more)

### Community 67 - "pinpilot.ts"
Cohesion: 0.09
Nodes (22): ActivityEntry, Board, DeviceControl, DeviceStatus, FieldMapping, HardwareInterface, HardwarePinConnection, HardwarePinState (+14 more)

### Community 68 - "guide.ts"
Cohesion: 0.17
Nodes (12): chapter(), Chapter, chapterGroups, chapters, codeLanguages, Heading, markdown, Passage (+4 more)

### Community 69 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, lib, module, moduleResolution, outDir, resolveJsonModule, rootDir (+5 more)

### Community 70 - ".add_device"
Cohesion: 0.12
Nodes (4): validate_pin_use(), HardwareManager, MotionSensorTests, PinAllocationTests

### Community 71 - "development.py"
Cohesion: 0.06
Nodes (15): project_import(), project_preview(), build(), check_path(), copy_package(), draft_files(), import_archive(), imported_draft() (+7 more)

### Community 72 - "invalidate"
Cohesion: 0.12
Nodes (14): addCase(), addRule(), canReconnect(), changeBranch(), invalidate(), reconnect(), removeCase(), removeField() (+6 more)

### Community 73 - "hardware.py"
Cohesion: 0.10
Nodes (11): board_info(), default_i2c_pins(), _dt_cells(), _dt_property(), _i2c_adapter_pins(), i2c_header_routes(), _match_model(), _read_model() (+3 more)

### Community 74 - "setup.vue"
Cohesion: 0.08
Nodes (20): usePinpilot(), appMark, busy, code, codeInput, error, password, store (+12 more)

### Community 75 - "workflows.py"
Cohesion: 0.21
Nodes (7): Case, Draft, Rule, SaveDraft, Step, StepPosition, TestRun

### Community 76 - "ref"
Cohesion: 0.04
Nodes (24): controls, emit, header, props, { t }, emit, emit, chart (+16 more)

### Community 77 - "check.mjs"
Cohesion: 0.25
Nodes (5): browser, components, listeners, { locale, t, stop }, sdk

### Community 78 - "ai/web/Panel.vue"
Cohesion: 0.10
Nodes (18): available, busy, completed, context, disabled, error, generate(), json() (+10 more)

### Community 79 - "AppMenu.vue"
Cohesion: 0.24
Nodes (10): actions(), close(), emit, id, menu, navigate(), open, props (+2 more)

### Community 80 - "AppDataGrid.vue"
Cohesion: 0.15
Nodes (12): cell(), columns, order, props, sorted, emit, props, resolvedColumns (+4 more)

### Community 81 - "PluginFields.vue"
Cohesion: 0.18
Nodes (10): editorLanguage(), errors, fieldId, model, props, set(), shown(), { t, locale } (+2 more)

### Community 82 - "PluginQuickControl.vue"
Cohesion: 0.10
Nodes (23): action, active, busy, error, execute(), fields, hold(), holdQueue (+15 more)

### Community 83 - "steps"
Cohesion: 0.06
Nodes (32): build-apt-repo.sh script, concurrency, cancel-in-progress, group, GH_TOKEN, PINPILOT_APT_SIGNING_KEY, name, url (+24 more)

### Community 84 - "sdk.py"
Cohesion: 0.27
Nodes (10): _BusPins, GPIOClaim, I2CClaim, MQTTClaim, OSClaim, _OSPins, PinState, PinStateSnapshot (+2 more)

### Community 85 - "gpiozero_factory.py"
Cohesion: 0.09
Nodes (12): ColorRememberingRGBLED, create_driver(), DimmableLED, create(), hex_rgb_channels(), invoke_driver(), MockBus, open_bus() (+4 more)

### Community 86 - "JsonNode.vue"
Cohesion: 0.14
Nodes (13): children, childWildcardBase, emit, expandable, isMapped, open, path, preview (+5 more)

### Community 87 - "dev-backend.sh"
Cohesion: 0.22
Nodes (7): PATH, PINPILOT_ENABLE_NODE_SCRIPTS, PINPILOT_ENABLE_PYTHON_SCRIPTS, PINPILOT_GPIO_MODE, PINPILOT_MQTT_HOST, PINPILOT_MQTT_PORT, dev-backend.sh script

### Community 88 - "AboutPinPilot.vue"
Cohesion: 0.18
Nodes (11): appMark, changelog, { data: health }, { data: releases, status: releasesStatus }, GitHubRelease, { locale }, markdown, releaseTag (+3 more)

### Community 89 - "panels.mjs"
Cohesion: 0.16
Nodes (11): buildBundledPanels(), bundled, bundledPanels(), compile(), frontend, panels(), publicPanels, watchBundledPanels() (+3 more)

### Community 90 - "AiModelPicker.vue"
Cohesion: 0.15
Nodes (11): canLoad, choices, error, loaded, loading, matches, model, models (+3 more)

### Community 91 - "useWorkflowOutputs"
Cohesion: 0.21
Nodes (16): edit(), Capability, Options, useWorkflowOutputs(), bindingLabel(), boundSample(), declaredOutput(), inputSourceLabel() (+8 more)

### Community 92 - "cpu_temperature/plugin.py"
Cohesion: 0.39
Nodes (3): CpuTemperatureSource, create_cpu_temperature(), preview()

### Community 94 - "response_map.py"
Cohesion: 0.17
Nodes (13): _as_text(), build_ports(), _coerce(), fields_from_options(), _is_valid_port_name(), legacy_fields(), MappingError, normalise_field() (+5 more)

### Community 95 - "extension.ts"
Cohesion: 0.17
Nodes (12): Files, Mode, panelExample(), PluginType, isPythonBindings(), isPythonIdentifier(), PluginDraft, pluginTemplate() (+4 more)

### Community 96 - "sources.py"
Cohesion: 0.21
Nodes (7): AiSource, create_ai(), list_models(), local_base_url(), preview(), provider_request(), AiCredentialTests

### Community 97 - "useWorkflowGraph"
Cohesion: 0.24
Nodes (10): Options, useWorkflowGraph(), ancestors(), collect(), containsInvalidBinding(), defaultOutputBinding(), loopScope(), mergeSourceOptions() (+2 more)

### Community 99 - "file_reader/plugin.py"
Cohesion: 0.43
Nodes (4): open_device(), preview(), read(), Reader

### Community 100 - "Context"
Cohesion: 0.21
Nodes (3): InterfaceEncoder, Context, InfraredReceiverTests

### Community 101 - "ScriptFilesEditor.vue"
Cohesion: 0.17
Nodes (8): activeFile, files, HelperFile, main, mainLabel, props, selected, { t }

### Community 102 - "PluginMarketplace.vue"
Cohesion: 0.09
Nodes (25): active, { ask }, bundledItems, busy, categories, category, error, install() (+17 more)

### Community 103 - "projects.py"
Cohesion: 0.18
Nodes (19): check_reference_cycles(), walk(), calls(), referenced_workflow(), validate_definition(), InterfaceBinding, resolve_binding(), get_device_definition() (+11 more)

### Community 104 - "ActivityFeed.vue"
Cohesion: 0.18
Nodes (7): counts, filter, filtered, { locale, t }, now, props, tick

### Community 105 - "CredentialFormModal.vue"
Cohesion: 0.22
Nodes (9): busy, emit, formTitle, message, name, props, save(), secret (+1 more)

### Community 106 - "AppDialog.vue"
Cohesion: 0.24
Nodes (9): backdrop(), close(), dialog, emit, open, props, dismiss(), emit (+1 more)

### Community 108 - "PluginActionRunner.vue"
Cohesion: 0.12
Nodes (14): busy, canRun, choices, inputs, message, operation, operations, props (+6 more)

### Community 109 - "gpio.py"
Cohesion: 0.24
Nodes (7): claim_developer_gpio(), expire_gpio_claim(), owned_gpio_claim(), read_developer_gpio(), release_developer_gpio(), write_developer_gpio(), GpioWrite

### Community 110 - "action"
Cohesion: 0.22
Nodes (21): action(), backup(), chooseCollection(), clear(), collectFields(), confirm(), continueCollection(), deleteRecord() (+13 more)

### Community 111 - "vue"
Cohesion: 0.10
Nodes (11): bytes(), metrics, number(), panel, uptime, id, open, failedSource (+3 more)

### Community 112 - "JsonTree.vue"
Cohesion: 0.22
Nodes (8): emit, expanded, pick(), props, rootEntries, rootPreview, rootType, { t }

### Community 114 - "interface_drivers.py"
Cohesion: 0.14
Nodes (4): EdgeStream, InterfaceMeasurement, InterfaceSwitch, open_device()

### Community 115 - "api/models.py"
Cohesion: 0.14
Nodes (16): AiModelsPayload, BoardSelection, BusTransaction, DeviceCommand, GpioClaim, HttpPreviewPayload, HttpResolvePayload, HttpTransformPayload (+8 more)

### Community 116 - "PluginCapabilityFields.vue"
Cohesion: 0.20
Nodes (10): describeType(), fields, formatValue(), props, rows, { t, locale }, typeLabels, visibleFields (+2 more)

### Community 117 - "test_pico_mqtt.py"
Cohesion: 0.16
Nodes (12): pico_firmware_status(), pico_options(), provision_pico(), report(), stream(), fingerprint(), key(), normalized() (+4 more)

### Community 119 - "WorkflowMqttSettings.vue"
Cohesion: 0.14
Nodes (17): apply(), broker, brokerIdentity(), busy, error, hasSavedPassword, load(), MqttSettings (+9 more)

### Community 120 - "useAppAccent.ts"
Cohesion: 0.50
Nodes (3): accentOptions, useAppAccent(), useAppMark()

### Community 121 - "main.ts"
Cohesion: 0.12
Nodes (17): generatedPanel(), fields(), api, componentSelect, files, initialize(), localizedDevice(), render() (+9 more)

### Community 122 - "useSensorHistory"
Cohesion: 0.22
Nodes (9): useSensorHistory(), date(), deleteReadings(), previewResult(), refresh(), refreshHistory(), sampleDate(), setRecording() (+1 more)

### Community 123 - "EditorFileTabs.vue"
Cohesion: 0.29
Nodes (6): emit, fileKeys, finishRename(), props, renaming, selected

### Community 124 - "AppDropzone.vue"
Cohesion: 0.32
Nodes (6): dragging, drop(), emit, props, change(), emit

### Community 125 - "error_message"
Cohesion: 0.42
Nodes (7): pin_states(), main(), access(), invoke(), notify(), respond(), send()

### Community 126 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:plugin-panel, build:plugin-ui, dev, prebuild, predev, preview

### Community 127 - "hardware.py"
Cohesion: 0.20
Nodes (5): connected_definition(), exchange_pin_reading(), InterfacePinSnapshot, PinReading, validate_pin_snapshot()

### Community 128 - "file_reader/web/Panel.vue"
Cohesion: 0.12
Nodes (13): available, busy, completed, disabled, error, { locale, t }, options, ports (+5 more)

### Community 130 - "DriverRuntime"
Cohesion: 0.23
Nodes (4): DriverRuntime, handle(), open_device(), ErrorReportingTests

### Community 133 - "StateMachineAction.vue"
Cohesion: 0.18
Nodes (10): action, emit, error, input(), invalid, options, props, selected (+2 more)

### Community 137 - "run_test"
Cohesion: 0.18
Nodes (9): DraftAsset, DraftConfiguration, DraftFiles, DraftTest, run_test(), callback(), resolve(), validate() (+1 more)

### Community 146 - "source-panels.test.mjs"
Cohesion: 0.14
Nodes (11): errors, open(), plugins, publicRoot, roots, send(), server, sources (+3 more)

### Community 147 - "redact"
Cohesion: 0.25
Nodes (4): redact(), clean(), collect(), Instance

### Community 148 - "CredentialPicker.vue"
Cohesion: 0.25
Nodes (6): { data, status, refresh }, formOpen, model, options, props, { t }

### Community 150 - "HttpRequestLayout.vue"
Cohesion: 0.33
Nodes (5): auth, authOptions, method, methods, { t }

### Community 154 - "v2.py"
Cohesion: 0.13
Nodes (20): action_inputs(), attribution(), _control_specs(), _field_spec(), _field_specs(), field_value(), fields(), _https_url() (+12 more)

### Community 157 - "useWorkspaceNavigation"
Cohesion: 0.36
Nodes (9): defaultNavigation(), NavigationPreferences, useWorkspaceNavigation(), loadNavigation(), resetNavigation(), savedLinkIds(), saveNavigation(), storageKey() (+1 more)

### Community 158 - "detail.vue"
Cohesion: 0.22
Nodes (8): definition, device, editing, outputs, route, sourcePanel, store, { t }

### Community 159 - "CredentialSettings.vue"
Cohesion: 0.18
Nodes (8): { ask }, busy, Credential, { data, status, refresh }, editing, formOpen, message, { t }

### Community 160 - "Element"
Cohesion: 0.20
Nodes (3): Element, mount(), renderer

### Community 161 - "HttpJsonSource"
Cohesion: 0.20
Nodes (5): port_definitions(), create_http_json(), dynamic_outputs(), HttpJsonSource, HttpSourceValidationTests

### Community 162 - "SharedI2cPins.vue"
Cohesion: 0.25
Nodes (7): lines, pins, props, signals, store, wires, usesPin()

### Community 163 - "work"
Cohesion: 0.21
Nodes (13): remove(), command(), create(), inspectRun(), loadMachineFromRoute(), machineLocation(), publish(), refresh() (+5 more)

### Community 164 - "sqlite_database/plugin.py"
Cohesion: 0.33
Nodes (7): checked_key(), encode(), filter_clause(), now(), open_device(), record(), resolve()

### Community 165 - "workflowEditor.ts"
Cohesion: 0.33
Nodes (4): Focusable, WorkflowReplay, WorkflowRevision, WorkflowStage

### Community 166 - "ProjectTransfer.vue"
Cohesion: 0.12
Nodes (18): { ask }, busy, download(), error, exportError, mapping, message, pins (+10 more)

### Community 167 - "system_monitor/plugin.py"
Cohesion: 0.43
Nodes (4): cpu_ticks(), open_device(), preview(), SystemMonitor

### Community 168 - "AppModal.vue"
Cohesion: 0.27
Nodes (10): activate(), blockedRoots, deactivate(), emit, handleKey(), modalStack, overlay, panel (+2 more)

### Community 169 - "setup.js"
Cohesion: 0.40
Nodes (3): display, settings, text

### Community 170 - "useWorkflowLabels"
Cohesion: 0.24
Nodes (8): placed, usesSharedValue(), useWorkflowLabels(), branchLabel(), branchOptions(), canvasLayout(), measure(), place()

### Community 171 - "initialize_database"
Cohesion: 0.06
Nodes (18): main(), positive_timeout(), main(), requirement_files(), main(), totp(), initialize_database(), migrate_http_reference() (+10 more)

### Community 172 - "devices.ts"
Cohesion: 0.15
Nodes (23): recordingCount, sourceCount, hardware, sources, definitionFor(), excludeUnusedWorkflowDevices(), exportedDevicePorts(), isSource() (+15 more)

### Community 174 - "cpu_temperature/web/Panel.vue"
Cohesion: 0.12
Nodes (15): available, busy, completed, disabled, error, formatted, { locale, t }, options (+7 more)

### Community 175 - "PluginPackageUpload.vue"
Cohesion: 0.50
Nodes (4): emit, pluginFile, props, submit()

### Community 176 - "Package"
Cohesion: 0.09
Nodes (15): DevicePlugin, compatibility_error(), configuration_options(), _localized_text(), _pin_ui(), _status_output(), _status_spec(), declarations() (+7 more)

### Community 177 - "TwoFactorSettings.vue"
Cohesion: 0.17
Nodes (10): action, busy, code, { data, status, refresh }, enrollment, message, password, recoveryCodes (+2 more)

### Community 178 - "AppCheckbox.vue"
Cohesion: 0.33
Nodes (4): model, props, value, selected

### Community 181 - "history.ts"
Cohesion: 0.50
Nodes (3): History, RecordingSettings, Sample

### Community 182 - "stateMachine.ts"
Cohesion: 0.20
Nodes (9): Machine, MachineAction, MachineAttempt, MachineCondition, MachineDraft, MachineRevision, MachineRule, MachineState (+1 more)

### Community 183 - "useHomeFavorites"
Cohesion: 0.48
Nodes (6): useHomeFavorites(), load(), saveFavorites(), storageKey(), toggleFavorite(), moveFavorite()

### Community 186 - "HardwareDeviceControls.vue"
Cohesion: 0.40
Nodes (4): definition, props, status, { t, locale }

### Community 187 - "WorkflowWebhookRequest.vue"
Cohesion: 0.50
Nodes (3): exampleRequest, props, urlId

### Community 189 - "version.py"
Cohesion: 0.60
Nodes (3): _app_version(), _git_output(), _release_version()

### Community 190 - "AppToast.vue"
Cohesion: 0.50
Nodes (4): close(), emit, open, props

### Community 191 - "devDependencies"
Cohesion: 0.20
Nodes (4): [source, resultFile, errorFile, maxResultChars], sourceUrl, vite@^8.3.5, vite

### Community 195 - "diagnostics.vue"
Cohesion: 0.09
Nodes (20): error, hasOlder, level, loadingOlder, { locale, t }, LogEntry, logger, loggers (+12 more)

### Community 196 - "DeviceFavoriteButton.vue"
Cohesion: 0.50
Nodes (3): { favoriteIds, toggleFavorite }, props, selected

### Community 198 - "WorkflowStepRunDetails.vue"
Cohesion: 0.29
Nodes (5): child, childError, emit, props, { t }

### Community 203 - "ref_node_assert"
Cohesion: 0.20
Nodes (8): docs, kind, props, submit(), submit(), selectBoard(), apiErrorMessage(), errorHelpKind()

### Community 208 - "HardwarePin.vue"
Cohesion: 0.29
Nodes (5): emit, liveLabel, props, readingSource, { t }

### Community 214 - "runPaletteItem"
Cohesion: 0.22
Nodes (8): activePaletteId, closePalette(), onGlobalKey(), onPaletteKey(), openPalette(), PaletteItem, paletteOptionId(), runPaletteItem()

### Community 215 - "AppTextarea.vue"
Cohesion: 0.33
Nodes (5): element, id, model, props, value

### Community 216 - "PluginControls.vue"
Cohesion: 0.33
Nodes (5): hasActions, headingId, open, props, runner

### Community 217 - "newId"
Cohesion: 0.67
Nodes (3): addState(), addTransition(), newId()

### Community 218 - "FieldMapper.vue"
Cohesion: 0.19
Nodes (11): add(), duplicateNames, emit, props, reduceOptions, remove(), rowKey(), rowKeys (+3 more)

### Community 219 - "AppInput.vue"
Cohesion: 0.33
Nodes (5): element, id, [model, modifiers], props, value

### Community 220 - "dropShownOutput"
Cohesion: 0.33
Nodes (6): addField(), allowShownOutputDrop(), canDropShownOutput(), dropShownOutput(), pickOutput(), setInput()

### Community 223 - "WorkspaceCustomization.vue"
Cohesion: 0.33
Nodes (5): homeOptions, moveLink(), { preferences, orderedLinks, saveNavigation, resetNavigation }, setVisible(), { t }

### Community 224 - "pluginPanelBuild.ts"
Cohesion: 0.28
Nodes (7): PluginDraftFile, buildPanel(), buildPluginPanel(), Files, resolveFile(), mediaTypes, pluginPanelPreview()

### Community 226 - "sendPanelMessage"
Cohesion: 0.40
Nodes (5): run(), run(), request(), run(), sendPanelMessage()

### Community 227 - "automations.vue"
Cohesion: 0.14
Nodes (12): emit, emit, automationTab, automationTabs, normalizeAutomationUrl(), route, router, { t } (+4 more)

### Community 228 - "utils/formatCode.ts"
Cohesion: 0.13
Nodes (10): formatCode(), format(), FormatterWindow, formatCode(), @astral-sh/ruff-wasm-web@0.17.6, @babel/generator@^7.29.8, @babel/parser@^7.29.11, @astral-sh/ruff-wasm-web (+2 more)

### Community 234 - "PluginField.vue"
Cohesion: 0.50
Nodes (4): changeItem(), emit, items, props

### Community 238 - "[[chapter]].vue"
Cohesion: 0.15
Nodes (11): searchGuide(), appMark, article, chapter, query, results, route, searching (+3 more)

### Community 239 - "WorkflowInputRow.vue"
Cohesion: 0.33
Nodes (4): editorRevision, emit, model, props

### Community 240 - "driver"
Cohesion: 0.12
Nodes (6): driver(), _FakeContext, FTPPluginTests, MonitorSourcesTests, MPU6050Tests, RC522Tests

### Community 243 - "EditorFileTab.vue"
Cohesion: 0.50
Nodes (3): emit, filename, props

### Community 244 - "PluginPanel.vue"
Cohesion: 0.06
Nodes (35): accent, appearance, appMark, font, { localeProperties, t }, savedAccent, savedAppearance, savedTheme (+27 more)

### Community 245 - "PicoCommandInput.vue"
Cohesion: 0.40
Nodes (3): failed, inputs, props

### Community 246 - "pluginCapability.ts"
Cohesion: 0.67
Nodes (3): CapabilityField, CapabilityValue, PluginFieldDefinition

### Community 270 - "system_clock/plugin.py"
Cohesion: 0.39
Nodes (3): ClockSource, create_clock(), preview()

### Community 296 - "WorkflowStepDialog.vue"
Cohesion: 0.15
Nodes (11): canNavigate, docked, {
  draft,
  current,
  workflowDialogOpen,
  stage,
  dismissWorkflowDialog,
  selected,
  label,
  currentDevice,
  selectedSource,
  currentSource,
  sharedSourceSettings,
  busy,
  sourceBuilder,
  pluginSettingsBlockRun,
  canTestStep,
  runSelectedStep,
  message,
  stepProgress,
  selectedId,
  error,
  sampleReady,
  trigger,
  sampleOutput,
  webhookReceipt,
  canUseWebhookSample,
  useWebhookSample,
  showSampleEditor,
  sampleText,
  samplePlaceholder,
  invalidate,
  run,
  review,
  instanceSettingsPending,
  removeStep,
  openDefaultInputs,
  nextSteps,
  openStep,
  nextStepOptions,
  dirty,
  needsSourceSave,
  save,
  usesPluginForm,
  dialogHeading,
}, expanded, pane, panes, split, testStep() (+3 more)

### Community 298 - "FUNDING.yml"
Cohesion: 0.50
Nodes (3): buy_me_a_coffee, github, patreon

## Knowledge Gaps
- **7 isolated node(s):** `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_GPIO_MODE` (+2 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1835 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **84 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vue` connect `vue` to `file_reader/web/Panel.vue`, `AppCodeEditor.vue`, `Panel.vue`, `AppSelect.vue`, `frontend/package.json`, `file_logger/web/Panel.vue`, `http_json/web/Panel.vue`, `result_viewer/web/Panel.vue`, `useWorkflowHistory`, `index.ts`, `AppButton.vue`, `AppModal.vue`, `cpu_temperature/web/Panel.vue`, `refactor.test.mjs`, `AppCheckbox.vue`, `useHardwareEditor`, `system_clock/web/Panel.vue`, `AppToast.vue`, `ai/web/Panel.vue`, `AppMenu.vue`, `AppDataGrid.vue`, `PluginFields.vue`, `AppTextarea.vue`, `AppInput.vue`, `useWorkflowOutputs`, `pluginPanelBuild.ts`, `useWorkflowGraph`, `AppDialog.vue`, `AppDropzone.vue`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 62 inferred relationships involving `useWorkflowEditor()` (e.g. with `addCase()` and `addField()`) actually correct?**
  _`useWorkflowEditor()` has 62 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NUXT_DEV_BACKEND_URL`, `PATH`, `PINPILOT_ENABLE_NODE_SCRIPTS` to the rest of the system?**
  _7 weakly-connected nodes found - possible missing edges._
- **Should `useWorkflowEditor` be split into smaller, more focused modules?**
  _Cohesion score 0.10160427807486631 - nodes in this community are weakly interconnected._
- **Why does `useWorkflowEditor()` connect `useWorkflowEditor` to `removeStep`, `invalidate`, `WorkflowStepDialog.vue`, `refactor.test.mjs`, `WorkflowOutputPin.vue`, `announce`, `dropShownOutput`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `plugins.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09682539682539683 - nodes in this community are weakly interconnected._
- **Why does `connect()` connect `connect` to `sources.py`, `state_machines.py`, `plugins.py`, `projects.py`, `development.py`, `json`, `Workflows`, `initialize_database`, `PluginV2Tests`, `RoadmapTests`, `service.py`, `execution.py`, `time`, `test_pico_mqtt.py`, `StateMachines`, `pathlib`, `test_roadmap.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._