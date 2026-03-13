<template>
  <el-card class="train-card" shadow="hover">
    <div class="train-info">
      <div class="train-number">
        <span class="badge" :class="train.train_type.toLowerCase()">{{ train.train_type }}</span>
        {{ train.train_number }}
      </div>
      <div class="time-section">
        <div class="time-block">
          <div class="time">{{ train.depart_time }}</div>
          <div class="station">{{ train.from_station }}</div>
        </div>
        <div class="duration">
          <div class="line"></div>
          <div class="mins">{{ formatDuration(train.duration_minutes) }}</div>
        </div>
        <div class="time-block">
          <div class="time">{{ train.arrive_time }}</div>
          <div class="station">{{ train.to_station }}</div>
        </div>
      </div>
      <div class="seats">
        <div
          v-for="seat in train.seats"
          :key="seat.seat_type"
          class="seat-item"
          :class="{ disabled: seat.available_seats === 0 }"
        >
          <div class="seat-type">{{ seat.seat_type_name }}</div>
          <div class="seat-price">¥{{ seat.price }}</div>
          <div class="seat-count" :class="seat.available_seats < 10 ? 'few' : ''">
            {{ seat.available_seats > 0 ? `余${seat.available_seats}张` : '无票' }}
          </div>
          <el-button
            type="primary"
            size="small"
            :disabled="seat.available_seats === 0"
            @click="$emit('book', train, seat.seat_type)"
          >预订</el-button>
        </div>
      </div>
    </div>
  </el-card>
</template>

<script setup>
defineProps({ train: Object })
defineEmits(['book'])

function formatDuration(minutes) {
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h > 0 ? `${h}时${m}分` : `${m}分`
}
</script>

<style scoped>
.train-card { margin-bottom: 12px; }
.train-info { display: flex; align-items: center; gap: 24px; }
.train-number { min-width: 80px; font-size: 18px; font-weight: bold; }
.badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 12px; color: #fff; margin-right: 4px; }
.badge.g { background: #f56c6c; }
.badge.d { background: #409eff; }
.badge.c { background: #67c23a; }
.time-section { display: flex; align-items: center; gap: 16px; flex: 1; }
.time-block { text-align: center; }
.time { font-size: 24px; font-weight: bold; }
.station { color: #666; font-size: 13px; }
.duration { flex: 1; display: flex; flex-direction: column; align-items: center; }
.line { width: 100%; height: 1px; background: #ddd; }
.mins { color: #999; font-size: 12px; margin-top: 4px; }
.seats { display: flex; gap: 12px; }
.seat-item { text-align: center; padding: 8px 16px; border: 1px solid #eee; border-radius: 8px; }
.seat-item.disabled { opacity: .5; }
.seat-type { font-size: 13px; color: #666; }
.seat-price { font-size: 16px; font-weight: bold; color: #f56c6c; }
.seat-count { font-size: 12px; color: #67c23a; }
.seat-count.few { color: #e6a23c; }
</style>
