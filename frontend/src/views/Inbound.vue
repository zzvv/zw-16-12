<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待入库" value="pending" />
        <el-option label="已完成" value="completed" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新建入库单</el-button>
    </el-row>

    <el-table :data="orders" border v-loading="loading">
      <el-table-column prop="order_no" label="单号" width="160" />
      <el-table-column prop="order_type" label="类型" width="100">
        <template #default="{ row }">{{ typeLabel(row.order_type) }}</template>
      </el-table-column>
      <el-table-column prop="supplier" label="供应商" />
      <el-table-column prop="total_qty" label="数量" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">{{ row.status === 'completed' ? '已完成' : '待入库' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="openReceive(row)">收货</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新建入库单" width="600px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="类型">
          <el-select v-model="form.order_type" style="width: 100%">
            <el-option label="采购入库" value="purchase" />
            <el-option label="退货入库" value="return" />
            <el-option label="调拨入库" value="transfer_in" />
          </el-select>
        </el-form-item>
        <el-form-item label="供应商"><el-input v-model="form.supplier" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" /></el-form-item>
        <el-form-item label="商品明细">
          <div v-for="(item, idx) in form.items" :key="idx" class="item-row">
            <el-select v-model="item.sku_id" placeholder="选择SKU" style="width: 180px">
              <el-option v-for="s in skuList" :key="s.id" :label="s.name" :value="s.id" />
            </el-select>
            <el-input-number v-model="item.expected_qty" :min="1" placeholder="数量" style="width: 120px" />
            <el-button type="danger" text @click="form.items.splice(idx, 1)">删除</el-button>
          </div>
          <el-button type="primary" text @click="form.items.push({ sku_id: '', expected_qty: 1 })">+ 添加商品</el-button>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">创建</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="receiveDialog" title="入库收货" width="600px">
      <el-form v-if="currentOrder" label-width="100px">
        <div v-for="item in currentOrder.items" :key="item.id" class="receive-row">
          <p>{{ item.sku?.name }} - 预计: {{ item.expected_qty }}</p>
          <el-input-number v-model="receiveMap[item.id].actual_qty" :min="0" placeholder="实收数量" />
          <el-select v-model="receiveMap[item.id].location_id" placeholder="入库库位" style="width: 160px">
            <el-option v-for="l in areaList" :key="l.id" :label="l.name" :value="l.id" />
          </el-select>
          <el-input v-model="receiveMap[item.id].batch_no" placeholder="批次号" style="width: 140px" />
        </div>
      </el-form>
      <template #footer>
        <el-button @click="receiveDialog = false">取消</el-button>
        <el-button type="primary" @click="doReceive">确认收货</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const orders = ref([])
const skuList = ref([])
const areaList = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const receiveDialog = ref(false)
const currentOrder = ref(null)
const receiveMap = ref({})
const form = ref({ order_type: 'purchase', supplier: '', remark: '', items: [{ sku_id: '', expected_qty: 1 }] })

function typeLabel(t) {
  const map = { purchase: '采购入库', return: '退货入库', transfer_in: '调拨入库', adjustment: '调整入库' }
  return map[t] || t
}

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  orders.value = await request.get('/inbound', { params })
  loading.value = false
}

function clearQueryParams() {
  if (route.query.sku_id) {
    router.replace({ path: '/inbound', query: {} })
  }
}

async function submit() {
  await request.post('/inbound', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  form.value = { order_type: 'purchase', supplier: '', remark: '', items: [{ sku_id: '', expected_qty: 1 }] }
  clearQueryParams()
  load()
}

watch(dialogVisible, (val) => {
  if (!val) {
    clearQueryParams()
    form.value = { order_type: 'purchase', supplier: '', remark: '', items: [{ sku_id: '', expected_qty: 1 }] }
  }
})

function openReceive(row) {
  currentOrder.value = row
  receiveMap.value = {}
  for (const item of row.items) {
    receiveMap.value[item.id] = { item_id: item.id, actual_qty: item.expected_qty, location_id: '', batch_no: '' }
  }
  receiveDialog.value = true
}

async function doReceive() {
  const items = Object.values(receiveMap.value)
  await request.post(`/inbound/${currentOrder.value.id}/receive`, items)
  ElMessage.success('收货完成')
  receiveDialog.value = false
  load()
}

onMounted(async () => {
  skuList.value = await request.get('/skus?limit=1000')
  areaList.value = await request.get('/warehouse/areas')
  load()

  if (route.query.sku_id) {
    const skuId = parseInt(route.query.sku_id)
    const suggestedQty = parseInt(route.query.suggested_qty) || 1
    const sku = skuList.value.find(s => s.id === skuId)
    if (sku) {
      form.value.items = [{ sku_id: skuId, expected_qty: suggestedQty }]
      dialogVisible.value = true
    }
  }
})
</script>

<style scoped>
.item-row { display: flex; gap: 8px; align-items: center; margin-bottom: 8px; }
.receive-row { border-bottom: 1px solid #eee; padding: 12px 0; display: flex; gap: 8px; align-items: center; }
.receive-row p { width: 200px; margin: 0; font-size: 13px; }
</style>
