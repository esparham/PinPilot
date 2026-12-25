<!-- Keep the transition outside the modal’s v-if so parent-driven removal can animate. -->
<template>
  <Teleport to="#teleports">
    <Transition name="modal" appear>
      <slot />
    </Transition>
  </Teleport>
</template>
