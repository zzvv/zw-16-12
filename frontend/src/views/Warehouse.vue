<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新增库区</el-button>
    </el-row>

    <el-table :data="areas" border v-loading="loading">
      <el-table-column prop="code" label="编码" width="100" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="zone" label="区域" width="120">
        <template #default="{ row }">{{ zoneLabel(row.zone) }}</template>
      </el-table-column>
      <el-table-column prop="capacity" label="容量" width="100" />
      <el-table-column prop="x_coord" label="X" width="60" />
      <el-table-column prop="y_coord" label="Y" width="60" />
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增库区" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="编码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="区域">
          <el-select v-model="form.zone" style="width: 100%">
            <el-option v-for="z in zones" :key="z.value" :label="z.label" :value="z.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="容量"><el-input-number v-model="form.capacity" :min="1" style="width: 100%" /></el-form-item>
        <el-form-item label="坐标X"><el-input-number v-model="form.x_coord" style="width: 100%" /></el-form-item>
        <el-form-item label="坐标Y"><el-input-number v-model="form.y_coord" style="width: 100%" /></el-form-item>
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
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const areas = ref([])
const zones = ref([])
const dialogVisible = ref(false)
const form = ref({ code: '', name: '', zone: 'storage', capacity: 100, x_coord: 0, y_coord: 0 })

function zoneLabel(z) {
  const map = { receiving: '收货区', storage: '存储区', picking: '拣货区', packing: '包装区', shipping: '发货区', cold: '冷链区', dangerous: '危险品区' }
  return map[z] || z
}

async function load() {
  loading.value = true
  areas.value = await request.get('/warehouse/areas')
  zones.value = await request.get('/warehouse/zones')
  loading.value = false
}

async function submit() {
  await request.post('/warehouse/areas', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  load()
}

onMounted(load)
</script>
