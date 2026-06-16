<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-input v-model="keyword" placeholder="搜索SKU编码/名称" clearable style="width: 220px" @keyup.enter="load" />
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新增SKU</el-button>
    </el-row>

    <el-table :data="skus" border v-loading="loading">
      <el-table-column prop="code" label="编码" width="120" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="spec" label="规格" />
      <el-table-column prop="unit" label="单位" width="70" />
      <el-table-column prop="shelf_life_days" label="保质期(天)" width="100" />
      <el-table-column prop="low_stock_threshold" label="预警阈值" width="100" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button type="danger" size="small" text @click="del(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增SKU" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="编码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" /></el-form-item>
        <el-form-item label="规格"><el-input v-model="form.spec" /></el-form-item>
        <el-form-item label="单位"><el-input v-model="form.unit" /></el-form-item>
        <el-form-item label="保质期(天)"><el-input-number v-model="form.shelf_life_days" :min="0" style="width: 100%" /></el-form-item>
        <el-form-item label="预警天数"><el-input-number v-model="form.warning_days" :min="0" style="width: 100%" /></el-form-item>
        <el-form-item label="低库存预警阈值"><el-input-number v-model="form.low_stock_threshold" :min="0" style="width: 100%" /></el-form-item>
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
const skus = ref([])
const keyword = ref('')
const dialogVisible = ref(false)
const form = ref({ code: '', name: '', category: '', spec: '', unit: '件', shelf_life_days: 0, warning_days: 7, low_stock_threshold: 10 })

async function load() {
  loading.value = true
  skus.value = await request.get('/skus', { params: { keyword: keyword.value } })
  loading.value = false
}

async function submit() {
  await request.post('/skus', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  load()
}

async function del(row) {
  await ElMessageBox.confirm('确认删除该SKU？', '提示')
  await request.delete(`/skus/${row.id}`)
  ElMessage.success('删除成功')
  load()
}

onMounted(load)
</script>
