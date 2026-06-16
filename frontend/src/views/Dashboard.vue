<template>
  <div v-if="data">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in statCards" :key="item.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: item.color }">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="14">
        <el-card>
          <template #header>近7天出入库趋势</template>
          <div ref="trendChart" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card>
          <template #header>库区占用率</template>
          <div ref="zoneChart" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header><span style="color: #e6a23c">效期预警（7天内到期）</span></template>
          <el-table :data="data.expiry_warning" size="small">
            <el-table-column prop="sku.name" label="商品" />
            <el-table-column prop="batch_no" label="批次" />
            <el-table-column prop="quantity" label="数量" />
            <el-table-column prop="expiry_date" label="到期日">
              <template #default="{ row }">
                <span style="color: #f56c6c">{{ formatDate(row.expiry_date) }}</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header><span style="color: #f56c6c">低库存预警</span></template>
          <el-empty v-if="!data.low_stock.length" description="暂无低库存商品" />
          <el-table v-else :data="data.low_stock" size="small" @row-click="handleLowStockClick" style="cursor: pointer">
            <el-table-column prop="sku.name" label="商品" />
            <el-table-column prop="total_available" label="可用库存">
              <template #default="{ row }">
                <span :style="{ color: getStockColor(row) }">{{ row.total_available }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="threshold" label="预警阈值" width="90" />
            <el-table-column prop="suggested_qty" label="建议采购" width="90">
              <template #default="{ row }">
                <el-tag type="danger" size="small">{{ row.suggested_qty }}{{ row.sku.unit }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import request from '../api/request.js'

const router = useRouter()

const data = ref(null)
const trendChart = ref()
const zoneChart = ref()
let tChart, zChart

const statCards = computed(() => {
  if (!data.value) return []
  const s = data.value.stats
  return [
    { label: 'SKU总数', value: s.total_sku, color: '#409eff' },
    { label: '库存总量', value: s.total_inventory, color: '#67c23a' },
    { label: '待入库', value: s.pending_inbound, color: '#e6a23c' },
    { label: '待出库', value: s.pending_outbound, color: '#f56c6c' },
  ]
})

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString()
}

function initCharts() {
  if (!data.value) return
  if (tChart) tChart.dispose()
  if (zChart) zChart.dispose()

  tChart = echarts.init(trendChart.value)
  tChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['入库量', '出库量'] },
    xAxis: { type: 'category', data: data.value.trends.map(t => t.date) },
    yAxis: { type: 'value' },
    series: [
      { name: '入库量', type: 'line', smooth: true, data: data.value.trends.map(t => t.inbound_qty), itemStyle: { color: '#67c23a' }, areaStyle: { opacity: 0.15 } },
      { name: '出库量', type: 'line', smooth: true, data: data.value.trends.map(t => t.outbound_qty), itemStyle: { color: '#409eff' }, areaStyle: { opacity: 0.15 } },
    ],
  })

  zChart = echarts.init(zoneChart.value)
  zChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    xAxis: { type: 'category', data: data.value.zone_occupancy.map(z => zoneLabel(z.zone)) },
    yAxis: { type: 'value', max: 100 },
    series: [{
      type: 'bar',
      data: data.value.zone_occupancy.map(z => ({ value: z.occupancy_rate, itemStyle: { color: getZoneColor(z.occupancy_rate) } })),
      barWidth: '50%',
    }],
  })
}

function zoneLabel(z) {
  const map = { receiving: '收货', storage: '存储', picking: '拣货', packing: '包装', shipping: '发货', cold: '冷链', dangerous: '危险品' }
  return map[z] || z
}

function getZoneColor(rate) {
  if (rate > 90) return '#f56c6c'
  if (rate > 70) return '#e6a23c'
  return '#67c23a'
}

function getStockColor(row) {
  const ratio = row.total_available / row.threshold
  if (ratio < 0.3) return '#f56c6c'
  if (ratio < 0.6) return '#e6a23c'
  return '#f56c6c'
}

function handleLowStockClick(row) {
  router.push({
    path: '/inbound',
    query: {
      sku_id: row.sku_id,
      suggested_qty: row.suggested_qty,
    }
  })
}

async function load() {
  data.value = await request.get('/dashboard')
  setTimeout(initCharts, 100)
}

onMounted(() => {
  load()
  window.addEventListener('resize', () => { tChart?.resize(); zChart?.resize() })
})
onUnmounted(() => { tChart?.dispose(); zChart?.dispose() })
watch(() => data.value, initCharts, { once: true })
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-value { font-size: 32px; font-weight: bold; margin-bottom: 4px; }
.stat-label { font-size: 13px; color: #999; }
.mt-4 { margin-top: 16px; }
</style>
