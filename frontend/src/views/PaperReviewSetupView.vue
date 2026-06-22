<template>
  <div class="setup-page">
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑试卷评阅' : '创建试卷评阅' }}</span>
      </template>

      <section class="block">
        <h3 class="block-title">1. 评阅名称</h3>
        <el-form label-width="100px" class="base-form">
          <el-form-item label="评阅名称" required>
            <el-input v-model="form.title" placeholder="如：计算机网络期中简答" style="max-width: 480px" />
          </el-form-item>
        </el-form>
      </section>

      <section class="block">
        <h3 class="block-title">2. 上传试卷 Word</h3>
        <p class="hint">
          Word 须含：试卷总分、题号、题干、标准答案（必填）。详见项目文档
          <code>docs/paper-spec-docx-spec.md</code>，或
          <el-link type="primary" :href="templateUrl" target="_blank">下载试卷模板</el-link>。
        </p>
        <el-upload
          drag
          accept=".docx"
          :auto-upload="false"
          :limit="1"
          :on-change="onDocxChange"
          class="upload-box"
        >
          <div class="el-upload__text">拖拽或点击选择试卷规格 docx</div>
        </el-upload>
        <el-button
          type="primary"
          class="mt-12"
          :loading="parsing"
          :disabled="!docxFile"
          @click="parseDocx"
        >
          解析并预览
        </el-button>
      </section>

      <section v-if="form.questions.length" class="block">
        <div class="block-head">
          <h3 class="block-title">3. 题目预览与微调</h3>
          <div class="block-actions">
            <span class="total-badge">试卷总分：{{ form.total_score }} 分</span>
            <el-button @click="addQuestion">添加题目</el-button>
            <el-button @click="redistributeLocal(true)">按总分重新均分</el-button>
          </div>
        </div>
        <p class="hint">保存时以各题满分之和为准。每题须填写题干与标准答案。</p>

        <div v-for="(q, idx) in form.questions" :key="q._key" class="question-card">
          <div class="q-head">
            <span class="q-index">第 {{ idx + 1 }} 题</span>
            <el-button type="danger" link @click="removeQuestion(idx)">删除</el-button>
          </div>
          <el-row :gutter="16" class="q-row">
            <el-col :span="4">
              <label class="field-label">题号</label>
              <el-input v-model="q.number" placeholder="1" />
            </el-col>
            <el-col :span="14">
              <label class="field-label">题干</label>
              <el-input v-model="q.stem" type="textarea" :rows="2" placeholder="请输入题目内容" />
            </el-col>
            <el-col :span="6">
              <label class="field-label">本题满分</label>
              <el-input-number
                v-model="q.full_score"
                :min="0.01"
                :max="1000"
                :precision="2"
                controls-position="right"
                class="score-input"
                @change="syncTotalFromQuestions"
              />
            </el-col>
          </el-row>
          <div class="answer-block">
            <label class="field-label">标准答案</label>
            <el-input
              v-model="q.reference_answer"
              type="textarea"
              :rows="4"
              placeholder="请输入参考答案"
              class="answer-textarea"
            />
          </div>
          <el-tag :type="q.reference_answer?.trim() ? 'success' : 'danger'" size="small">
            {{ q.reference_answer?.trim() ? '已填标准答案' : '未填标准答案' }}
          </el-tag>
        </div>
      </section>

      <el-empty v-else description="请上传试卷 Word 并点击「解析并预览」" />

      <div class="footer-actions">
        <el-button type="primary" size="large" :loading="saving" :disabled="!canSave" @click="savePaper">
          {{ isEdit ? '保存修改' : '创建试卷并开始评阅流程' }}
        </el-button>
        <el-button v-if="isEdit" size="large" @click="goImport">去导入学生答卷</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  createPaperReview,
  getPaper,
  getPaperSpecTemplateUrl,
  parsePaperSpec,
  previewScores,
  updatePaperReview,
} from '@/api/papers'

const route = useRoute()
const router = useRouter()
const paperId = computed(() => (route.query.paperId ? Number(route.query.paperId) : null))
const isEdit = computed(() => !!paperId.value)
const templateUrl = getPaperSpecTemplateUrl()

let keySeq = 0
const form = reactive({
  title: '',
  total_score: 100,
  questions: [],
})
const saving = ref(false)
const parsing = ref(false)
const docxFile = ref(null)
const parsed = ref(false)

const canSave = computed(
  () =>
    form.title.trim() &&
    form.questions.length > 0 &&
    form.questions.every((q) => q.number?.trim() && q.stem?.trim() && q.reference_answer?.trim()),
)

onMounted(async () => {
  if (isEdit.value) {
    const { data } = await getPaper(paperId.value)
    form.title = data.title
    form.total_score = data.total_score || 100
    form.questions = data.questions.map((q) => ({
      number: q.number,
      stem: q.stem,
      reference_answer: q.reference_answer || '',
      full_score: q.full_score,
      _key: ++keySeq,
    }))
    parsed.value = form.questions.length > 0
  }
})

function syncTotalFromQuestions() {
  form.total_score = Math.round(form.questions.reduce((s, q) => s + (q.full_score || 0), 0) * 100) / 100
}

function addQuestion() {
  const n = String(form.questions.length + 1)
  form.questions.push({
    number: n,
    stem: '',
    reference_answer: '',
    full_score: 0,
    _key: ++keySeq,
  })
  redistributeLocal(false)
}

function removeQuestion(idx) {
  form.questions.splice(idx, 1)
  redistributeLocal(false)
  syncTotalFromQuestions()
}

async function redistributeLocal(showToast = false) {
  const count = form.questions.length
  if (!count) return
  const applyScores = (scores) => {
    scores.forEach((sc, i) => {
      if (form.questions[i]) form.questions[i].full_score = sc
    })
    syncTotalFromQuestions()
  }
  try {
    const { data } = await previewScores(form.total_score, count)
    applyScores(data.scores)
  } catch {
    const each = Math.round((form.total_score / count) * 100) / 100
    const scores = form.questions.map((_, i) =>
      i === count - 1
        ? Math.round((form.total_score - each * (count - 1)) * 100) / 100
        : each,
    )
    applyScores(scores)
  }
  if (showToast) {
    ElMessage.success('已按总分重新均分')
  }
}

function onDocxChange(file) {
  docxFile.value = file.raw
}

async function parseDocx() {
  if (!docxFile.value) return
  if (isEdit.value && form.questions.length) {
    try {
      await ElMessageBox.confirm('重新解析将覆盖当前题目列表，是否继续？', '确认', {
        type: 'warning',
      })
    } catch {
      return
    }
  }
  parsing.value = true
  try {
    const { data } = await parsePaperSpec(docxFile.value)
    form.total_score = data.total_score
    form.questions = data.questions.map((q) => ({
      number: q.number,
      stem: q.stem || '',
      reference_answer: q.reference_answer || '',
      full_score: q.full_score,
      _key: ++keySeq,
    }))
    parsed.value = true
    ElMessage.success(`已解析 ${form.questions.length} 道题目`)
    if (data.warnings?.length) {
      ElMessage.warning(data.warnings.join('；'))
    }
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '解析失败')
  } finally {
    parsing.value = false
  }
}

function buildPayload() {
  syncTotalFromQuestions()
  return {
    title: form.title.trim(),
    total_score: form.total_score,
    questions: form.questions.map((q) => ({
      number: String(q.number).trim(),
      stem: q.stem.trim(),
      reference_answer: q.reference_answer.trim(),
      full_score: q.full_score,
    })),
  }
}

async function savePaper() {
  if (!form.title.trim()) {
    ElMessage.warning('请填写评阅名称')
    return
  }
  if (!form.questions.length) {
    ElMessage.warning('请先上传试卷 Word 并解析')
    return
  }
  for (const q of form.questions) {
    if (!q.number?.trim() || !q.stem?.trim()) {
      ElMessage.warning('请完善每题的题号与题干')
      return
    }
    if (!q.reference_answer?.trim()) {
      ElMessage.warning(`题号 ${q.number} 缺少标准答案`)
      return
    }
  }
  saving.value = true
  try {
    if (isEdit.value) {
      await updatePaperReview(paperId.value, buildPayload())
      ElMessage.success('试卷已保存')
    } else {
      const { data } = await createPaperReview(buildPayload())
      ElMessage.success('试卷创建成功')
      router.replace({ name: 'paperSetup', query: { paperId: data.id } })
    }
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

function goImport() {
  router.push({ name: 'import', query: { paperId: paperId.value } })
}
</script>

<style scoped>
.setup-page {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding-bottom: 24px;
}
.block {
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #ebeef5;
}
.block:last-of-type {
  border-bottom: none;
}
.block-title {
  margin: 0 0 16px;
  font-size: 16px;
  font-weight: 600;
}
.block-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}
.block-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.total-badge {
  font-size: 14px;
  color: #409eff;
  font-weight: 600;
}
.hint {
  color: #909399;
  font-size: 13px;
  margin: 0 0 12px;
  line-height: 1.6;
}
.hint a {
  color: #409eff;
}
.upload-box {
  max-width: 560px;
}
.mt-12 {
  margin-top: 12px;
}
.question-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
  background: #fafafa;
}
.q-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.q-index {
  font-weight: 600;
  color: #303133;
}
.field-label {
  display: block;
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}
.q-row {
  margin-bottom: 12px;
}
.score-input {
  width: 100%;
}
.answer-block {
  margin-bottom: 8px;
}
.answer-textarea {
  width: 100%;
}
.footer-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}
</style>
