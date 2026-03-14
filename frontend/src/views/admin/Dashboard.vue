<template>
  <div class="container">
    <el-menu mode="horizontal" style="margin-bottom:20px">
      <el-menu-item @click="$router.push('/admin')">数据概览</el-menu-item>
      <el-menu-item @click="$router.push('/admin/trains')">列车管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/schedules')">班次管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/orders')">订单管理</el-menu-item>
    </el-menu>
    <el-row :gutter="16" style="margin-bottom:24px">
      <el-col :span="6" v-for="stat in stats" :key="stat.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-num">{{ stat.value }}</div>
          <div class="stat-label">{{ stat.label }}</div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api/index'

const stats = ref([])

onMounted(async () => {
  const data = await api.get('/admin/stats')
  stats.value = [
    { label: '注册用户', value: data.total_users },
    { label: '列车总数', value: data.total_trains },
    { label: '全部订单', value: data.total_orders },
    { label: '今日订单', value: data.today_orders },
  ]
})
</script>

<style scoped>
.container { max-width: 1100px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
.stat-card { text-align: center; padding: 10px; }
.stat-num { font-size: 36px; font-weight: bold; color: #1d6fa4; }
.stat-label { color: #999; margin-top: 4px; }
</style>
