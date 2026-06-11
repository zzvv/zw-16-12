<template>
  <el-container class="layout">
    <el-aside width="210px" class="aside">
      <div class="logo">
        <el-icon :size="22"><Box /></el-icon>
        <span>智能仓储 WMS</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#1a1a2e" text-color="#b0b0c0" active-text-color="#409eff">
        <el-menu-item index="/dashboard"><el-icon><Odometer /></el-icon><span>数据看板</span></el-menu-item>
        <el-menu-item index="/warehouse"><el-icon><MapLocation /></el-icon><span>库区管理</span></el-menu-item>
        <el-menu-item index="/skus"><el-icon><Goods /></el-icon><span>SKU管理</span></el-menu-item>
        <el-menu-item index="/inventory"><el-icon><DataLine /></el-icon><span>库存查询</span></el-menu-item>
        <el-menu-item index="/inbound"><el-icon><Bottom /></el-icon><span>入库管理</span></el-menu-item>
        <el-menu-item index="/outbound"><el-icon><Top /></el-icon><span>出库管理</span></el-menu-item>
        <el-menu-item index="/picking"><el-icon><ShoppingCart /></el-icon><span>波次拣货</span></el-menu-item>
        <el-menu-item index="/users" v-if="userStore.isAdmin"><el-icon><UserFilled /></el-icon><span>用户管理</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="header-title">{{ pageTitle }}</span>
        <div class="header-right">
          <el-tag v-if="userStore.userInfo" size="small" effect="plain">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</el-tag>
          <el-button size="small" @click="logout" text><el-icon><SwitchButton /></el-icon> 退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const pageTitle = computed(() => {
  const map = {
    '/dashboard': '数据看板',
    '/warehouse': '库区管理',
    '/skus': 'SKU管理',
    '/inventory': '库存查询',
    '/inbound': '入库管理',
    '/outbound': '出库管理',
    '/picking': '波次拣货',
    '/users': '用户管理',
  }
  return map[route.path] || 'WMS'
})

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; background: #f5f7fa; }
.aside { background: #1a1a2e; }
.logo { height: 56px; display: flex; align-items: center; gap: 10px; padding: 0 18px; color: #fff; font-size: 16px; font-weight: 600; border-bottom: 1px solid #2d2d44; }
.menu { border-right: none; }
.header { display: flex; align-items: center; justify-content: space-between; background: #fff; border-bottom: 1px solid #e4e7ed; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-title { font-size: 16px; font-weight: 600; color: #333; }
.header-right { display: flex; align-items: center; gap: 12px; }
.main { padding: 20px; overflow: auto; }
</style>
