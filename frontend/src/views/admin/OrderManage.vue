<template>
  <div class="container">
    <h2 class="page-title">订单管理</h2>
    <el-menu mode="horizontal" style="margin-bottom:20px">
      <el-menu-item @click="$router.push('/admin')">数据概览</el-menu-item>
      <el-menu-item @click="$router.push('/admin/trains')">列车管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/schedules')">班次管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/orders')">订单管理</el-menu-item>
    </el-menu>
    <el-row :gutter="16" style="margin-bottom:20px">
      <el-col :span="6">
        <el-date-picker v-model="filterDate" type="date" placeholder="筛选日期" @change="loadOrders" clearable style="width:100%" />
      </el-col>
    </el-row>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="username" label="用户" width="120" />
      <el-table-column label="行程" width="200">
        <template #default="{ row }">{{ row.from_station }} → {{ row.to_station }}</template>
      </el-table-column>
      <el-table-column prop="train_number" label="车次" width="100" />
      <el-table-column prop="ticket_count" label="票数" width="80" />
      <el-table-column prop="total_amount" label="金额" width="100">
        <template #default="{ row }">¥{{ row.total_amount }}</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'paid' ? 'success' : 'info'">
            {{ row.status === 'paid' ? '已支付' : row.status === 'refunded' ? '已退款' : row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180" />
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api/index'

const orders = ref([])
const filterDate = ref('')

const loadOrders = async () => {
  const params = filterDate.value ? { date: filterDate.value.toISOString().split('T')[0] } : {}
  orders.value = await api.get('/admin/orders', { params })
}

onMounted(loadOrders)
</script>

<style scoped>
.container { max-width: 1200px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
</style>
