<template>
  <div class="results-fullscreen">
    <div class="toolbar">
      <h2>成绩与评阅结果</h2>
      <div class="toolbar-actions">
        <el-select v-model="paperId" placeholder="选择试卷" style="width: 280px" @change="loadResults">
          <el-option
            v-for="p in papers"
            :key="p.id"
            :label="`${p.id} - ${p.title}`"
            :value="p.id"
          />
        </el-select>
        <el-button type="primary" :loading="grading" :disabled="!paperId" @click="onGrade">
          开始自动评阅
        </el-button>
        <el-button :disabled="!paperId" @click="loadResults">刷新</el-button>
        <el-button @click="goSetup">编辑试卷与标准答案</el-button>
      </div>
    </div>

    <el-alert
      v-if="meta.grading_basis"
      type="info"
      :closable="false"
      show-icon
      class="basis-alert"
    >
      <template #title>评分依据</template>
      <p>{{ meta.grading_basis }}</p>
      <p v-if="meta.paper_full_score">
        试卷满分：<strong>{{ meta.paper_full_score }}</strong> 分（各题满分之和）。
        学生总分 = 各题<strong>所得分</strong>相加。
      </p>
    </el-alert>

    <el-alert
      v-if="paperId && !meta.students?.length && !loading"
      type="warning"
      :closable="false"
      show-icon
      title="本试卷下暂无已导入的学生答卷，无法显示成绩。"
      description="请先到「批量导入答卷」选择当前试卷（与上方下拉一致）上传并确认导入，再返回本页评阅。"
      style="margin-bottom: 12px"
    />

    <el-alert
      v-if="meta.students?.length && !meta.has_any_grading"
      type="warning"
      :closable="false"
      show-icon
      title="当前显示为导入后的答卷，尚未执行自动评阅，因此得分均为 0。请点击「开始自动评阅」。"
      style="margin-bottom: 12px"
    />

    <div class="table-wrap">
      <el-table
        v-loading="loading"
        :data="meta.students"
        stripe
        row-key="batch_id"
        height="100%"
        class="main-table"
        table-layout="fixed"
        style="width: 100%"
      >
        <el-table-column type="expand" width="48" fixed="left">
          <template #default="{ row }">
            <div class="expand-panel">
              <el-table :data="row.items" border size="default" class="detail-table">
                <el-table-column prop="question_no" label="题号" width="64" align="center" />
                <el-table-column prop="question_stem" label="题干" min-width="200" show-overflow-tooltip />
                <el-table-column prop="answer_preview" label="学生作答" min-width="240" show-overflow-tooltip />
                <el-table-column label="相似度" width="88" align="center">
                  <template #default="{ row: item }">
                    <span v-if="item.similarity != null">{{ item.similarity.toFixed(2) }}</span>
                    <span v-else class="muted">—</span>
                  </template>
                </el-table-column>
                <el-table-column label="所得/满分" width="110" align="center">
                  <template #default="{ row: item }">
                    <strong>{{ item.score }}</strong> / {{ item.full_score }}
                  </template>
                </el-table-column>
                <el-table-column prop="feedback" label="评阅反馈" min-width="280" show-overflow-tooltip />
                <el-table-column label="状态" width="88" align="center">
                  <template #default="{ row: item }">
                    <el-tag v-if="item.graded" type="success" size="small">
                      {{ item.status === 'missing' ? '0分' : '已评' }}
                    </el-tag>
                    <el-tag v-else type="info" size="small">未评</el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="student_no" label="学号" min-width="120" />
        <el-table-column prop="student_name" label="姓名" min-width="100" />
        <el-table-column label="所得分 / 试卷满分" min-width="160" align="center">
          <template #default="{ row }">
            <span class="score-main">{{ row.earned_score }}</span>
            <span class="score-sep"> / </span>
            <span>{{ row.paper_full_score }}</span>
          </template>
        </el-table-column>
        <el-table-column label="评阅状态" min-width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_graded ? 'success' : 'warning'" size="small">
              {{ row.is_graded ? '已完成' : '未评阅' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="" min-width="1" class-name="col-fill" />
      </el-table>
      <el-empty v-if="!loading && paperId && !meta.students?.length" description="暂无学生答卷" />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { listPapers } from '@/api/papers'
import { fetchPaperResults, gradePaper } from '@/api/grading'

const route = useRoute()
const router = useRouter()
const papers = ref([])
const paperId = ref(null)
const meta = reactive({
  students: [],
  paper_full_score: 0,
  has_any_grading: false,
  grading_basis: '',
})
const loading = ref(false)
const grading = ref(false)

onMounted(async () => {
  await loadPapers()
  if (route.query.paperId) {
    paperId.value = Number(route.query.paperId)
  }
  if (paperId.value) {
    await loadResults()
  }
})

watch(
  () => route.query.paperId,
  (id) => {
    if (id) {
      paperId.value = Number(id)
      loadResults()
    }
  }
)

async function loadPapers() {
  const { data } = await listPapers()
  papers.value = data
  if (!paperId.value && data.length) {
    paperId.value = data[0].id
  }
}

async function loadResults() {
  if (!paperId.value) return
  loading.value = true
  try {
    const { data } = await fetchPaperResults(paperId.value)
    meta.students = data.students || []
    meta.paper_full_score = data.paper_full_score || 0
    meta.has_any_grading = data.has_any_grading || false
    meta.grading_basis = data.grading_basis || ''
  } catch {
    ElMessage.error('加载成绩失败')
  } finally {
    loading.value = false
  }
}

async function onGrade() {
  grading.value = true
  try {
    const { data } = await gradePaper(paperId.value, true)
    const count = data.graded_count ?? 0
    if (count === 0) {
      ElMessage.warning(
        '评阅已执行，但未找到可评阅的作答记录。请确认已在本试卷下完成「批量导入答卷」并确认入库。',
      )
    } else {
      ElMessage.success(data.message || `评阅完成，共 ${count} 条作答`)
    }
    await loadResults()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '评阅失败（请确认已配置标准答案并安装 sentence-transformers）')
  } finally {
    grading.value = false
  }
}

function goSetup() {
  router.push({ name: 'paperSetup', query: { paperId: paperId.value } })
}
</script>

<style scoped>
.results-fullscreen {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  width: 100%;
  box-sizing: border-box;
}
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}
.toolbar h2 {
  margin: 0;
  font-size: 1.25rem;
}
.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.basis-alert p {
  margin: 4px 0 0;
  line-height: 1.5;
}
.table-wrap {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}
.main-table {
  width: 100%;
  flex: 1;
}
.main-table :deep(.col-fill) {
  padding: 0;
}
.main-table :deep(.col-fill .cell) {
  padding: 0;
}
.expand-panel {
  padding: 12px 8px 12px 48px;
  background: #fafafa;
}
.detail-table {
  width: 100%;
}
.score-main {
  font-size: 1.1rem;
  color: #409eff;
  font-weight: 700;
}
.score-sep {
  color: #909399;
}
.muted {
  color: #c0c4cc;
}
</style>
