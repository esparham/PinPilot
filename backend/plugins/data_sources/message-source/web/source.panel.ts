import Panel from './source.vue'
const { Vue, AppButton, AppText, onPanelMessage } = globalThis.PinPilotUI
onPanelMessage()
Vue.createApp(Panel).component('AppButton', AppButton).component('AppText', AppText).mount('#panel')
