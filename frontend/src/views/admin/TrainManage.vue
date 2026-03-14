<template>
  <div class="container">
    <h2 class="page-title">列车管理</h2>
    <el-menu mode="horizontal" style="margin-bottom:20px">
      <el-menu-item @click="$router.push('/admin')">数据概览</el-menu-item>
      <el-menu-item @click="$router.push('/admin/trains')">列车管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/schedules')">班次管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/orders')">订单管理</el-menu-item>
    </el-menu>

    <!-- 操作栏 -->
    <div class="toolbar">
      <el-button type="primary" @click="openCreateDialog">+ 新增列车</el-button>
      <el-input
        v-model="searchText"
        placeholder="搜索车次号..."
        style="width:220px;margin-left:12px"
        clearable
      />
      <el-button
        style="margin-left:auto"
        type="warning"
        :loading="generatingAll"
        @click="generateAllSeats"
      >一键生成全部座位数据</el-button>
    </div>

    <!-- 列车列表 -->
    <el-table :data="filteredTrains" v-loading="loading" border style="margin-top:16px">
      <el-table-column prop="train_number" label="车次" width="90" />
      <el-table-column prop="train_type" label="类型" width="70" />
      <el-table-column label="商务座" prop="total_seats_business" width="80" align="center" />
      <el-table-column label="一等座" prop="total_seats_first" width="80" align="center" />
      <el-table-column label="二等座" prop="total_seats_second" width="80" align="center" />
      <el-table-column label="经停站" width="80" align="center">
        <template #default="{ row }">{{ row.stops.length }} 站</template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
            {{ row.is_active ? '运营中' : '已停用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="260">
        <template #default="{ row }">
          <el-button size="small" @click="openStopDialog(row)">经停站</el-button>
          <el-button size="small" type="primary" @click="openEditDialog(row)">编辑</el-button>
          <el-button size="small" type="success" :loading="row._genLoading" @click="generateSeats(row)">生成座位</el-button>
          <el-button
            size="small"
            :type="row.is_active ? 'danger' : 'success'"
            @click="toggleActive(row)"
          >{{ row.is_active ? '停用' : '启用' }}</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/编辑列车对话框 -->
    <el-dialog v-model="trainDialogVisible" :title="editingTrain ? '编辑列车' : '新增列车'" width="480px">
      <el-form :model="trainForm" label-width="90px" :rules="trainRules" ref="trainFormRef">
        <el-form-item label="车次号" prop="train_number">
          <el-input v-model="trainForm.train_number" :disabled="!!editingTrain" placeholder="如 G1、D301" />
        </el-form-item>
        <el-form-item label="列车类型" prop="train_type">
          <el-select v-model="trainForm.train_type" style="width:100%">
            <el-option v-for="t in trainTypes" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="商务座数">
          <el-input-number v-model="trainForm.total_seats_business" :min="0" />
        </el-form-item>
        <el-form-item label="一等座数">
          <el-input-number v-model="trainForm.total_seats_first" :min="0" />
        </el-form-item>
        <el-form-item label="二等座数">
          <el-input-number v-model="trainForm.total_seats_second" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="trainDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveTrain">保存</el-button>
      </template>
    </el-dialog>

    <!-- 经停站管理对话框 -->
    <el-dialog v-model="stopDialogVisible" :title="`${currentTrain?.train_number} 经停站配置`" width="720px">
      <div style="margin-bottom:12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <el-select v-model="newStop.station_id" filterable placeholder="选择车站" style="width:200px">
          <el-option
            v-for="s in stations"
            :key="s.id"
            :label="`${s.name}（${s.city}）`"
            :value="s.id"
          />
        </el-select>
        <el-input v-model="newStop.arrive_time" placeholder="到达 HH:MM" style="width:120px" />
        <el-input v-model="newStop.depart_time" placeholder="出发 HH:MM" style="width:120px" />
        <el-input-number v-model="newStop.distance_km" :min="0" placeholder="距起点km" style="width:130px" controls-position="right" />
        <el-button type="primary" @click="addStop">添加</el-button>
      </div>

      <el-table :data="editingStops" border size="small">
        <el-table-column label="站序" width="55" align="center">
          <template #default="{ $index }">{{ $index }}</template>
        </el-table-column>
        <el-table-column label="车站">
          <template #default="{ row }">{{ stationName(row.station_id) }}</template>
        </el-table-column>
        <el-table-column label="到达" prop="arrive_time" width="90" />
        <el-table-column label="出发" prop="depart_time" width="90" />
        <el-table-column label="里程(km)" prop="distance_km" width="90" align="center" />
        <el-table-column label="操作" width="80" align="center">
          <template #default="{ $index }">
            <el-button size="small" type="danger" @click="removeStop($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="stopDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveStops">保存经停站</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api/index'

const trainTypes = ['G', 'D', 'C', 'Z', 'T']

const loading = ref(false)
const saving = ref(false)
const generatingAll = ref(false)
const trains = ref([])
const stations = ref([])
const searchText = ref('')

const trainDialogVisible = ref(false)
const stopDialogVisible = ref(false)
const editingTrain = ref(null)
const currentTrain = ref(null)
const editingStops = ref([])

const trainFormRef = ref(null)
const trainForm = ref({
  train_number: '',
  train_type: 'G',
  total_seats_business: 0,
  total_seats_first: 0,
  total_seats_second: 0,
})
const trainRules = {
  train_number: [{ required: true, message: '请输入车次号', trigger: 'blur' }],
  train_type: [{ required: true, message: '请选择列车类型', trigger: 'change' }],
}

const newStop = ref({ station_id: null, arrive_time: '', depart_time: '', distance_km: 0 })

const filteredTrains = computed(() => {
  if (!searchText.value) return trains.value
  const kw = searchText.value.toUpperCase()
  return trains.value.filter(t => t.train_number.toUpperCase().includes(kw))
})

function stationName(id) {
  const s = stations.value.find(s => s.id === id)
  return s ? s.name : String(id)
}

async function loadData() {
  loading.value = true
  try {
    const [trainData, stationData] = await Promise.all([
      api.get('/admin/trains'),
      api.get('/admin/stations'),
    ])
    trains.value = trainData
    stations.value = stationData
  } catch (e) {
    ElMessage.error('数据加载失败')
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  editingTrain.value = null
  trainForm.value = { train_number: '', train_type: 'G', total_seats_business: 0, total_seats_first: 0, total_seats_second: 0 }
  trainDialogVisible.value = true
}

function openEditDialog(row) {
  editingTrain.value = row
  trainForm.value = {
    train_number: row.train_number,
    train_type: row.train_type,
    total_seats_business: row.total_seats_business,
    total_seats_first: row.total_seats_first,
    total_seats_second: row.total_seats_second,
  }
  trainDialogVisible.value = true
}

async function saveTrain() {
  await trainFormRef.value.validate()
  saving.value = true
  try {
    if (editingTrain.value) {
      await api.put(`/admin/trains/${editingTrain.value.id}`, {
        train_type: trainForm.value.train_type,
        total_seats_business: trainForm.value.total_seats_business,
        total_seats_first: trainForm.value.total_seats_first,
        total_seats_second: trainForm.value.total_seats_second,
      })
      ElMessage.success('更新成功')
    } else {
      await api.post('/admin/trains', trainForm.value)
      ElMessage.success('创建成功')
    }
    trainDialogVisible.value = false
    await loadData()
  } catch (e) {
    ElMessage.error(e || '操作失败')
  } finally {
    saving.value = false
  }
}

async function toggleActive(row) {
  const action = row.is_active ? '停用' : '启用'
  await ElMessageBox.confirm(`确定要${action}列车 ${row.train_number} 吗？`, '确认', { type: 'warning' })
  try {
    await api.put(`/admin/trains/${row.id}`, { is_active: !row.is_active })
    ElMessage.success(`${action}成功`)
    await loadData()
  } catch (e) {
    ElMessage.error(e || '操作失败')
  }
}

function openStopDialog(row) {
  currentTrain.value = row
  editingStops.value = row.stops.map(s => ({ ...s }))
  stopDialogVisible.value = true
}

function addStop() {
  if (!newStop.value.station_id) {
    ElMessage.warning('请选择车站')
    return
  }
  editingStops.value.push({
    station_id: newStop.value.station_id,
    stop_order: editingStops.value.length,
    arrive_time: newStop.value.arrive_time || null,
    depart_time: newStop.value.depart_time || null,
    arrive_day_offset: 0,
    depart_day_offset: 0,
    distance_km: newStop.value.distance_km || 0,
  })
  newStop.value = { station_id: null, arrive_time: '', depart_time: '', distance_km: 0 }
}

function removeStop(index) {
  editingStops.value.splice(index, 1)
  editingStops.value.forEach((s, i) => { s.stop_order = i })
}

async function saveStops() {
  saving.value = true
  try {
    const payload = editingStops.value.map((s, i) => ({
      station_id: s.station_id,
      stop_order: i,
      arrive_time: s.arrive_time || null,
      depart_time: s.depart_time || null,
      arrive_day_offset: s.arrive_day_offset || 0,
      depart_day_offset: s.depart_day_offset || 0,
      distance_km: s.distance_km || 0,
    }))
    await api.put(`/admin/trains/${currentTrain.value.id}/stops`, payload)
    ElMessage.success('经停站保存成功')
    stopDialogVisible.value = false
    await loadData()
  } catch (e) {
    ElMessage.error(e || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(loadData)

async function generateSeats(row) {
  row._genLoading = true
  try {
    const result = await api.post(`/admin/trains/${row.id}/generate-seats`)
    ElMessage.success(`${row.train_number} 座位生成完成，共 ${result.created} 个座位`)
  } catch (e) {
    ElMessage.error(e || '生成失败')
  } finally {
    row._genLoading = false
  }
}

async function generateAllSeats() {
  await ElMessageBox.confirm(
    '将为所有启用列车重新生成座位数据（会清除已有数据），确定继续？',
    '一键生成座位',
    { type: 'warning' }
  )
  generatingAll.value = true
  try {
    const result = await api.post('/admin/trains/generate-seats/all')
    ElMessage.success(`全部生成完成，共 ${result.total} 个座位（${result.trains.length} 列列车）`)
  } catch (e) {
    ElMessage.error(e || '生成失败')
  } finally {
    generatingAll.value = false
  }
}
</script>

<style scoped>
.container { max-width: 1100px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
.toolbar { display: flex; align-items: center; }
</style>
