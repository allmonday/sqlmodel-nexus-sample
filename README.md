# sqlmodel-nexus-sample

基于 [sqlmodel-nexus](https://github.com/allmonday/sqlmodel-nexus) 的示例项目，演示 UseCaseService 模式在 FastAPI 中的完整应用。

## 功能

- **UseCaseService** — 业务逻辑收归到 service 层，router 只负责调用
- **DefineSubset + build_dto_select** — 精确查询 DTO 所需字段，避免过度查询
- **Core API 4 场景演示** — AutoLoad / Collector+SendTo / post\_\* / ExposeAs+ancestor\_context
- **GraphQL** — 基于实体自动生成 schema 和查询
- **MCP** — 实体级 CRUD (`/mcp`) + UseCase 业务方法 (`/mcp-usecase`)
- **Voyager** — 交互式 API 可视化 (`/voyager`)

## 项目结构

```
src/
├── main.py              # FastAPI 入口 — GraphQL / MCP / Voyager 挂载
├── database.py          # SQLite 异步引擎 + 种子数据
├── models.py            # SQLModel 实体定义 + ErManager
├── dtos.py              # DefineSubset DTO（4 个场景）
├── router/
│   └── demo.py          # Demo 路由 — 调用 StoryService
└── service/
    └── story.py         # StoryService — 业务逻辑 + build_dto_select
```

## 快速开始

```bash
# 安装依赖
uv sync

# 启动服务
uv run uvicorn src.main:app --reload
```

## 端点一览

| 路径 | 说明 |
|------|------|
| `POST /demo/stories` | Story0: AutoLoad 加载 tasks + owner |
| `GET /demo/stories-1` | Story1: Collector + SendTo 聚合 related\_users |
| `GET /demo/stories-2` | Story2: post\_\* 计算派生字段 total\_estimate |
| `GET /demo/stories-3` | Story3: ExposeAs + ancestor\_context 组合 fullname |
| `GET /graphql` | GraphiQL 交互式查询界面 |
| `POST /graphql` | GraphQL 查询端点 |
| `/mcp` | MCP 服务 — 实体级 CRUD |
| `/mcp-usecase` | MCP 服务 — UseCase 业务方法 |
| `/voyager` | Voyager API 可视化 |
| `/docs` | FastAPI Swagger UI |
