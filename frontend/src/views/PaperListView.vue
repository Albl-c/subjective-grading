<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>我的试卷评阅</span>
        <el-button type="primary" @click="goCreate">创建试卷评阅</el-button>
      </div>
    </template>
    <el-table v-loading="loading" :data="papers" stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" />
      <el-table-column label="题目数" width="100">
        <template #default="{ row }">{{ row.questions?.length ?? 0 }}</template>
      </el-table-column>
      <el-table-column label="操作" width="220">
        <template #default="{ row }">
          <el-button type="warning" link @click="goSetup(row.id)">编辑试卷</el-button>
          <el-button type="primary" link @click="goImport(row.id)">导入答卷</el-button>
          <el-button type="success" link @click="goResults(row.id)">查看成绩</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-collapse v-if="papers.length" style="margin-top: 16px">
      <el-collapse-item v-for="p in papers" :key="p.id" :title="`${p.title} — 题目明细`" :name="p.id">
        <el-table :data="p.questions" size="small">
          <el-table-column prop="number" label="题号" width="80" />
          <el-table-column prop="stem" label="题干" show-overflow-tooltip />
          <el-table-column prop="full_score" label="满分" width="80" />
        </el-table>
      </el-collapse-item>
    </el-collapse>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { listPapers } from '@/api/papers'

const router = useRouter()
const loading = ref(false)
const papers = ref([])

onMounted(load)

async function load() {
  loading.value = true
  try {
    const { data } = await listPapers()
    papers.value = data
  } catch (e) {
    ElMessage.error('加载试卷失败')
  } finally {
    loading.value = false
  }
}

function goCreate() {
  router.push({ name: 'paperSetup' })
}

function goSetup(paperId) {
  router.push({ name: 'paperSetup', query: { paperId } })
}

function goImport(paperId) {
  router.push({ name: 'import', query: { paperId } })
}

function goResults(paperId) {
  router.push({ name: 'results', query: { paperId } })
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
