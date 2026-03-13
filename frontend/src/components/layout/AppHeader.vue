<template>
  <header class="header">
    <div class="header-inner">
      <router-link to="/" class="logo">
        <el-icon><Tickets /></el-icon> 高铁购票
      </router-link>
      <nav class="nav">
        <router-link to="/">首页</router-link>
        <template v-if="auth.isLoggedIn">
          <router-link to="/orders">我的订单</router-link>
          <router-link to="/passengers">乘客管理</router-link>
          <router-link v-if="auth.user?.is_admin" to="/admin">管理后台</router-link>
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              {{ auth.user?.real_name }} <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <router-link to="/login">登录</router-link>
          <router-link to="/register">注册</router-link>
        </template>
      </nav>
    </div>
  </header>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

function handleCommand(cmd) {
  if (cmd === 'logout') {
    auth.logout()
    router.push('/')
  }
}
</script>

<style scoped>
.header { background: #1d6fa4; color: #fff; box-shadow: 0 2px 8px rgba(0,0,0,.15); }
.header-inner { max-width: 1200px; margin: 0 auto; padding: 0 20px; height: 60px; display: flex; align-items: center; justify-content: space-between; }
.logo { color: #fff; font-size: 20px; font-weight: bold; text-decoration: none; display: flex; align-items: center; gap: 6px; }
.nav { display: flex; align-items: center; gap: 20px; }
.nav a { color: rgba(255,255,255,.85); text-decoration: none; font-size: 14px; }
.nav a:hover, .nav a.router-link-active { color: #fff; font-weight: bold; }
.user-info { color: rgba(255,255,255,.85); cursor: pointer; display: flex; align-items: center; gap: 4px; font-size: 14px; }
</style>
