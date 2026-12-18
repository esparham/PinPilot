<template>
    <p>Source</p>
    <AppText as="h1" variant="heading">{{ label }}</AppText>
    <AppButton @click="count++">{{ count }}</AppButton>
</template>
<script setup>
import { ref } from "vue"
const count = ref(0)
const label = "Message source"
</script>
