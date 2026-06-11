<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待出库" value="pending" />
        <el-option label="已发货" value="completed" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新建出库单</el-button>
    </el-row>

    <el-table :data="orders" border v-loading="loading">
      <el-table-column prop="order_no" label="单号" width="160" />
      <el-table-column prop="order_type" label="类型" width="100">
        <template #default="{ row }">{{ typeLabel(row.order_type) }}</template>
      </el-table-column>
      <el-table-column prop="customer" label="客户" />
      <el-table-column prop="total_qty" label="数量" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">{{ row.status === 'completed' ? '已发货' : '待出库' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="ship(row)">发货</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新建出库单" width="600px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="类型">
          <el-select v-model="form.order_type" style="width: 100%">
            <el-option label="销售出库" value="sales" />
            <el-option label="退货出库" value="return_out" />
            <el-option label="调拨出库" value="transfer_out" />
          </el-select>
        </el-form-item>
        <el-form-item label="客户"><el-input v-model="form.customer" /></el-form-item>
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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const orders = ref([])
const skuList = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const form = ref({ order_type: 'sales', customer: '', remark: '', items: [{ sku_id: '', expected_qty: 1 }] })

function typeLabel(t) {
  const map = { sales: '销售出库', return_out: '退货出库', transfer_out: '调拨出库', scrap: '报废出库' }
  return map[t] || t
}

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  orders.value = await request.get('/outbound', { params })
  loading.value = false
}

async function submit() {
  await request.post('/outbound', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  form.value = { order_type: 'sales', customer: '', remark: '', items: [{ sku_id: '', expected_qty: 1 }] }
  load()
}

async function ship(row) {
  await request.post(`/outbound/${row.id}/ship`)
  ElMessage.success('发货完成')
  load()
}

onMounted(async () => {
  skuList.value = await request.get('/skus?limit=1000')
  load()
})
</script>

<style scoped>
.item-row { display: flex; gap: 8px; align-items: center; margin-bottom: 8px; }
</style>
