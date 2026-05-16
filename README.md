# BQMS (Battery Quality Management System)

## 1. 架构设计
- **后端**：FastAPI + SQLAlchemy + SQLite
- **前端**：Vue3 + Element Plus + ECharts
- **核心原则**：喷码解析映射规则全部来源于数据库字典表，代码不硬编码年份/月份/等级/后缀映射。

## 2. 目录结构
```text
backend/
  app/
    main.py
    database.py
    models.py
    schemas.py
    services/parser.py
  sql/schema.sql
  requirements.txt
frontend/
  src/
    api.js
    App.vue
    router/index.js
    views/
      WorkshopEntry.vue
      AdminDictionaries.vue
      AdminDashboard.vue
  package.json
```

## 3. 数据库
默认使用 SQLite，本地文件为 `backend/bqms.db`（启动后端会自动建表）。

如需手工建表，可用 sqlite3 执行：
```bash
cd backend
sqlite3 bqms.db ".read sql/schema.sql"
```

表包括：
- 动态字典：`line_mapping`, `defect_types`, `year_mapping`, `month_mapping`, `grade_mapping`, `suffix_mapping`
- 质量明细：`quality_records`
- 产量记录：`production_outputs`（用于 PPM 计算）

## 4. 后端启动
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

环境变量（可选，默认已给出）：
```text
DATABASE_URL=sqlite:///./bqms.db
```

## 5. 一键启动（推荐）
在项目根目录执行：
```bash
python validate.py
```

可选命令：
```bash
python validate.py start --install   # 启动前自动安装依赖
python validate.py validate          # 仅做校验，不启动服务
```

## 6. 前端单独启动
```bash
cd frontend
npm install
npm run dev
```

默认代理将 `/api` 与 `/uploads` 转发到 `http://127.0.0.1:8000`。

## 7. 关键接口
- **字典 CRUD**
  - `/api/v1/dictionaries/line-mappings`
  - `/api/v1/dictionaries/defect-types`
  - `/api/v1/dictionaries/year-mappings`
  - `/api/v1/dictionaries/month-mappings`
  - `/api/v1/dictionaries/grade-mappings`
  - `/api/v1/dictionaries/suffix-mappings`
  - 均支持：`GET(list) / GET(id) / POST / PUT / DELETE`
  - 通用导入导出：`GET /api/v1/dictionaries/{dict_key}/export`、`POST /api/v1/dictionaries/{dict_key}/import`
- **喷码解析**：`POST /api/v1/parse`
- **质量录入**：
  - JSON：`POST /api/v1/quality-records`
  - 含照片：`POST /api/v1/quality-records/upload`（multipart/form-data）
  - 历史查询：`GET /api/v1/quality-records`（支持关键词、过滤、排序）
  - 历史删除：`DELETE /api/v1/quality-records/{id}`
- **OCR预留**：`POST /api/v1/ocr/ingest`
- **产量维护**（月产量手工录入）：
  - `GET/POST/PUT/DELETE /api/v1/production-outputs`
- **趋势看板**：
  - `GET /api/v1/dashboard/monthly-summary?year=2026`
  - `GET /api/v1/dashboard/yearly-summary?start_year=2022&end_year=2026`
  - `GET /api/v1/dashboard/monthly-ppm?year=2026`

## 8. 解析规则实现说明
- 上排：`产线码(1-4位) + 年份码(1位) + 月份码(1位) + 等级码(1-4位) + 工位号(2位数字) + 可选后缀`
  - 产线码：`line_mapping.code`（如 `V1`）
  - 年份码：`year_mapping.code`
  - 月份码：`month_mapping.code`
  - 等级码：`grade_mapping.code`（支持 1-4 位）
  - 工位号：`00-50`
  - 后缀：`suffix_mapping.suffix_code`（可叠加）
- 下排：`DDHHMM`
- 任意未知代码会返回明确业务错误（示例：`年份代码 'X' 未在后台维护，请联系管理员`）。
