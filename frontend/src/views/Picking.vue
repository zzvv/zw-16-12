<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待拣货" value="pending" />
        <el-option label="拣货中" value="picking" />
        <el-option label="已完成" value="completed" />
      </el-select>
      <el-button type="primary" @click="createDialog = true" :icon="Plus">生成波次</el-button>
    </el-row>

    <el-table :data="waves" border v-loading="loading">
      <el-table-column prop="wave_no" label="波次号" width="140" />
      <el-table-column prop="picker.real_name" label="拣货员" width="100" />
      <el-table-column prop="total_orders" label="订单数" width="80" />
      <el-table-column prop="total_skus" label="SKU数" width="80" />
      <el-table-column prop="total_qty" label="总件数" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="startWave(row)">开始拣货</el-button>
          <el-button v-if="row.status === 'picking'" type="success" size="small" @click="openPick(row)">拣货确认</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createDialog" title="生成波次" width="500px">
      <el-form label-width="100px">
        <el-form-item label="选择出库单">
          <el-select v-model="selectedOrderIds" multiple style="width: 100%">
            <el-option v-for="o in pendingOrders" :key="o.id" :label="o.order_no" :value="o.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="指派拣货员">
          <el-select v-model="pickerId" clearable style="width: 100%">
            <el-option v-for="u in pickers" :key="u.id" :label="u.real_name" :value="u.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialog = false">取消</el-button>
        <el-button type="primary" @click="doCreate">生成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="pickDialog" title="拣货确认" width="650px">
      <el-table v-if="currentWave" :data="currentWave.items" size="small" border
        :default-sort="{ prop: 'pick_seq', order: 'ascending' }"
      >
        <el-table-column prop="pick_seq" label="序号" width="60" />
        <el-table-column prop="sku.name" label="商品" />
        <el-table-column prop="location.name" label="库位" />
        <el-table-column prop="batch_no" label="批次" />
        <el-table-column prop="pick_qty" label="应拣" width="70" />
        <el-table-column label="实拣" width="120">
          <template #default="{ row }">
            <el-input-number v-model="pickMap[row.id]" :min="0" :max="row.pick_qty" size="small" />
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="pickDialog = false">取消</el-button>
        <el-button type="success" @click="doPick">确认拣货</el-button>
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
const waves = ref([])
const pendingOrders = ref([])
const pickers = ref([])
const filter = ref({ status: '' })
const createDialog = ref(false)
const pickDialog = ref(false)
const selectedOrderIds = ref([])
const pickerId = ref(null)
const currentWave = ref(null)
const pickMap = ref({})

function statusLabel(s) {
  const map = { pending: '待拣货', picking: '拣货中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'warning', picking: 'primary', completed: 'success', cancelled: 'info' }
  return map[s] || ''
}

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  waves.value = await request.get('/picking', { params })
  loading.value = false
}

async function doCreate() {
  await request.post('/picking', { outbound_order_ids: selectedOrderIds.value, picker_id: pickerId.value })
  ElMessage.success('波次生成成功')
  createDialog.value = false
  selectedOrderIds.value = []
  pickerId.value = null
  load()
}

async function startWave(row) {
  await request.post(`/picking/${row.id}/start`)
  ElMessage.success('已开始拣货')
  load()
}

async function openPick(row) {
  currentWave.value = await request.get(`/picking/${row.id}`)
  pickMap.value = {}
  for (const item of currentWave.value.items) {
    pickMap.value[item.id] = item.pick_qty
  }
  pickDialog.value = true
}

async function doPick() {
  const items = Object.entries(pickMap.value).map(([id, qty]) => ({ item_id: parseInt(id), picked_qty: qty }))
  await request.post(`/picking/${currentWave.value.id}/pick`, items)
  ElMessage.success('拣货确认完成')
  pickDialog.value = false
  load()
}

onMounted(async () => {
  load()
  pendingOrders.value = await request.get('/outbound?status=pending')
  pickers.value = await request.get('/users?limit=1000')
})
</script>
