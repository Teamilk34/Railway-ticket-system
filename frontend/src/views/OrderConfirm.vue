<template>
  <div class="confirm-page container">
    <h2 class="page-title">确认订单</h2>

    <!-- 行程信息 -->
    <el-card class="trip-card">
      <div class="trip-info">
        <div class="train-badge">{{ train?.train_type }}{{ train?.train_number }}</div>
        <div class="trip-time">
          <span class="time">{{ train?.depart_time }}</span>
          <span class="station">{{ train?.from_station }}</span>
        </div>
        <div class="trip-arrow">→</div>
        <div class="trip-time">
          <span class="time">{{ train?.arrive_time }}</span>
          <span class="station">{{ train?.to_station }}</span>
        </div>
        <div class="trip-date">{{ train?.travel_date }}</div>
        <div class="seat-type">{{ seatTypeMap[ticketStore.selectedSeatType] }}</div>
      </div>
    </el-card>

    <!-- 选择乘客 -->
    <el-card class="passenger-card">
      <template #header>
        <div class="card-header">
          <span>选择乘客</span>
          <el-button type="primary" link @click="showAddPassenger = true">+ 新增乘客</el-button>
        </div>
      </template>
      <div v-if="passengers.length === 0" class="empty-tip">暂无乘客，请添加</div>
      <div
        v-for="p in passengers"
        :key="p.id"
        class="passenger-item"
        :class="{ selected: selectedIds.includes(p.id) }"
        @click="togglePassenger(p.id)"
      >
        <el-checkbox :model-value="selectedIds.includes(p.id)" />
        <span class="p-name">{{ p.real_name }}</span>
        <span class="p-id">{{ maskIdCard(p.id_card) }}</span>
        <el-tag size="small">{{ p.passenger_type === 'adult' ? '成人' : p.passenger_type }}</el-tag>
      </div>
    </el-card>

    <!-- 选座区域 -->
    <el-card class="seat-card">
      <template #header>
        <div class="card-header">
          <span>选择座位</span>
          <span class="seat-tip">
            <span v-if="selectedIds.length === 0" style="color:#999">请先选择乘客</span>
            <span v-else-if="!seatMapLoaded" style="color:#999">（可跳过，系统将自动分配）</span>
            <span v-else style="color:#999">最多可选 {{ selectedIds.length }} 个</span>
          </span>
          <el-button
            v-if="selectedIds.length > 0"
            size="small"
            :loading="loadingSeatMap"
            @click="loadSeatMap"
          >{{ seatMapLoaded ? '刷新座位图' : '加载座位图' }}</el-button>
        </div>
      </template>

      <div v-if="!seatMapLoaded" class="empty-tip">
        <span v-if="selectedIds.length === 0">请先选择乘客后再选座</span>
        <span v-else>点击「加载座位图」查看并选择具体座位（也可跳过，系统自动分配）</span>
      </div>

      <template v-else>
        <SeatMap
          :carriages="seatMapData.carriages"
          :seat-type="ticketStore.selectedSeatType"
          :max-select="selectedIds.length"
          v-model="selectedSeatItems"
        />
        <div class="seat-hint" v-if="selectedSeatItems.length < selectedIds.length">
          <el-alert
            :title="`已选 ${selectedSeatItems.length} 个座位，共 ${selectedIds.length} 位乘客。未选座的乘客将由系统自动分配座位。`"
            type="info"
            :closable="false"
            show-icon
          />
        </div>
      </template>
    </el-card>

    <!-- 费用汇总 -->
    <el-card class="price-card">
      <div class="price-row">
        <span>票价</span>
        <span>¥{{ unitPrice }} × {{ selectedIds.length }} 人</span>
      </div>
      <div class="price-total">
        合计：<strong>¥{{ totalAmount }}</strong>
      </div>
      <el-button
        type="danger"
        size="large"
        :loading="submitting"
        :disabled="selectedIds.length === 0"
        @click="submitOrder"
        style="width:100%;margin-top:16px"
      >
        立即购票
      </el-button>
    </el-card>

    <!-- 添加乘客弹窗 -->
    <el-dialog v-model="showAddPassenger" title="新增乘客" width="420px">
      <el-form :model="newPassenger" label-width="80px">
        <el-form-item label="姓名"><el-input v-model="newPassenger.real_name" /></el-form-item>
        <el-form-item label="身份证"><el-input v-model="newPassenger.id_card" maxlength="18" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="newPassenger.phone" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddPassenger = false">取消</el-button>
        <el-button type="primary" @click="addPassenger">确认添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useTicketStore } from '@/stores/ticket'
import { passengerApi } from '@/api/passenger'
import { orderApi } from '@/api/order'
import api from '@/api/index'
import SeatMap from '@/components/SeatMap.vue'

const router = useRouter()
const ticketStore = useTicketStore()
const train = computed(() => ticketStore.selectedTrain)

const seatTypeMap = { business: '商务座', first: '一等座', second: '二等座' }
const passengers = ref([])
const selectedIds = ref([])
const showAddPassenger = ref(false)
const submitting = ref(false)
const newPassenger = reactive({ real_name: '', id_card: '', phone: '' })

// 选座相关
const seatMapLoaded = ref(false)
const loadingSeatMap = ref(false)
const seatMapData = ref({ carriages: [] })
const selectedSeatItems = ref([])  // [{id, carriage_no, seat_no}]

const unitPrice = computed(() => {
  const seat = train.value?.seats?.find(s => s.seat_type === ticketStore.selectedSeatType)
  return seat?.price || 0
})
const totalAmount = computed(() => (unitPrice.value * selectedIds.value.length).toFixed(2))

onMounted(async () => {
  if (!train.value) { router.push('/'); return }
  passengers.value = await passengerApi.getPassengers()
})

// 乘客数减少时，同步裁剪已选座位
watch(selectedIds, (ids) => {
  if (selectedSeatItems.value.length > ids.length) {
    selectedSeatItems.value = selectedSeatItems.value.slice(0, ids.length)
  }
})

function togglePassenger(id) {
  const idx = selectedIds.value.indexOf(id)
  idx === -1 ? selectedIds.value.push(id) : selectedIds.value.splice(idx, 1)
}

function maskIdCard(idCard) {
  return idCard.replace(/(\d{6})\d{8}(\d{4})/, '$1********$2')
}

async function addPassenger() {
  await passengerApi.createPassenger(newPassenger)
  passengers.value = await passengerApi.getPassengers()
  showAddPassenger.value = false
  ElMessage.success('乘客添加成功')
}

async function loadSeatMap() {
  if (!train.value) return
  loadingSeatMap.value = true
  try {
    const data = await api.get(`/schedules/${train.value.schedule_id}/seats`, {
      params: {
        seat_type: ticketStore.selectedSeatType,
        from_station_id: ticketStore.searchParams.from_station_id,
        to_station_id: ticketStore.searchParams.to_station_id,
      },
    })
    seatMapData.value = data
    seatMapLoaded.value = true
    selectedSeatItems.value = []
    if (data.carriages.length === 0) {
      ElMessage.warning('该车次暂无座位数据，将由系统自动分配')
    }
  } catch (e) {
    ElMessage.error('加载座位图失败：' + e)
  } finally {
    loadingSeatMap.value = false
  }
}

async function submitOrder() {
  if (selectedIds.value.length === 0) { ElMessage.warning('请至少选择一位乘客'); return }
  submitting.value = true
  try {
    const tickets = selectedIds.value.map((passengerId, index) => {
      const seatItem = selectedSeatItems.value[index]
      return {
        passenger_id: passengerId,
        seat_type: ticketStore.selectedSeatType,
        ...(seatItem ? { seat_id: seatItem.id } : {}),
      }
    })

    const result = await orderApi.createOrder({
      schedule_id: train.value.schedule_id,
      from_station_id: ticketStore.searchParams.from_station_id,
      to_station_id: ticketStore.searchParams.to_station_id,
      tickets,
    })
    ElMessage.success('购票成功！')
    ticketStore.clear()
    router.push({ name: 'OrderDetail', params: { id: result.order_id } })
  } catch (e) {
    ElMessage.error('购票失败：' + e)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.container { max-width: 800px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; font-size: 22px; }
.trip-card, .passenger-card, .seat-card, .price-card { margin-bottom: 16px; }
.trip-info { display: flex; align-items: center; gap: 20px; flex-wrap: wrap; }
.train-badge { background: #f56c6c; color: #fff; padding: 4px 12px; border-radius: 20px; font-weight: bold; }
.trip-time { display: flex; flex-direction: column; align-items: center; }
.time { font-size: 24px; font-weight: bold; }
.station { color: #666; font-size: 13px; }
.trip-arrow { font-size: 24px; color: #ccc; }
.seat-type { color: #409eff; font-weight: bold; }
.card-header { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.seat-tip { font-size: 13px; flex: 1; }
.passenger-item { display: flex; align-items: center; gap: 12px; padding: 12px; border: 2px solid transparent; border-radius: 8px; cursor: pointer; margin-bottom: 8px; }
.passenger-item:hover { border-color: #c6e2ff; }
.passenger-item.selected { border-color: #409eff; background: #ecf5ff; }
.p-name { font-weight: bold; }
.p-id { color: #999; font-size: 13px; flex: 1; }
.price-row { display: flex; justify-content: space-between; margin-bottom: 8px; color: #666; }
.price-total { text-align: right; font-size: 18px; }
.price-total strong { color: #f56c6c; font-size: 24px; }
.empty-tip { color: #999; text-align: center; padding: 20px; }
.seat-hint { margin-top: 12px; }
</style>
