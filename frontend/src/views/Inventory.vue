<template>
  <div>
    <el-row :gutter="12" class="mb-4">
      <el-col :span="6">
        <el-input v-model="filter.batch_no" placeholder="批次号" clearable />
      </el-col>
      <el-col :span="6">
        <el-select v-model="filter.sku_id" placeholder="选择SKU" clearable style="width: 100%">
          <el-option v-for="s in skuList" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-col>
      <el-col :span="6">
        <el-select v-model="filter.location_id" placeholder="选择库位" clearable style="width: 100%">
          <el-option v-for="l in areaList" :key="l.id" :label="l.name" :value="l.id" />
        </el-select>
      </el-col>
      <el-col :span="6">
        <el-button type="primary" @click="load" :icon="Search">查询</el-button>
        <el-button @click="moveDialog = true" :icon="Sort">移库</el-button>
      </el-col>
    </el-row>

    <el-table :data="inventory" border v-loading="loading">
      <el-table-column prop="sku.name" label="商品" />
      <el-table-column prop="location.name" label="库位" />
      <el-table-column prop="batch_no" label="批次" />
      <el-table-column prop="quantity" label="数量" />
      <el-table-column prop="available_qty" label="可用" />
      <el-table-column prop="locked_qty" label="锁定" />
      <el-table-column prop="expiry_date" label="到期日">
        <template #default="{ row }">
          <span :style="{ color: isNearExpiry(row.expiry_date) ? '#f56c6c' : '' }">{{ formatDate(row.expiry_date) }}</span>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="moveDialog" title="库存移库" width="450px">
      <el-form :model="moveForm" label-width="100px">
        <el-form-item label="SKU">
          <el-select v-model="moveForm.sku_id" style="width: 100%">
            <el-option v-for="s in skuList" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="源库位">
          <el-select v-model="moveForm.from_location_id" style="width: 100%">
            <el-option v-for="l in areaList" :key="l.id" :label="l.name" :value="l.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标库位">
          <el-select v-model="moveForm.to_location_id" style="width: 100%">
            <el-option v-for="l in areaList" :key="l.id" :label="l.name" :value="l.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="批次号"><el-input v-model="moveForm.batch_no" /></el-form-item>
        <el-form-item label="数量"><el-input-number v-model="moveForm.qty" :min="1" style="width: 100%" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="moveDialog = false">取消</el-button>
        <el-button type="primary" @click="doMove">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search, Sort } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const inventory = ref([])
const skuList = ref([])
const areaList = ref([])
const filter = ref({ batch_no: '', sku_id: '', location_id: '' })
const moveDialog = ref(false)
const moveForm = ref({ sku_id: '', from_location_id: '', to_location_id: '', batch_no: '', qty: 1 })

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString()
}
function isNearExpiry(d) {
  if (!d) return false
  const days = Math.ceil((new Date(d) - Date.now()) / 86400000)
  return days <= 7
}

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.batch_no) params.batch_no = filter.value.batch_no
  if (filter.value.sku_id) params.sku_id = filter.value.sku_id
  if (filter.value.location_id) params.location_id = filter.value.location_id
  inventory.value = await request.get('/inventory', { params })
  loading.value = false
}

async function doMove() {
  await request.post('/inventory/move', moveForm.value)
  ElMessage.success('移库成功')
  moveDialog.value = false
  load()
}

onMounted(async () => {
  skuList.value = await request.get('/skus?limit=1000')
  areaList.value = await request.get('/warehouse/areas')
  load()
})
</script>
