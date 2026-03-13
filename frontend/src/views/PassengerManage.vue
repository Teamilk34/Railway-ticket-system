<template>
  <div class="container">
    <h2 class="page-title">乘客管理</h2>
    <el-button type="primary" @click="showAdd = true" style="margin-bottom:16px">+ 新增乘客</el-button>
    <el-table :data="passengers" stripe border>
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="id_card" label="身份证">
        <template #default="{ row }">{{ maskIdCard(row.id_card) }}</template>
      </el-table-column>
      <el-table-column prop="phone" label="手机号" />
      <el-table-column prop="passenger_type" label="类型">
        <template #default="{ row }">{{ typeMap[row.passenger_type] || row.passenger_type }}</template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="{ row }">
          <el-button type="danger" size="small" link @click="deletePassenger(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAdd" title="新增乘客" width="420px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="姓名"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="身份证"><el-input v-model="form.id_card" maxlength="18" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.passenger_type">
            <el-option label="成人" value="adult" />
            <el-option label="儿童" value="child" />
            <el-option label="学生" value="student" />
            <el-option label="老年人" value="senior" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="addPassenger">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { passengerApi } from '@/api/passenger'

const passengers = ref([])
const showAdd = ref(false)
const form = reactive({ real_name: '', id_card: '', phone: '', passenger_type: 'adult' })
const typeMap = { adult: '成人', child: '儿童', student: '学生', senior: '老年人' }

async function load() { passengers.value = await passengerApi.getPassengers() }
onMounted(load)

function maskIdCard(id) { return id.replace(/(\d{6})\d{8}(\d{4})/, '$1********$2') }

async function addPassenger() {
  await passengerApi.createPassenger(form)
  await load()
  showAdd.value = false
  ElMessage.success('添加成功')
}

async function deletePassenger(id) {
  await ElMessageBox.confirm('确认删除该乘客？', '提示', { type: 'warning' })
  await passengerApi.deletePassenger(id)
  await load()
  ElMessage.success('已删除')
}
</script>

<style scoped>
.container { max-width: 900px; margin: 0 auto; padding: 0 20px; }
.page-title { margin-bottom: 20px; }
</style>
