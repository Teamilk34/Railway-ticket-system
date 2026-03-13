<template>
  <div class="search-result container">
    <el-card class="search-bar">
      <span>{{ route.query.from_name }} → {{ route.query.to_name }}</span>
      <span class="date-tag">{{ route.query.date }}</span>
      <el-button @click="$router.back()" size="small">修改查询</el-button>
    </el-card>

    <div v-if="loading" class="loading-box">
      <el-skeleton :rows="4" animated />
    </div>

    <div v-else-if="trains.length === 0" class="empty">
      <el-empty description="该日期暂无可用车次" />
    </div>

    <div v-else>
      <div class="result-count">共找到 {{ trains.length }} 个车次</div>
      <TrainCard
        v-for="train in trains"
        :key="train.schedule_id"
        :train="train"
        @book="handleBook"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { scheduleApi } from '@/api/schedule'
import { useTicketStore } from '@/stores/ticket'
import { useAuthStore } from '@/stores/auth'
import TrainCard from '@/components/ticket/TrainCard.vue'

const route = useRoute()
const router = useRouter()
const ticketStore = useTicketStore()
const auth = useAuthStore()
const trains = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    trains.value = await scheduleApi.searchTrains({
      from_station_id: route.query.from,
      to_station_id: route.query.to,
      travel_date: route.query.date,
    })
  } catch (e) {
    ElMessage.error('查询失败：' + e)
  } finally {
    loading.value = false
  }
})

function handleBook(train, seatType) {
  if (!auth.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push({ name: 'Login', query: { redirect: route.fullPath } })
    return
  }
  ticketStore.selectTrain(train, seatType)
  router.push({ name: 'OrderConfirm' })
}
</script>

<style scoped>
.container { max-width: 1000px; margin: 0 auto; padding: 0 20px; }
.search-bar { margin-bottom: 16px; display: flex; align-items: center; gap: 16px; }
.date-tag { background: #ecf5ff; color: #409eff; padding: 2px 10px; border-radius: 12px; font-size: 14px; }
.loading-box { padding: 40px; }
.result-count { color: #666; margin-bottom: 12px; font-size: 14px; }
</style>
