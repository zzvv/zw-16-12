<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新增用户</el-button>
    </el-row>

    <el-table :data="users" border v-loading="loading">
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="role" label="角色">
        <template #default="{ row }">{{ roleLabel(row.role) }}</template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button type="danger" size="small" text @click="del(row)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增用户" width="450px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="库管员" value="warehouse_keeper" />
            <el-option label="拣货员" value="picker" />
            <el-option label="财务" value="finance" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const users = ref([])
const dialogVisible = ref(false)
const form = ref({ username: '', password: '', real_name: '', phone: '', role: 'warehouse_keeper' })

function roleLabel(r) {
  const map = { admin: '管理员', warehouse_keeper: '库管员', picker: '拣货员', finance: '财务' }
  return map[r] || r
}

async function load() {
  loading.value = true
  users.value = await request.get('/users')
  loading.value = false
}

async function submit() {
  await request.post('/users', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  form.value = { username: '', password: '', real_name: '', phone: '', role: 'warehouse_keeper' }
  load()
}

async function del(row) {
  await ElMessageBox.confirm('确认禁用该用户？', '提示')
  await request.delete(`/users/${row.id}`)
  ElMessage.success('已禁用')
  load()
}

onMounted(load)
</script>
