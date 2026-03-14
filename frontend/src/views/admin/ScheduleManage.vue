<template>
  <div class="container">
    <h2 class="page-title">班次管理</h2>
    <el-menu mode="horizontal" style="margin-bottom:20px">
      <el-menu-item @click="$router.push('/admin')">数据概览</el-menu-item>
      <el-menu-item @click="$router.push('/admin/trains')">列车管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/schedules')">班次管理</el-menu-item>
      <el-menu-item @click="$router.push('/admin/orders')">订单管理</el-menu-item>
    </el-menu>

    <!-- 查询筛选 -->
    <div class="toolbar">
      <el-select v-model="filterTrainId" clearable placeholder="选择列车" style="width:160px" @change="loadSchedules">
        <el-option v-for="t in trains" :key="t.id" :label="t.train_number" :value="t.id" />
      </el-select>
      <el-date-picker
        v-model="filterDate"
        type="date"
        placeholder="选择日期"
        value-format="YYYY-MM-DD"
        style="width:160px;margin-left:8px"
        @change="loadSchedules"
      />
      <el-button style="margin-left:8px" @click="loadSchedules">查询</el-button>
      <el-button type="primary" style="margin-left:16px" @click="openSingleDialog">+ 单日创建</el-button>
      <el-button type="success" style="margin-left:8px" @click="openBatchDialog">批量创建</el-button>
    </div>

    <!-- 班次列表 -->
    <el-table :data="schedules" v-loading="loading" border style="margin-top:16px">
      <el-table-column prop="run_date" label="运行日期" width="120" />
      <el-table-column prop="train_number" label="车次" width="90" />
      <el-table-column label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_cancelled ? 'danger' : 'success'" size="small">
            {{ row.is_cancelled ? '已取消' : '正常' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="库存区段" prop="inventory_count" width="90" align="center" />
      <el-table-column label="操作" min-width="280">
        <template #default="{ row }">
          <el-button size="small" @click="openInventoryDialog(row)">库存管理</el-button>
          <el-button
            size="small"
            :type="row.is_cancelled ? 'success' : 'warning'"
            @click="toggleCancel(row)"
          >{{ row.is_cancelled ? '恢复' : '取消' }}</el-button>
          <el-button size="small" type="danger" @click="deleteSchedule(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 单日创建对话框 -->
    <el-dialog v-model="singleDialogVisible" title="创建单日班次" width="420px">
      <el-form :model="singleForm" label-width="90px">
        <el-form-item label="选择列车">
          <el-select v-model="singleForm.train_id" style="width:100%">
            <el-option v-for="t in trains" :key="t.id" :label="t.train_number" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="运行日期">
          <el-date-picker v-model="singleForm.run_date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="singleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="createSingle">创建</el-button>
      </template>
    </el-dialog>

    <!-- 批量创建对话框 -->
    <el-dialog v-model="batchDialogVisible" title="批量创建班次" width="420px">
      <el-form :model="batchForm" label-width="90px">
        <el-form-item label="选择列车">
          <el-select v-model="batchForm.train_id" style="width:100%">
            <el-option v-for="t in trains" :key="t.id" :label="t.train_number" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="batchForm.start_date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="batchForm.end_date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="createBatch">批量创建</el-button>
      </template>
    </el-dialog>

    <!-- 库存管理对话框 -->
    <el-dialog
      v-model="inventoryDialogVisible"
      :title="`${currentSchedule?.train_number} ${currentSchedule?.run_date} 库存管理`"
      width="760px"
    >
      <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap;align-items:flex-end">
        <div>
          <div class="inv-label">出发站序</div>
          <el-input-number v-model="invForm.from_stop_order" :min="0" style="width:110px" controls-position="right" />
        </div>
        <div>
          <div class="inv-label">到达站序</div>
          <el-input-number v-model="invForm.to_stop_order" :min="1" style="width:110px" controls-position="right" />
        </div>
        <div>
          <div class="inv-label">座位类型</div>
          <el-select v-model="invForm.seat_type" style="width:110px">
            <el-option label="商务座" value="business" />
            <el-option label="一等座" value="first" />
            <el-option label="二等座" value="second" />
          </el-select>
        </div>
        <div>
          <div class="inv-label">总座位数</div>
          <el-input-number v-model="invForm.total_seats" :min="1" style="width:100px" controls-position="right" />
        </div>
        <div>
          <div class="inv-label">票价(元)</div>
          <el-input-number v-model="invForm.price" :min="1" :precision="1" style="width:100px" controls-position="right" />
        </div>
        <el-button type="primary" @click="addInventory">添加</el-button>
      </div>

      <div style="margin-bottom:10px">
        <el-button type="success" size="small" :loading="autoInitLoading" @click="autoInitInventory">
          自动初始化所有区间库存
        </el-button>
        <span style="color:#999;font-size:12px;margin-left:8px">（按列车座位配置和里程自动计算）</span>
      </div>

      <el-table :data="inventoryList" border size="small" v-loading="invLoading">
        <el-table-column label="出发站序" prop="from_stop_order" width="80" align="center" />
        <el-table-column label="到达站序" prop="to_stop_order" width="80" align="center" />
        <el-table-column label="座位类型" width="90" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="seatTagType(row.seat_type)">{{ seatLabel(row.seat_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="总座位" prop="total_seats" width="80" align="center" />
        <el-table-column label="可用" prop="available_seats" width="70" align="center" />
        <el-table-column label="票价" width="80" align="center">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
        <el-table-column label="操作" width="70" align="center">
          <template #default="{ row }">
            <el-button size="small" type="danger" @click="deleteInventory(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="inventoryDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api/index'

const loading = ref(false)
const saving = ref(false)
const invLoading = ref(false)
const autoInitLoading = ref(false)

const trains = ref([])
const schedules = ref([])
const inventoryList = ref([])

const filterTrainId = ref(null)
const filterDate = ref('')

const singleDialogVisible = ref(false)
const batchDialogVisible = ref(false)
const inventoryDialogVisible = ref(false)
const currentSchedule = ref(null)

const singleForm = ref({ train_id: null, run_date: '' })
const batchForm = ref({ train_id: null, start_date: '', end_date: '' })
const invForm = ref({ from_stop_order: 0, to_stop_order: 1, seat_type: 'second', total_seats: 100, price: 50 })

const seatLabelMap = { business: '商务座', first: '一等座', second: '二等座' }
const seatTagMap = { business: 'danger', first: 'warning', second: 'success' }
function seatLabel(t) { return seatLabelMap[t] || t }
function seatTagType(t) { return seatTagMap[t] || '' }

async function loadTrains() {
  const data = await api.get('/admin/trains')
  trains.value = data.filter(t => t.is_active)
}

async function loadSchedules() {
  loading.value = true
  try {
    const params = {}
    if (filterTrainId.value) params.train_id = filterTrainId.value
    if (filterDate.value) params.run_date = filterDate.value
    schedules.value = await api.get('/admin/schedules', { params })
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

function openSingleDialog() {
  singleForm.value = { train_id: trains.value[0]?.id || null, run_date: '' }
  singleDialogVisible.value = true
}

function openBatchDialog() {
  batchForm.value = { train_id: trains.value[0]?.id || null, start_date: '', end_date: '' }
  batchDialogVisible.value = true
}

async function createSingle() {
  if (!singleForm.value.train_id || !singleForm.value.run_date) {
    ElMessage.warning('请选择列车和日期')
    return
  }
  saving.value = true
  try {
    await api.post('/admin/schedules', singleForm.value)
    ElMessage.success('创建成功')
    singleDialogVisible.value = false
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '创建失败')
  } finally {
    saving.value = false
  }
}

async function createBatch() {
  if (!batchForm.value.train_id || !batchForm.value.start_date || !batchForm.value.end_date) {
    ElMessage.warning('请填写所有字段')
    return
  }
  saving.value = true
  try {
    const result = await api.post('/admin/schedules/batch', batchForm.value)
    ElMessage.success(`批量创建完成：新建 ${result.created} 个，跳过 ${result.skipped} 个`)
    batchDialogVisible.value = false
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '创建失败')
  } finally {
    saving.value = false
  }
}

async function toggleCancel(row) {
  const action = row.is_cancelled ? '恢复' : '取消'
  await ElMessageBox.confirm(`确定要${action}班次 ${row.train_number} ${row.run_date} 吗？`, '确认', { type: 'warning' })
  try {
    const endpoint = row.is_cancelled
      ? `/admin/schedules/${row.id}/restore`
      : `/admin/schedules/${row.id}/cancel`
    await api.put(endpoint)
    ElMessage.success(`${action}成功`)
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '操作失败')
  }
}

async function deleteSchedule(row) {
  await ElMessageBox.confirm(`确定删除班次 ${row.train_number} ${row.run_date}？此操作不可恢复。`, '警告', { type: 'error' })
  try {
    await api.delete(`/admin/schedules/${row.id}`)
    ElMessage.success('已删除')
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '删除失败')
  }
}

async function openInventoryDialog(row) {
  currentSchedule.value = row
  inventoryDialogVisible.value = true
  await loadInventory(row.id)
}

async function loadInventory(scheduleId) {
  invLoading.value = true
  try {
    inventoryList.value = await api.get(`/admin/schedules/${scheduleId}/inventory`)
  } finally {
    invLoading.value = false
  }
}

async function addInventory() {
  if (invForm.value.to_stop_order <= invForm.value.from_stop_order) {
    ElMessage.warning('到达站序必须大于出发站序')
    return
  }
  try {
    await api.post(`/admin/schedules/${currentSchedule.value.id}/inventory`, invForm.value)
    ElMessage.success('添加成功')
    await loadInventory(currentSchedule.value.id)
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '添加失败')
  }
}

async function autoInitInventory() {
  await ElMessageBox.confirm('自动初始化将清除当前所有库存记录并重新生成，确定继续？', '确认', { type: 'warning' })
  autoInitLoading.value = true
  try {
    const result = await api.post(`/admin/schedules/${currentSchedule.value.id}/inventory/auto`)
    ElMessage.success(`自动初始化完成，共生成 ${result.created} 条库存记录`)
    await loadInventory(currentSchedule.value.id)
    await loadSchedules()
  } catch (e) {
    ElMessage.error(e || '初始化失败')
  } finally {
    autoInitLoading.value = false
  }
}

async function deleteInventory(row) {
  try {
    await api.delete(`/admin/schedules/${currentSchedule.value.id}/inventory/${row.id}`)
    ElMessage.success('已删除')
    await loadInventory(currentSchedule.value.id)
  } catch (e) {
    ElMessage.error(e || '删除失败')
  }
}

onMounted(async () => {
  await loadTrains()
  await loadSchedules()
})
</script>

<style scoped>
.container { max-width: 1100px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
.toolbar { display: flex; align-items: center; flex-wrap: wrap; gap: 4px; }
.inv-label { font-size: 12px; color: #666; margin-bottom: 4px; }
</style>
