<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { api, type ApiResult } from '../api/client'
import { useConfirm } from '../composables/useConfirm'
import { useToast } from '../composables/useToast'
import ListPageLayout from '../components/ListPageLayout.vue'
import PaginationControls from '../components/PaginationControls.vue'

const query = ref('')
const page = ref(1)
const pageSize = ref(5)
const checking = ref(false)
const rows = ref(Array.from({ length: 18 }, (_, index) => ({
  id: index + 1, name: `示例项目 ${String(index + 1).padStart(2, '0')}`,
  owner: ['产品团队', '研发团队', '运营团队'][index % 3],
  status: index % 3 ? '进行中' : '已完成', updated: '2026-01-01'
})))
const filtered = computed(() => rows.value.filter(row => row.name.includes(query.value.trim())))
const visible = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))
watch(query, () => { page.value = 1 })

async function remove(id: number) {
  if (!await useConfirm('确定删除这个示例项目吗？')) return
  rows.value = rows.value.filter(row => row.id !== id)
  page.value = Math.max(1, Math.min(page.value, Math.ceil(filtered.value.length / pageSize.value)))
  useToast().success('示例项目已删除')
}

async function checkHealth() {
  checking.value = true
  try {
    await api.get<ApiResult<{ status: string }>>('/health')
    useToast().success('服务运行正常')
  } catch {
    // The request interceptor already logged and displayed this failure.
  } finally {
    checking.value = false
  }
}
</script>

<template>
  <ListPageLayout>
    <template #title>项目列表</template>
    <template #description>统一的列表、筛选与操作反馈，让日常工作更清晰。</template>
    <template #actions><el-button type="primary" :loading="checking" @click="checkHealth">检查服务</el-button></template>
    <template #toolbar>
      <el-input v-model="query" placeholder="搜索项目名称" aria-label="搜索项目名称" clearable class="search-input" />
      <span class="muted">共 {{ filtered.length }} 个项目</span>
    </template>
    <el-table :data="visible" row-key="id" empty-text="没有匹配的项目">
      <el-table-column prop="name" label="项目名称" min-width="180" />
      <el-table-column prop="owner" label="负责人" min-width="120" />
      <el-table-column label="状态" min-width="100"><template #default="{ row }"><el-tag :type="row.status === '已完成' ? 'success' : 'primary'">{{ row.status }}</el-tag></template></el-table-column>
      <el-table-column prop="updated" label="更新时间" min-width="130" />
      <el-table-column label="操作" width="90" fixed="right"><template #default="{ row }"><el-button type="danger" link :aria-label="`删除${row.name}`" @click="remove(row.id)">删除</el-button></template></el-table-column>
    </el-table>
    <template #footer><PaginationControls v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" /></template>
  </ListPageLayout>
</template>
