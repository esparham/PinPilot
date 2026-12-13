<template>
  <Teleport to="body">
    <Transition name="modal" appear>
      <slot />
    </Transition>
  </Teleport>
</template>
