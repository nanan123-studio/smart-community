<script setup lang="ts">
import { computed } from 'vue'
import { reviewLabels, statusLabels, type RequestStatus } from '../../../shared/contracts'
const props=defineProps<{status:string}>()
const label=computed(()=>statusLabels[props.status as RequestStatus] || reviewLabels[props.status] || props.status)
</script>
<template><span class="status-pill" :class="status">{{ label }}</span></template>
