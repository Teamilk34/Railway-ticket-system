<template>
  <div class="container">
    <el-page-header @back="$router.back()" content="订单详情" style="margin-bottom:20px" />
    <div v-if="loading"><el-skeleton :rows="6" animated /></div>
    <template v-else-if="order">
      <el-card class="trip-card">
        <div class="trip-row">
          <div class="train-no">{{ order.train_number }}</div>
          <div class="trip-main">
            <div class="time-block"><div class="time">{{ order.depart_time }}</div><div class="station">{{ order.from_station }}</div></div>
            <div class="arrow">→</div>
            <div class="time-block"><div class="time">{{ order.arrive_time }}</div><div class="station">{{ order.to_station }}</div></div>
          </div>
          <div class="trip-date">{{ order.travel_date }}</div>
          <el-tag :type="statusType(order.status)" size="large">{{ statusText(order.status) }}</el-tag>
        </div>
      </el-card>

      <el-card class="ticket-card">
        <template #header>乘客信息</template>
        <el-table :data="order.tickets" stripe>
          <el-table-column prop="passenger_name" label="姓名" />
          <el-table-column prop="seat_no" label="座位" />
          <el-table-column prop="seat_type" label="席别" />
          <el-table-column prop="price" label="票价">
            <template #default="{ row }">¥{{ row.price }}</template>
          </el-table-column>
          <el-table-column prop="ticket_no" label="票号" />
          <el-table-column label="状态">
            <template #default="{ row }">
              <el-tag :type="row.status === 'valid' ? 'success' : 'danger'" size="small">
                {{ row.status === 'valid' ? '有效' : row.status === 'refunded' ? '已退' : row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'valid'"
                type="danger"
                size="small"
                link
                @click="refundOne(row.id)"
              >退票</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card>
        <div class="total-row">订单号：{{ order.order_no }}</div>
        <div class="total-row">合计：<strong>¥{{ order.total_amount }}</strong></div>
      </el-card>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { orderApi } from '@/api/order'

const route = useRoute()
const order = ref(null)
const loading = ref(true)

async function loadOrder() {
  order.value = await orderApi.getOrderDetail(route.params.id)
}

onMounted(async () => {
  await loadOrder()
  loading.value = false
})

async function refundOne(ticketId) {
  await ElMessageBox.confirm('确认退票？退款将原路返回', '退票确认', { type: 'warning' })
  await orderApi.refundTickets(route.params.id, { ticket_ids: [ticketId] })
  ElMessage.success('退票成功')
  await loadOrder()
}

const statusMap = { pending: ['info', '待支付'], paid: ['success', '已出票'], cancelled: ['danger', '已取消'], refunded: ['warning', '已退票'] }
const statusText = (s) => statusMap[s]?.[1] || s
const statusType = (s) => statusMap[s]?.[0] || 'info'
</script>

<style scoped>
.container { max-width: 900px; margin: 0 auto; padding: 0 20px; }
.trip-card, .ticket-card { margin-bottom: 16px; }
.trip-row { display: flex; align-items: center; gap: 20px; }
.train-no { font-size: 20px; font-weight: bold; color: #1d6fa4; }
.trip-main { display: flex; align-items: center; gap: 16px; flex: 1; }
.time-block { text-align: center; }
.time { font-size: 22px; font-weight: bold; }
.station { color: #666; font-size: 13px; }
.arrow { font-size: 20px; color: #ccc; }
.trip-date { color: #666; }
.total-row { margin-bottom: 8px; }
.total-row strong { color: #f56c6c; font-size: 20px; }
</style>
