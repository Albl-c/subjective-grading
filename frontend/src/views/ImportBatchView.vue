<template>
  <div class="import-page">
    <el-card class="block">
      <template #header>
        <div class="card-header">
          <span>批量导入答卷</span>
          <el-link type="primary" href="/api/templates/answer" target="_blank">
            下载答卷模板 (.docx)
          </el-link>
        </div>
      </template>

      <el-form label-width="100px">
        <el-form-item label="选择试卷" required>
          <el-select v-model="paperId" placeholder="请选择试卷" style="width: 360px" :loading="papersLoading">
            <el-option
              v-for="p in papers"
              :key="p.id"
              :label="`${p.id} - ${p.title}`"
              :value="p.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="命名规范">
          <el-text type="info">文件名必须为「学号_姓名.docx」，正文仅含【题号】与答案</el-text>
        </el-form-item>
        <el-form-item label="选择文件" required>
          <el-upload
            ref="uploadRef"
            drag
            multiple
            :auto-upload="false"
            accept=".docx"
            :file-list="fileList"
            :on-change="onFileChange"
            :on-remove="onFileRemove"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处，或 <em>点击选择</em></div>
            <template #tip>
              <div class="el-upload__tip">仅 .docx，单次建议不超过 50 个文件</div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="uploading" :disabled="!canUpload" @click="startUpload">
            上传并解析
          </el-button>
          <el-button v-if="jobId" @click="refreshJob">刷新状态</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="jobId" class="block">
      <template #header>
        <div class="card-header">
          <span>解析结果 — 任务 #{{ jobId }}</span>
          <el-tag :type="statusTagType">{{ statusLabel }}</el-tag>
        </div>
      </template>

      <el-progress
        v-if="parsing"
        :percentage="progressPercent"
        :status="parsing ? undefined : 'success'"
        style="margin-bottom: 16px"
      />

      <el-row :gutter="16" class="summary">
        <el-col :span="8"><el-statistic title="总数" :value="summary.total" /></el-col>
        <el-col :span="8"><el-statistic title="成功" :value="summary.success" /></el-col>
        <el-col :span="8"><el-statistic title="失败" :value="summary.failed" /></el-col>
      </el-row>

      <el-table :data="files" stripe max-height="420" style="margin-top: 16px">
        <el-table-column prop="filename" label="文件名" min-width="180" show-overflow-tooltip />
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="student_name" label="姓名" width="100" />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="fileStatusType(row.status)" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="questions_found" label="有效题数" width="90" />
        <el-table-column label="错误/警告" min-width="200">
          <template #default="{ row }">
            <span v-if="row.error_code" class="err">{{ row.error_code }}: {{ row.error_message }}</span>
            <span v-else-if="row.warnings?.length" class="warn">{{ row.warnings.join('；') }}</span>
            <span v-else>—</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="actions">
        <el-button
          type="success"
          :disabled="!canConfirm"
          :loading="confirming"
          @click="onConfirm"
        >
          确认导入（仅成功项）
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { listPapers } from '@/api/papers'
import { createImportJob, getImportJob, confirmImportJob } from '@/api/importJobs'

const route = useRoute()
const papers = ref([])
const papersLoading = ref(false)
const paperId = ref(null)
const fileList = ref([])
const uploading = ref(false)
const confirming = ref(false)
const jobId = ref(null)
const jobStatus = ref('')
const summary = ref({ total: 0, success: 0, failed: 0 })
const files = ref([])
let pollTimer = null

const FILENAME_RE = /^[^_]+_.+\.docx$/i

const canUpload = computed(
  () => paperId.value && fileList.value.length > 0 && !uploading.value
)

const parsing = computed(() =>
  ['created', 'parsing'].includes(jobStatus.value)
)

const canConfirm = computed(() =>
  ['preview_ready', 'partial_failed', 'confirmed'].includes(jobStatus.value) &&
  summary.value.success > 0 &&
  jobStatus.value !== 'confirmed'
)

const progressPercent = computed(() => {
  if (!summary.value.total) return 0
  if (parsing.value) return Math.min(90, Math.round(((summary.value.success + summary.value.failed) / summary.value.total) * 100))
  return 100
})

const statusLabel = computed(() => {
  const map = {
    created: '已创建',
    parsing: '解析中…',
    preview_ready: '可确认',
    partial_failed: '部分失败',
    confirmed: '已确认入库',
    failed: '全部失败',
    grading: '评阅中',
    completed: '已完成',
  }
  return map[jobStatus.value] || jobStatus.value
})

const statusTagType = computed(() => {
  if (jobStatus.value === 'preview_ready') return 'success'
  if (jobStatus.value === 'partial_failed') return 'warning'
  if (jobStatus.value === 'failed') return 'danger'
  if (jobStatus.value === 'confirmed') return 'info'
  return ''
})

onMounted(async () => {
  await loadPapers()
  if (route.query.paperId) {
    paperId.value = Number(route.query.paperId)
  }
})

onUnmounted(() => stopPoll())

watch(jobStatus, (s) => {
  if (['preview_ready', 'partial_failed', 'failed', 'confirmed'].includes(s)) {
    stopPoll()
  }
})

async function loadPapers() {
  papersLoading.value = true
  try {
    const { data } = await listPapers()
    papers.value = data
    if (!paperId.value && data.length) {
      paperId.value = data[0].id
    }
  } finally {
    papersLoading.value = false
  }
}

function onFileChange(_file, list) {
  const invalid = list.filter((f) => !FILENAME_RE.test(f.name))
  if (invalid.length) {
    ElMessage.warning(`以下文件命名不符合「学号_姓名.docx」：${invalid.map((f) => f.name).join('、')}`)
  }
  fileList.value = list
}

function onFileRemove(_file, list) {
  fileList.value = list
}

async function startUpload() {
  const rawFiles = fileList.value.map((f) => f.raw).filter(Boolean)
  if (!rawFiles.length) {
    ElMessage.warning('请选择文件')
    return
  }
  uploading.value = true
  try {
    const { data } = await createImportJob(paperId.value, rawFiles)
    jobId.value = data.import_job_id
    jobStatus.value = data.status
    ElMessage.success(data.message || '上传成功')
    startPoll()
    await refreshJob()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

function startPoll() {
  stopPoll()
  pollTimer = setInterval(refreshJob, 2000)
}

function stopPoll() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

async function refreshJob() {
  if (!jobId.value) return
  try {
    const { data } = await getImportJob(jobId.value)
    jobStatus.value = data.status
    summary.value = data.summary
    files.value = data.files
  } catch (e) {
    ElMessage.error('获取任务状态失败')
  }
}

async function onConfirm() {
  try {
    await ElMessageBox.confirm(
      `将导入 ${summary.value.success} 份成功解析的答卷，同学号将覆盖旧数据。是否继续？`,
      '确认导入'
    )
  } catch {
    return
  }
  confirming.value = true
  try {
    const { data } = await confirmImportJob(jobId.value)
    ElMessage.success(`${data.message}，共 ${data.imported_students} 名学生`)
    await refreshJob()
    if (paperId.value) {
      ElMessage.info('可在「成绩与评阅」页面开始自动评阅')
    }
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '确认失败')
  } finally {
    confirming.value = false
  }
}

function fileStatusType(status) {
  if (status === 'parsed') return 'success'
  if (status === 'parse_failed') return 'danger'
  if (status === 'parsing') return 'warning'
  return 'info'
}
</script>

<style scoped>
.import-page .block {
  margin-bottom: 16px;
}
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.summary {
  margin-top: 8px;
}
.actions {
  margin-top: 20px;
}
.err {
  color: #f56c6c;
  font-size: 12px;
}
.warn {
  color: #e6a23c;
  font-size: 12px;
}
</style>
