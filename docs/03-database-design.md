# SmartPhoto — 数据库设计文档

## 1. ER 图

```mermaid
erDiagram
    USER ||--o{ EDIT_SESSION : creates
    EDIT_SESSION ||--o{ EDIT_STEP : contains
    EDIT_STEP ||--o| AI_JOB : triggers

    USER {
        uuid id PK
        varchar(255) email UK
        varchar(255) hashed_password
        varchar(50) nickname
        varchar(50) plan "free / pro / enterprise"
        int credits "剩余修图次数"
        timestamp created_at
        timestamp updated_at
    }

    EDIT_SESSION {
        uuid id PK
        uuid user_id FK
        varchar(255) title "会话标题"
        varchar(255) original_image_url "原图路径"
        varchar(255) current_image_url "当前结果图路径"
        jsonb conversation "完整对话记录"
        varchar(20) status "pending / processing / done / failed"
        int processing_time_ms
        timestamp created_at
        timestamp updated_at
        timestamp expires_at "24h 后过期"
    }

    EDIT_STEP {
        uuid id PK
        uuid session_id FK
        int step_order
        varchar(50) operation "bg_remove / face_beautify / ..."
        jsonb params "操作参数"
        varchar(255) input_url
        varchar(255) output_url
        varchar(50) engine "local / replicate"
        int processing_time_ms
        varchar(20) status "pending / processing / done / failed"
        text error_message
        timestamp created_at
    }
```

## 2. 表结构定义

### 2.1 users 表

```sql
CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    nickname      VARCHAR(50) DEFAULT '',
    plan          VARCHAR(50) NOT NULL DEFAULT 'free',
    credits       INT NOT NULL DEFAULT 20,
    created_at    TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
```

### 2.2 edit_sessions 表

```sql
CREATE TABLE edit_sessions (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title               VARCHAR(255) DEFAULT '未命名编辑',
    original_image_url  VARCHAR(500) NOT NULL,
    current_image_url   VARCHAR(500),
    conversation        JSONB DEFAULT '[]',
    status              VARCHAR(20) NOT NULL DEFAULT 'pending',
    processing_time_ms  INT DEFAULT 0,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at          TIMESTAMP NOT NULL DEFAULT (NOW() + INTERVAL '24 hours')
);

CREATE INDEX idx_sessions_user_id ON edit_sessions(user_id);
CREATE INDEX idx_sessions_status ON edit_sessions(status);
CREATE INDEX idx_sessions_expires ON edit_sessions(expires_at);
```

### 2.3 edit_steps 表

```sql
CREATE TABLE edit_steps (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id          UUID NOT NULL REFERENCES edit_sessions(id) ON DELETE CASCADE,
    step_order          INT NOT NULL,
    operation           VARCHAR(50) NOT NULL,
    params              JSONB DEFAULT '{}',
    input_url           VARCHAR(500),
    output_url          VARCHAR(500),
    engine              VARCHAR(50) NOT NULL DEFAULT 'local',
    processing_time_ms  INT DEFAULT 0,
    status              VARCHAR(20) NOT NULL DEFAULT 'pending',
    error_message       TEXT,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_steps_session_id ON edit_steps(session_id);
CREATE INDEX idx_steps_order ON edit_steps(session_id, step_order);
```

## 3. 操作类型枚举

| operation | 说明 | 引擎 | 参数 |
|-----------|------|------|------|
| `bg_remove` | 背景移除 | local (rembg) | 无 |
| `bg_replace` | 背景替换 | replicate | `prompt`: 背景描述 |
| `object_remove` | 物体移除 | local (LaMa) | `mask`: 涂抹区域 |
| `color_adjust` | 色彩调整 | local (Pillow) | `brightness/contrast/saturation/hue` |
| `crop` | 裁剪 | local (Pillow) | `x/y/width/height` |
| `rotate` | 旋转 | local (Pillow) | `angle` |
| `flip` | 镜像 | local (Pillow) | `direction: horizontal/vertical` |
| `face_beautify` | 人像美化 | local (OpenCV) | `mode: smooth_skin/whiten/slim_face` |
| `super_resolution` | 超分辨率 | local (Real-ESRGAN) | `scale: 2/4` |
| `face_restore` | 人脸修复 | local (GFPGAN) | 无 |
| `style_transfer` | 风格迁移 | replicate | `style: oil_painting/watercolor/anime` |
| `inpainting` | 创成式编辑 | replicate | `prompt`: 编辑描述, `mask`: 区域 |

## 4. 对话记录格式 (conversation JSONB)

```json
[
    {
        "role": "user",
        "content": "帮我把背景换成海边",
        "timestamp": "2026-05-11T10:00:00Z"
    },
    {
        "role": "assistant",
        "content": "好的，我来帮你把背景换成海边沙滩。",
        "intent": {
            "tasks": [
                {"operation": "bg_replace", "params": {"prompt": "海边沙滩，蓝天白云"}}
            ]
        },
        "result": {
            "step_ids": ["uuid-xxx"],
            "processing_time_ms": 5200
        },
        "timestamp": "2026-05-11T10:00:05Z"
    }
]
```
