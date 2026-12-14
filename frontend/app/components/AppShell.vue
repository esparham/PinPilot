<template>
  <div class="app-shell">
    <header v-if="$slots.header"><slot name="header" /></header>
    <div v-if="$slots.sidebar" class="app-shell-body">
      <div><slot name="sidebar" /></div>
      <div class="app-shell-content"><slot /></div>
    </div>
    <slot v-else />
    <footer v-if="$slots.footer"><slot name="footer" /></footer>
  </div>
</template>
