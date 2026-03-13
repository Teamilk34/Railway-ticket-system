<template>
  <div class="home">
    <!-- Hero Banner -->
    <div class="banner">
      <h1>中国高铁购票</h1>
      <p>安全、便捷、快速的购票体验</p>
    </div>

    <!-- 查票表单 -->
    <div class="search-box">
      <el-card shadow="always">
        <h2 class="search-title">购买车票</h2>
        <el-form :model="form" label-width="0">
          <el-row :gutter="16">
            <el-col :span="6">
              <el-form-item>
                <el-autocomplete
                  v-model="form.from_station_name"
                  :fetch-suggestions="queryStations"
                  placeholder="出发站"
                  style="width:100%"
                  @select="(item) => { form.from_station_id = item.id; form.from_station_name = item.name }"
                  value-key="name"
                  clearable
                >
                  <template #prepend>出发</template>
                </el-autocomplete>
              </el-form-item>
            </el-col>
            <el-col :span="2" style="text-align:center;line-height:40px;">
              <el-button circle @click="swapStations" :icon="'Switch'" size="small" />
            </el-col>
            <el-col :span="6">
              <el-form-item>
                <el-autocomplete
                  v-model="form.to_station_name"
                  :fetch-suggestions="queryStations"
                  placeholder="到达站"
                  style="width:100%"
                  @select="(item) => { form.to_station_id = item.id; form.to_station_name = item.name }"
                  value-key="name"
                  clearable
                >
                  <template #prepend>到达</template>
                </el-autocomplete>
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item>
                <el-date-picker
                  v-model="form.travel_date"
                  type="date"
                  placeholder="出发日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                  :disabled-date="disablePastDate"
                  style="width:100%"
                />
              </el-form-item>
            </el-col>
            <el-col :span="4">
              <el-button type="primary" size="large" @click="handleSearch" style="width:100%">
                查询车票
              </el-button>
            </el-col>
          </el-row>
        </el-form>
      </el-card>
    </div>

    <!-- 今日车次实时看板 -->
    <div class="schedule-board">
      <div class="board-header">
        <span class="board-title">今日实时车次</span>
        <span class="board-sub">{{ today }} · 仅显示未发车车次 · 按发车时间排序</span>
        <el-button size="small" :loading="boardLoading" @click="loadBoard" style="margin-left:auto">刷新</el-button>
      </div>

      <div class="board-wrap" v-loading="boardLoading">
        <!-- 表头 -->
        <div class="board-row board-head">
          <span class="col-train">车次</span>
          <span class="col-origin">始发站</span>
          <span class="col-depart">出发</span>
          <span class="col-arrow"></span>
          <span class="col-dest">终点站</span>
          <span class="col-arrive">到达</span>
          <span class="col-duration">历时</span>
          <span class="col-stops">经停</span>
        </div>

        <!-- 滚动区（固定5行高度，可滚动） -->
        <div class="board-scroll">
          <div v-if="todaySchedules.length === 0 && !boardLoading" class="board-empty">
            暂无今日未发车车次
          </div>
          <div
            v-for="(row, i) in todaySchedules"
            :key="row.schedule_id"
            class="board-row"
            :class="{ 'row-alt': i % 2 === 1 }"
          >
            <span class="col-train">
              <span class="train-badge" :class="`type-${row.train_type}`">{{ row.train_type }}</span>
              <span class="train-num">{{ row.train_number }}</span>
            </span>
            <span class="col-origin">{{ row.origin }}</span>
            <span class="col-depart time-text">{{ row.depart_time }}</span>
            <span class="col-arrow arrow-icon">→</span>
            <span class="col-dest">{{ row.destination }}</span>
            <span class="col-arrive time-text">{{ row.arrive_time || '--' }}</span>
            <span class="col-duration">{{ formatDuration(row.duration_minutes) }}</span>
            <span class="col-stops">{{ row.stop_count }} 站</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { scheduleApi } from '@/api/schedule'
import { useTicketStore } from '@/stores/ticket'

const router = useRouter()
const ticketStore = useTicketStore()

const form = reactive({
  from_station_id: null,
  from_station_name: '',
  to_station_id: null,
  to_station_name: '',
  travel_date: '',
})

const today = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' }).replace(/\//g, '-')
const todaySchedules = ref([])
const boardLoading = ref(false)

async function loadBoard() {
  boardLoading.value = true
  try {
    todaySchedules.value = await scheduleApi.getTodaySchedules()
  } catch {
    // 静默失败，不影响查票主功能
  } finally {
    boardLoading.value = false
  }
}

function formatDuration(minutes) {
  if (!minutes) return '--'
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h > 0 ? `${h}时${m > 0 ? m + '分' : ''}` : `${m}分`
}

async function queryStations(keyword, cb) {
  if (!keyword) { cb([]); return }
  const stations = await scheduleApi.getStations(keyword)
  cb(stations)
}

function swapStations() {
  const { from_station_id, from_station_name, to_station_id, to_station_name } = form
  form.from_station_id = to_station_id
  form.from_station_name = to_station_name
  form.to_station_id = from_station_id
  form.to_station_name = from_station_name
}

function disablePastDate(date) {
  return date < new Date(new Date().setHours(0, 0, 0, 0))
}

function handleSearch() {
  if (!form.from_station_id || !form.to_station_id || !form.travel_date) {
    ElMessage.warning('请填写出发站、到达站和出发日期')
    return
  }
  if (form.from_station_id === form.to_station_id) {
    ElMessage.warning('出发站和到达站不能相同')
    return
  }
  ticketStore.setSearch(form)
  router.push({
    name: 'SearchResult',
    query: {
      from: form.from_station_id,
      to: form.to_station_id,
      date: form.travel_date,
    }
  })
}

onMounted(loadBoard)
</script>

<style scoped>
.banner {
  background: linear-gradient(135deg, #1d6fa4, #0d4d7a);
  color: #fff;
  text-align: center;
  padding: 80px 20px;
}
.banner h1 { font-size: 42px; margin-bottom: 12px; }
.banner p { font-size: 18px; opacity: .8; }
.search-box { max-width: 900px; margin: -30px auto 40px; padding: 0 20px; position: relative; z-index: 10; }
.search-title { font-size: 18px; margin-bottom: 20px; color: #333; }

/* ── 今日车次看板 ── */
.schedule-board {
  max-width: 900px;
  margin: 0 auto 60px;
  padding: 0 20px;
}

.board-header {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  gap: 10px;
}
.board-title {
  font-size: 17px;
  font-weight: bold;
  color: #1d6fa4;
}
.board-sub {
  font-size: 13px;
  color: #999;
}

.board-wrap {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,.06);
}

/* 行通用 */
.board-row {
  display: grid;
  grid-template-columns: 110px 90px 68px 28px 90px 68px 80px 58px;
  align-items: center;
  padding: 0 16px;
  height: 48px;
  font-size: 14px;
  border-bottom: 1px solid #f0f0f0;
}
.board-row:last-child { border-bottom: none; }

/* 表头 */
.board-head {
  background: #f5f7fa;
  color: #606266;
  font-weight: 600;
  font-size: 13px;
  height: 40px;
}

/* 滚动区：固定5行高度 */
.board-scroll {
  height: calc(48px * 5);   /* 5行 */
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: #c0c4cc transparent;
}
.board-scroll::-webkit-scrollbar { width: 5px; }
.board-scroll::-webkit-scrollbar-thumb { background: #c0c4cc; border-radius: 3px; }

.row-alt { background: #fafbfc; }

.board-empty {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
  font-size: 14px;
}

/* 列样式 */
.col-train { display: flex; align-items: center; gap: 5px; }
.train-badge {
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 12px;
  font-weight: bold;
  color: #fff;
}
.type-G { background: #e04c4c; }
.type-D { background: #e07d1a; }
.type-C { background: #1a8fe0; }
.type-Z { background: #1a7a3a; }
.type-T { background: #7a3aaa; }

.train-num { font-weight: 600; color: #303133; }
.col-origin, .col-dest { font-weight: 500; color: #303133; }
.time-text { font-size: 15px; font-weight: bold; color: #1d6fa4; }
.arrow-icon { color: #c0c4cc; font-size: 16px; text-align: center; }
.col-duration { color: #909399; font-size: 13px; }
.col-stops { color: #909399; font-size: 13px; }
</style>
