<template>
  <div class="seat-map">
    <!-- 车厢切换 -->
    <div class="carriage-tabs">
      <button
        v-for="c in carriages"
        :key="c.carriage_no"
        class="carriage-tab"
        :class="{ active: c.carriage_no === activeCarriage }"
        @click="activeCarriage = c.carriage_no"
      >
        {{ c.carriage_no }}车
      </button>
    </div>

    <!-- 图例 -->
    <div class="legend">
      <span class="legend-item"><span class="seat-demo available"></span>可选</span>
      <span class="legend-item"><span class="seat-demo occupied"></span>已售</span>
      <span class="legend-item"><span class="seat-demo selected"></span>已选</span>
    </div>

    <!-- 座位图 -->
    <div class="carriage-view" v-if="currentCarriage">
      <div class="carriage-header">
        <span>{{ activeCarriage }}车厢</span>
        <span class="seat-count">可选 {{ availableCount }} 个</span>
      </div>

      <!-- 高铁座位布局：A B C | D F（靠窗/中间/走廊|走廊/靠窗） -->
      <div class="seat-grid">
        <!-- 列标题 -->
        <div class="col-header">
          <span v-for="col in seatColumns" :key="col" class="col-label">{{ col }}</span>
        </div>

        <!-- 按行分组渲染 -->
        <div
          v-for="row in seatRows"
          :key="row"
          class="seat-row"
        >
          <span class="row-label">{{ row }}</span>
          <template v-for="col in seatColumns" :key="col">
            <!-- 走廊间隔 -->
            <span v-if="col === '|'" class="aisle"></span>
            <button
              v-else
              class="seat-btn"
              :class="getSeatClass(row, col)"
              :disabled="isSeatOccupied(row, col)"
              :title="getSeatTitle(row, col)"
              @click="selectSeat(row, col)"
            >
              {{ col }}
            </button>
          </template>
        </div>
      </div>
    </div>

    <!-- 已选座位汇总 -->
    <div class="selected-summary" v-if="selectedSeats.length > 0">
      <div class="summary-label">已选座位：</div>
      <div class="summary-tags">
        <el-tag
          v-for="(s, i) in selectedSeats"
          :key="i"
          closable
          type="primary"
          @close="removeSelected(i)"
          style="margin:2px 4px"
        >
          {{ activeCarriage }}车 {{ s.seat_no }}
        </el-tag>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  carriages: { type: Array, default: () => [] },  // [{carriage_no, seats:[{id,seat_no,occupied,...}]}]
  seatType: { type: String, default: 'second' },
  maxSelect: { type: Number, default: 1 },        // 最多选几个（等于乘客数）
  modelValue: { type: Array, default: () => [] },  // [{id, carriage_no, seat_no}]
})
const emit = defineEmits(['update:modelValue'])

const activeCarriage = ref(props.carriages[0]?.carriage_no ?? 1)

watch(() => props.carriages, (v) => {
  if (v.length && !v.find(c => c.carriage_no === activeCarriage.value)) {
    activeCarriage.value = v[0].carriage_no
  }
})

const currentCarriage = computed(() =>
  props.carriages.find(c => c.carriage_no === activeCarriage.value)
)

// 座位列定义（高铁布局）
const seatColumnsMap = {
  business: ['A', '|', 'C', 'F'],          // 商务座：1+2布局（每排3座）
  first: ['A', 'C', '|', 'D', 'F'],        // 一等座：2+2布局
  second: ['A', 'B', 'C', '|', 'D', 'F'], // 二等座：3+2布局
}
const seatColumns = computed(() => seatColumnsMap[props.seatType] || seatColumnsMap.second)

// 从座位列表推断行号列表
const seatRows = computed(() => {
  if (!currentCarriage.value) return []
  const rows = new Set()
  for (const seat of currentCarriage.value.seats) {
    // seat_no 格式：01A, 02C 等，行号为数字前缀
    const match = seat.seat_no.match(/^(\d+)/)
    if (match) rows.add(match[1])
  }
  return [...rows].sort((a, b) => parseInt(a) - parseInt(b))
})

// 座位查找：row(字符串数字) + col(字母)
function findSeat(row, col) {
  if (!currentCarriage.value) return null
  const seatNo = row.padStart(2, '0') + col
  return currentCarriage.value.seats.find(s => s.seat_no === seatNo)
}

function isSeatOccupied(row, col) {
  const seat = findSeat(row, col)
  return !seat || seat.occupied
}

function isSelected(row, col) {
  const seat = findSeat(row, col)
  if (!seat) return false
  return props.modelValue.some(s => s.id === seat.id)
}

function getSeatClass(row, col) {
  if (isSeatOccupied(row, col)) return 'occupied'
  if (isSelected(row, col)) return 'selected'
  return 'available'
}

function getSeatTitle(row, col) {
  const seat = findSeat(row, col)
  if (!seat) return ''
  if (seat.occupied) return '已售'
  const side = seat.window_side ? { A: '靠窗', F: '靠窗', B: '中间', D: '中间', C: '靠走廊' }[col] || '' : ''
  return `${activeCarriage.value}车${seat.seat_no}${side ? ' · ' + side : ''}`
}

const selectedSeats = computed(() => props.modelValue)

const availableCount = computed(() => {
  if (!currentCarriage.value) return 0
  return currentCarriage.value.seats.filter(s => !s.occupied).length
})

function selectSeat(row, col) {
  const seat = findSeat(row, col)
  if (!seat || seat.occupied) return

  const selected = [...props.modelValue]
  const existIdx = selected.findIndex(s => s.id === seat.id)

  if (existIdx !== -1) {
    // 取消选中
    selected.splice(existIdx, 1)
  } else {
    if (selected.length >= props.maxSelect) {
      // 超出乘客数：替换最后一个
      selected.splice(selected.length - 1, 1)
    }
    selected.push({ id: seat.id, carriage_no: activeCarriage.value, seat_no: seat.seat_no })
  }
  emit('update:modelValue', selected)
}

function removeSelected(index) {
  const selected = [...props.modelValue]
  selected.splice(index, 1)
  emit('update:modelValue', selected)
}
</script>

<style scoped>
.seat-map { font-size: 14px; }

/* 车厢标签 */
.carriage-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.carriage-tab {
  padding: 4px 14px;
  border: 1px solid #dcdfe6;
  border-radius: 16px;
  background: #fff;
  cursor: pointer;
  font-size: 13px;
  transition: all .15s;
}
.carriage-tab:hover { border-color: #409eff; color: #409eff; }
.carriage-tab.active { background: #409eff; color: #fff; border-color: #409eff; }

/* 图例 */
.legend {
  display: flex;
  gap: 16px;
  margin-bottom: 10px;
  font-size: 12px;
  color: #666;
}
.legend-item { display: flex; align-items: center; gap: 4px; }
.seat-demo {
  display: inline-block;
  width: 18px;
  height: 18px;
  border-radius: 3px;
}
.seat-demo.available { background: #e8f5e9; border: 1px solid #81c784; }
.seat-demo.occupied  { background: #f5f5f5; border: 1px solid #bdbdbd; }
.seat-demo.selected  { background: #e3f2fd; border: 2px solid #1976d2; }

/* 车厢视图 */
.carriage-header {
  display: flex;
  justify-content: space-between;
  font-weight: bold;
  margin-bottom: 8px;
  color: #333;
}
.seat-count { color: #4caf50; font-weight: normal; font-size: 13px; }

/* 座位网格 */
.seat-grid { display: inline-block; }
.col-header {
  display: flex;
  gap: 4px;
  margin-bottom: 4px;
  padding-left: 32px;
}
.col-label {
  width: 36px;
  text-align: center;
  font-size: 12px;
  color: #999;
  font-weight: bold;
}

.seat-row {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 4px;
}
.row-label {
  width: 28px;
  text-align: right;
  font-size: 12px;
  color: #999;
  padding-right: 4px;
}
.aisle { width: 16px; }

.seat-btn {
  width: 36px;
  height: 36px;
  border-radius: 4px;
  border: 1px solid #81c784;
  background: #e8f5e9;
  cursor: pointer;
  font-size: 12px;
  font-weight: bold;
  color: #388e3c;
  transition: all .15s;
  display: flex;
  align-items: center;
  justify-content: center;
}
.seat-btn:hover:not(:disabled) {
  background: #c8e6c9;
  transform: scale(1.08);
}
.seat-btn.selected {
  background: #e3f2fd;
  border: 2px solid #1976d2;
  color: #1976d2;
}
.seat-btn.occupied {
  background: #f5f5f5;
  border-color: #bdbdbd;
  color: #bdbdbd;
  cursor: not-allowed;
}

/* 已选汇总 */
.selected-summary {
  display: flex;
  align-items: center;
  margin-top: 12px;
  flex-wrap: wrap;
}
.summary-label { color: #666; margin-right: 6px; }
.summary-tags { display: flex; flex-wrap: wrap; }
</style>
