<template>
  <Teleport to="#teleports">
    <Transition name="modal" appear>
      <slot />
    </Transition>
  </Teleport>
</template>
