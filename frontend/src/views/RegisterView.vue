<template>
  <div class="auth-page">
    <div class="auth-top">
      <router-link to="/login" class="auth-link">登录</router-link>
    </div>
    <el-card class="auth-card" shadow="hover">
      <template #header>
        <h2>教师注册</h2>
        <p class="subtitle">创建账号后即可登录使用评阅系统</p>
      </template>
      <el-form :model="form" label-width="80px" @submit.prevent="onSubmit">
        <el-form-item label="用户名" required>
          <el-input v-model="form.username" placeholder="3～32 位字符" autocomplete="username" />
        </el-form-item>
        <el-form-item label="姓名" required>
          <el-input v-model="form.name" placeholder="如：张老师" autocomplete="name" />
        </el-form-item>
        <el-form-item label="密码" required>
          <el-input
            v-model="form.password"
            type="password"
            show-password
            placeholder="至少 6 位"
            autocomplete="new-password"
          />
        </el-form-item>
        <el-form-item label="确认密码" required>
          <el-input
            v-model="form.confirmPassword"
            type="password"
            show-password
            placeholder="再次输入密码"
            autocomplete="new-password"
          />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" style="width: 100%">
          注册
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '@/api/auth'

const router = useRouter()
const loading = ref(false)
const form = reactive({
  username: '',
  name: '',
  password: '',
  confirmPassword: '',
})

async function onSubmit() {
  const username = form.username.trim()
  const name = form.name.trim()
  if (!username || !name || !form.password) {
    ElMessage.warning('请填写完整注册信息')
    return
  }
  if (form.password !== form.confirmPassword) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }
  if (form.password.length < 6) {
    ElMessage.warning('密码至少 6 位')
    return
  }
  loading.value = true
  try {
    await register({ username, name, password: form.password })
    ElMessage.success('注册成功，请登录')
    router.push({ name: 'login', query: { username } })
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #e8f4fc 0%, #f5f7fa 100%);
  position: relative;
}
.auth-top {
  position: absolute;
  top: 24px;
  right: 32px;
}
.auth-link {
  color: #409eff;
  text-decoration: none;
  font-size: 15px;
}
.auth-link:hover {
  text-decoration: underline;
}
.auth-card {
  width: 420px;
}
.auth-card h2 {
  margin: 0;
  font-size: 1.25rem;
}
.subtitle {
  margin: 0.25rem 0 0;
  color: #909399;
  font-size: 0.875rem;
}
</style>
