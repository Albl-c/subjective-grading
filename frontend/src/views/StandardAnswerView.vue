<template>
  <div class="standard-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>标准答案管理</span>
          <el-select v-model="paperId" style="width: 300px" @change="loadPaper">
            <el-option
              v-for="p in papers"
              :key="p.id"
              :label="`${p.id} - ${p.title}（满分 ${p.paper_full_score}）`"
              :value="p.id"
            />
          </el-select>
        </div>
      </template>

      <el-alert type="warning" :closable="false" show-icon style="margin-bottom: 16px">
        <template #title>
          自动评阅将拿「学生答案」与下方「标准答案」做语义相似度比较。未配置标准答案的题目无法得分。
        </template>
      </el-alert>

      <el-row :gutter="24">
        <el-col :span="12">
          <h4>方式一：上传标准答案 Word</h4>
          <p class="hint">正文格式与学生卷相同（仅【题号】+ 答案），文件名任意，如 <code>标准答案.docx</code></p>
          <el-upload drag accept=".docx" :auto-upload="false" :limit="1" :on-change="onFileChange">
            <div class="el-upload__text">拖拽或点击选择标准答案 docx</div>
          </el-upload>
          <el-button
            type="primary"
            style="margin-top: 12px"
            :loading="uploading"
            :disabled="!uploadFile || !paperId"
            @click="doUpload"
          >
            上传并覆盖标准答案
          </el-button>
        </el-col>
        <el-col :span="12">
          <h4>方式二：在线编辑</h4>
          <p class="hint">修改后点击「保存本题」；满分即该题分值，计入试卷总分。</p>
        </el-col>
      </el-row>

      <el-table v-loading="loading" :data="questions" stripe style="margin-top: 20px">
        <el-table-column prop="number" label="题号" width="70" />
        <el-table-column prop="stem" label="题干" min-width="160" show-overflow-tooltip />
        <el-table-column label="满分" width="100">
          <template #default="{ row }">
            <el-input-number v-model="row.full_score" :min="0" :max="100" size="small" />
          </template>
        </el-table-column>
        <el-table-column label="标准答案" min-width="280">
          <template #default="{ row }">
            <el-input v-model="row.reference_answer" type="textarea" :rows="3" placeholder="请输入参考答案" />
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.has_reference ? 'success' : 'danger'" size="small">
              {{ row.has_reference ? '已配置' : '未配置' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link :loading="row._saving" @click="saveQuestion(row)">保存</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getPaper, listPapers, updateQuestion, uploadStandardAnswers } from '@/api/papers'

const route = useRoute()
const papers = ref([])
const paperId = ref(null)
const questions = ref([])
const loading = ref(false)
const uploading = ref(false)
const uploadFile = ref(null)

onMounted(async () => {
  const { data } = await listPapers()
  papers.value = data
  if (route.query.paperId) {
    paperId.value = Number(route.query.paperId)
  } else if (data.length) {
    paperId.value = data[0].id
  }
  await loadPaper()
})

async function loadPaper() {
  if (!paperId.value) return
  loading.value = true
  try {
    const { data } = await getPaper(paperId.value)
    questions.value = data.questions.map((q) => ({ ...q, _saving: false }))
  } finally {
    loading.value = false
  }
}

function onFileChange(file) {
  uploadFile.value = file.raw
}

async function doUpload() {
  uploading.value = true
  try {
    const { data } = await uploadStandardAnswers(paperId.value, uploadFile.value)
    ElMessage.success(`已更新题号：${data.updated.join('、')}`)
    if (data.warnings?.length) {
      ElMessage.warning(data.warnings.join('；'))
    }
    await loadPaper()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

async function saveQuestion(row) {
  row._saving = true
  try {
    await updateQuestion(paperId.value, row.id, {
      full_score: row.full_score,
      reference_answer: row.reference_answer,
    })
    row.has_reference = !!(row.reference_answer || '').trim()
    ElMessage.success(`题号 ${row.number} 已保存`)
  } catch {
    ElMessage.error('保存失败')
  } finally {
    row._saving = false
  }
}
</script>

<style scoped>
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}
.hint {
  color: #909399;
  font-size: 13px;
  margin: 0 0 8px;
}
</style>
