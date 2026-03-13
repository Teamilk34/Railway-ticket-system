<template>
  <div class="container">
    <h2 class="page-title">注册账号</h2>
    <el-card class="register-card">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="用户名" prop="username"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="邮箱" prop="email"><el-input v-model="form.email" /></el-form-item>
        <el-form-item label="手机号" prop="phone"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="真实姓名" prop="real_name"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="身份证号" prop="id_card"><el-input v-model="form.id_card" maxlength="18" /></el-form-item>
        <el-form-item label="密码" prop="password"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleRegister" style="width:100%">注册</el-button>
        </el-form-item>
        <el-form-item>
          <span>已有账号？</span><router-link to="/login">立即登录</router-link>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '@/api/auth'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', email: '', phone: '', real_name: '', id_card: '', password: '' })
const rules = {
  username: [{ required: true, min: 3, message: '用户名至少3个字符' }],
  email: [{ required: true, type: 'email', message: '请输入有效邮箱' }],
  phone: [{ required: true, pattern: /^1[3-9]\d{9}$/, message: '请输入有效手机号' }],
  real_name: [{ required: true, message: '请输入真实姓名' }],
  id_card: [{ required: true, len: 18, message: '请输入18位身份证号' }],
  password: [{ required: true, min: 6, message: '密码至少6位' }],
}

async function handleRegister() {
  await formRef.value.validate()
  loading.value = true
  try {
    await authApi.register(form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    ElMessage.error(e || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.container { max-width: 520px; margin: 40px auto; padding: 0 20px; }
.page-title { text-align: center; margin-bottom: 24px; }
</style>
