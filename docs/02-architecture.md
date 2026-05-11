# SmartPhoto — 概要设计文档

## 1. 系统架构概览

```
┌─────────────────────────────────────────────────────────┐
│                      用户层 (Client)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐       │
│  │  Web App     │  │  Mobile App  │  │  API     │       │
│  │  Vue 3 + TS  │  │  (Phase 3)   │  │  REST    │       │
│  └──────┬───────┘  └──────┬───────┘  └────┬─────┘       │
└─────────┼─────────────────┼───────────────┼──────────────┘
          │                 │               │
          ▼                 ▼               ▼
┌─────────────────────────────────────────────────────────┐
│               API Gateway (Nginx / Caddy)                │
│            路由 · 限流 · 鉴权 · 静态资源 · SSL            │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Auth API    │ │  Chat API    │ │  Image API   │
│  用户/鉴权    │ │  对话服务     │ │  图片服务     │
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                │
       ▼                ▼                ▼
┌─────────────────────────────────────────────────────────┐
│                    AI 引擎层 (AI Engine)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │  对话理解     │  │  传统 CV      │  │  Diffusion   │   │
│  │  MiMo API    │  │  本地处理     │  │  云端推理     │   │
│  │  (意图/参数)  │  │  (OpenCV等)  │  │  (Replicate) │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
└─────────────────────────────────────────────────────────┘
       │                │                │
       ▼                ▼                ▼
┌─────────────────────────────────────────────────────────┐
│                    基础设施层                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │PostgreSQL│  │  Redis   │  │ MinIO/S3 │  │ Celery   ││
│  │持久化存储  │  │缓存/会话  │  │图片对象存储│  │异步任务   ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└─────────────────────────────────────────────────────────┘
```

## 2. 核心数据流

```
用户上传图片 + "帮我把背景换成海边，人像磨皮一下"
    │
    ▼
┌─ Chat Service ───────────────────────────────────────────┐
│  1. MiMo LLM 解析意图：                                   │
│     → Task 1: background_replace(prompt="海边沙滩")       │
│     → Task 2: face_beautify(mode="smooth_skin")          │
│  2. 生成执行计划（串行 DAG）                                │
│  3. 逐步调用 Image Service                                │
└──────────────────────────────────────────────────────────┘
    │
    ▼
┌─ Image Service / AI Engine ──────────────────────────────┐
│  Task 1: background_replace                              │
│    → rembg 抠出人像 mask                                   │
│    → Replicate FLUX inpainting 生成"海边"背景              │
│    → 合成前景 + 新背景                                      │
│  Task 2: face_beautify                                   │
│    → MediaPipe 人脸检测                                     │
│    → 双边滤波磨皮 + 亮度曲线美白                              │
│    → 合成输出                                              │
└──────────────────────────────────────────────────────────┘
    │
    ▼
结果图 + "已完成！背景换成了海边沙滩，同时做了磨皮处理。看看效果满意吗？"
```

## 3. 技术栈

| 层 | 技术 | 理由 |
|----|------|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Tailwind CSS | 用户偏好 Vue，快速开发 |
| 后端 | FastAPI (Python 3.12) | AI 生态天然在 Python，异步高性能 |
| ORM | SQLAlchemy 2.0 (async) + Alembic | 异步 ORM + 数据库迁移 |
| 对话引擎 | 小米 MiMo API (mimo-v2.5-pro) | 免费、中文理解强 |
| 传统 CV | OpenCV + rembg + MediaPipe + Pillow | 本地 CPU 可跑 |
| AI 生成 | Replicate API (FLUX.1) | 按次付费，零运维 |
| 任务队列 | Celery + Redis | 异步处理耗时 AI 推理 |
| 数据库 | PostgreSQL 16 | 可靠、JSONB 支持 |
| 缓存 | Redis 7 | 会话状态、限流 |
| 对象存储 | MinIO (本地开发) / 阿里云 OSS (生产) | S3 兼容 |
| 容器化 | Docker + Docker Compose | 环境一致性 |
| 前端部署 | Nginx (容器内) | 静态文件服务 + 反向代理 |

## 4. 模块划分

```
backend/app/
├── api/v1/             # API 路由
│   ├── auth.py         # 用户认证
│   ├── images.py       # 图片上传/下载
│   └── sessions.py     # 编辑会话/对话
├── core/               # 核心配置
│   ├── config.py       # Pydantic Settings
│   ├── security.py     # JWT / 密码哈希
│   └── deps.py         # FastAPI 依赖注入
├── db/                 # 数据库
│   ├── session.py      # AsyncSession 工厂
│   └── base.py         # Base model
├── models/             # SQLAlchemy ORM 模型
│   ├── user.py
│   ├── image.py
│   └── edit_session.py
├── schemas/            # Pydantic 请求/响应模型
│   ├── auth.py
│   ├── image.py
│   └── session.py
├── services/           # 业务逻辑层
│   ├── auth_service.py
│   ├── image_service.py
│   └── chat_service.py
├── engines/            # AI 处理引擎
│   ├── base.py         # 抽象基类
│   ├── bg_remove.py    # 背景移除
│   ├── face_beautify.py# 人像美化
│   ├── color_adjust.py # 色彩调整
│   ├── object_remove.py# 物体移除
│   └── llm_engine.py   # 对话理解引擎
├── utils/              # 工具函数
│   ├── file.py         # 文件操作
│   └── image.py        # 图片处理工具
└── main.py             # FastAPI 应用入口
```

## 5. 分支策略

```
main        ← 生产分支，只接受 dev 合并
  └── dev   ← 开发分支，功能完成后合并到此
       ├── feat/user-auth        ← 用户模块
       ├── feat/image-upload     ← 图片上传
       ├── feat/chat-engine      ← 对话引擎
       ├── feat/ai-engines       ← AI 修图引擎
       ├── feat/frontend         ← 前端开发
       └── fix/xxx               ← Bug 修复
```

**流程：**
1. 从 `dev` 创建 `feat/xxx` 分支
2. 开发 + 单元测试
3. 测试通过 → 合并回 `dev`
4. `dev` 稳定后 → 合并到 `main`

## 6. 环境规划

| 环境 | 用途 | 基础设施 |
|------|------|---------|
| 本地开发 | 开发调试 | Docker Compose (本机 M2 Pro) |
| 测试环境 | 集成测试 | 阿里云 2C2G (8.138.251.226) |
| 生产环境 | 正式上线 | 待定（Phase 2+） |
