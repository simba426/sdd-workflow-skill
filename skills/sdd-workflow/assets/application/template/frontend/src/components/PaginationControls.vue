<script setup lang="ts">
defineProps<{ page: number; pageSize: number; total: number }>()
const emit = defineEmits<{ 'update:page': [number]; 'update:pageSize': [number] }>()
</script>

<template>
  <el-pagination :current-page="page" :page-size="pageSize" :total="total" :page-sizes="[5, 10, 20]"
    layout="total, sizes, prev, pager, next" :pager-count="5"
    @update:current-page="emit('update:page', $event)"
    @update:page-size="emit('update:pageSize', $event); emit('update:page', 1)" />
</template>
