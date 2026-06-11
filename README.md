# zw-016 智能仓储 WMS

## 技术栈
- 后端：Python 3.9 + FastAPI + SQLAlchemy + MySQL 8
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts
- 数据库：MySQL 8

## 功能
- **数据看板**：库存统计、出入库趋势图、库区占用率、效期预警、低库存预警
- **库区管理**：仓库区域与库位配置，坐标化管理
- **SKU管理**：商品编码、分类、规格、保质期、预警天数
- **入库管理**：采购入库/退货入库/调拨入库，收货确认，库存自动增加
- **出库管理**：销售出库/退货出库/调拨出库，FIFO分配，库存自动扣减
- **库存查询**：多维度筛选（SKU/库位/批次），库存移库，效期预警标红
- **波次拣货**：合并待出库单生成波次，按库位排序优化拣货路径，拣货确认
- **用户管理**：角色权限控制（管理员/库管员/拣货员/财务）

## 快速开始
1. 创建 MySQL 数据库并导入 `backend/sql/init.sql`
2. 后端：`cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
3. 前端：`cd frontend && npm install && npm run dev`
4. 访问 http://localhost:5173
- 管理员账号：admin / 123456
- 库管员账号：keeper1 / 123456
- 拣货员账号：picker1 / 123456
