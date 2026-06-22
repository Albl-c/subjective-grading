<template>
  <div class="auth-page">
    <div class="auth-top">
      <router-link to="/register" class="auth-link">注册</router-link>
    </div>
    <el-card class="auth-card" shadow="hover">
      <template #header>
        <h2>主观题自动评阅系统</h2>
        <p class="subtitle">教师登录</p>
      </template>
      <el-form :model="form" @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" autocomplete="username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            placeholder="请输入密码"
            autocomplete="current-password"
          />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" style="width: 100%">
          登录
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const loading = ref(false)
const form = reactive({
  username: '',
  password: '',
})

onMounted(() => {
  if (route.query.username) {
    form.username = String(route.query.username)
  }
})

async function onSubmit() {
  if (!form.username.trim() || !form.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    await auth.login(form.username.trim(), form.password)
    if (!auth.isTeacher) {
      auth.logout()
      ElMessage.error('需要教师或管理员账号')
      return
    }
    ElMessage.success('登录成功')
    router.push(route.query.redirect || '/papers')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '登录失败')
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
  width: 400px;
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
