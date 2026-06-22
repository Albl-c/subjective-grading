<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">主观题评阅</div>
      <el-menu :default-active="activeMenu" router>
        <el-menu-item index="/papers">
          <span>我的试卷</span>
        </el-menu-item>
        <el-menu-item index="/paper-setup">
          <span>创建试卷评阅</span>
        </el-menu-item>
        <el-menu-item index="/import">
          <span>批量导入答卷</span>
        </el-menu-item>
        <el-menu-item index="/results">
          <span>成绩与评阅</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span>{{ auth.user?.name }}（{{ auth.user?.role }}）</span>
        <el-button link type="danger" @click="onLogout">退出</el-button>
      </el-header>
      <el-main :class="{ 'main--fill': fillMain }">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const activeMenu = computed(() => route.path)
const fillMain = computed(() => !!route.meta.fillMain)

function onLogout() {
  auth.logout()
  router.push({ name: 'login' })
}
</script>

<style scoped>
.layout {
  height: 100vh;
  overflow: hidden;
}
.layout > :deep(.el-container) {
  flex: 1;
  min-width: 0;
  min-height: 0;
  display: flex;
  flex-direction: column;
}
.aside {
  background: #304156;
  color: #fff;
}
.logo {
  padding: 20px 16px;
  font-weight: 600;
  font-size: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}
.aside :deep(.el-menu) {
  border-right: none;
  background: transparent;
}
.aside :deep(.el-menu-item) {
  color: #bfcbd9;
}
.aside :deep(.el-menu-item.is-active) {
  color: #409eff;
  background: rgba(64, 158, 255, 0.15);
}
.header {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  border-bottom: 1px solid #ebeef5;
  background: #fff;
}
.el-main {
  flex: 1;
  min-height: 0;
  background: #f5f7fa;
  padding: 20px;
  overflow-x: hidden;
  overflow-y: auto;
}
.main--fill {
  overflow: hidden;
  display: flex;
  flex-direction: column;
  padding: 16px 20px;
}
.main--fill > :deep(> *) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}
</style>
