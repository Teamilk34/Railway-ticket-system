<template>
  <div class="container">
    <h2 class="page-title">我的订单</h2>
    <div v-if="loading"><el-skeleton :rows="4" animated /></div>
    <el-empty v-else-if="orders.length === 0" description="暂无订单" />
    <el-card
      v-else
      v-for="order in orders"
      :key="order.id"
      class="order-card"
      shadow="hover"
      @click="$router.push({ name: 'OrderDetail', params: { id: order.id } })"
    >
      <div class="order-row">
        <div>
          <span class="order-no">订单号：{{ order.order_no }}</span>
          <span class="order-time">{{ order.created_at.slice(0, 16) }}</span>
        </div>
        <el-tag :type="statusType(order.status)" size="large">{{ statusText(order.status) }}</el-tag>
      </div>
      <div class="order-amount">
        共 {{ order.ticket_count }} 张票 · 合计 <strong>¥{{ order.total_amount }}</strong>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { orderApi } from '@/api/order'

const orders = ref([])
const loading = ref(true)

onMounted(async () => {
  orders.value = await orderApi.getOrders()
  loading.value = false
})

const statusMap = { pending: ['info', '待支付'], paid: ['success', '已出票'], cancelled: ['danger', '已取消'], refunded: ['warning', '已退票'] }
const statusText = (s) => statusMap[s]?.[1] || s
const statusType = (s) => statusMap[s]?.[0] || 'info'
</script>

<style scoped>
.container { max-width: 900px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
.order-card { margin-bottom: 12px; cursor: pointer; }
.order-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.order-no { font-weight: bold; margin-right: 12px; }
.order-time { color: #999; font-size: 13px; }
.order-amount { color: #666; }
.order-amount strong { color: #f56c6c; font-size: 18px; }
</style>
