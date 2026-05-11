# SmartPhoto — API 设计文档

## 1. 通用约定

### 基础 URL
```
开发环境: http://localhost:8000/api/v1
测试环境: http://8.138.251.226:8000/api/v1
```

### 认证方式
```
Header: Authorization: Bearer <JWT token>
```

### 通用响应格式
```json
{
    "code": 0,
    "message": "success",
    "data": { ... }
}
```

### 错误响应
```json
{
    "code": 40001,
    "message": "邮箱或密码错误",
    "data": null
}
```

### 错误码规范

| 范围 | 类型 |
|------|------|
| 0 | 成功 |
| 40000-40099 | 参数错误 |
| 40100-40199 | 认证错误 |
| 40300-40399 | 权限错误 |
| 40400-40499 | 资源不存在 |
| 42900-42999 | 限流 |
| 50000-50099 | 服务器内部错误 |

## 2. 认证模块 (Auth)

### POST /auth/register — 注册
```
Request:
{
    "email": "user@example.com",
    "password": "Passw0rd!",
    "nickname": "Jack"
}

Response (201):
{
    "code": 0,
    "message": "注册成功",
    "data": {
        "id": "uuid",
        "email": "user@example.com",
        "nickname": "Jack",
        "credits": 20,
        "token": "eyJ..."
    }
}
```

### POST /auth/login — 登录
```
Request:
{
    "email": "user@example.com",
    "password": "Passw0rd!"
}

Response (200):
{
    "code": 0,
    "message": "登录成功",
    "data": {
        "token": "eyJ...",
        "user": {
            "id": "uuid",
            "email": "user@example.com",
            "nickname": "Jack",
            "plan": "free",
            "credits": 20
        }
    }
}
```

### GET /auth/me — 获取当前用户信息
```
Response (200):
{
    "code": 0,
    "data": {
        "id": "uuid",
        "email": "user@example.com",
        "nickname": "Jack",
        "plan": "free",
        "credits": 18,
        "created_at": "2026-05-11T00:00:00Z"
    }
}
```

## 3. 图片模块 (Images)

### POST /images/upload — 上传图片
```
Content-Type: multipart/form-data

Form Fields:
  file: <image file>  (JPG/PNG/WebP, max 20MB)

Response (201):
{
    "code": 0,
    "data": {
        "id": "uuid",
        "url": "/api/v1/images/uuid/file",
        "filename": "photo.jpg",
        "size": 1024000,
        "width": 1920,
        "height": 1080,
        "format": "jpeg",
        "created_at": "2026-05-11T00:00:00Z"
    }
}
```

### GET /images/{id}/file — 获取图片文件
```
Response: 200 OK, Content-Type: image/jpeg (binary)
```

### DELETE /images/{id} — 删除图片
```
Response (200):
{
    "code": 0,
    "message": "已删除"
}
```

## 4. 编辑会话模块 (Sessions)

### POST /sessions — 创建编辑会话
```
Request:
{
    "image_id": "uuid-of-uploaded-image"
}

Response (201):
{
    "code": 0,
    "data": {
        "id": "session-uuid",
        "title": "未命名编辑",
        "original_image_url": "/api/v1/images/uuid/file",
        "current_image_url": "/api/v1/images/uuid/file",
        "status": "pending",
        "conversation": [],
        "created_at": "2026-05-11T00:00:00Z"
    }
}
```

### POST /sessions/{id}/chat — 发送修图指令（核心接口）
```
Request:
{
    "message": "帮我把背景换成海边，然后磨皮"
}

Response (200):
{
    "code": 0,
    "data": {
        "reply": "好的！我帮你把背景换成海边沙滩，同时做了磨皮处理。看看效果满意吗？",
        "result_image_url": "/api/v1/images/uuid/file",
        "steps": [
            {
                "id": "step-uuid-1",
                "operation": "bg_replace",
                "params": {"prompt": "海边沙滩，蓝天白云"},
                "engine": "replicate",
                "status": "done",
                "processing_time_ms": 4200
            },
            {
                "id": "step-uuid-2",
                "operation": "face_beautify",
                "params": {"mode": "smooth_skin"},
                "engine": "local",
                "status": "done",
                "processing_time_ms": 800
            }
        ],
        "status": "done",
        "credits_remaining": 17
    }
}
```

### GET /sessions/{id} — 获取会话详情
```
Response (200):
{
    "code": 0,
    "data": {
        "id": "session-uuid",
        "title": "海边磨皮",
        "original_image_url": "/api/v1/images/uuid/file",
        "current_image_url": "/api/v1/images/uuid/file",
        "status": "done",
        "conversation": [
            {
                "role": "user",
                "content": "帮我把背景换成海边，然后磨皮",
                "timestamp": "2026-05-11T10:00:00Z"
            },
            {
                "role": "assistant",
                "content": "好的！我帮你把背景换成海边沙滩...",
                "timestamp": "2026-05-11T10:00:05Z"
            }
        ],
        "created_at": "2026-05-11T10:00:00Z"
    }
}
```

### POST /sessions/{id}/undo — 撤销上一步
```
Response (200):
{
    "code": 0,
    "data": {
        "current_image_url": "/api/v1/images/uuid/file",
        "message": "已撤销上一步操作"
    }
}
```

### POST /sessions/{id}/export — 导出结果图
```
Request:
{
    "format": "png",
    "quality": 95
}

Response (200):
{
    "code": 0,
    "data": {
        "download_url": "/api/v1/images/uuid/file?download=true"
    }
}
```

### GET /sessions — 获取用户的会话列表
```
Query Params:
  page: 1
  page_size: 20

Response (200):
{
    "code": 0,
    "data": {
        "total": 50,
        "page": 1,
        "page_size": 20,
        "items": [
            {
                "id": "session-uuid",
                "title": "海边磨皮",
                "status": "done",
                "original_image_url": "...",
                "current_image_url": "...",
                "created_at": "..."
            }
        ]
    }
}
```

## 5. WebSocket 实时推送（Phase 2）

```
ws://localhost:8000/ws/sessions/{session_id}

服务端推送事件:
{
    "type": "step_progress",
    "step_id": "uuid",
    "operation": "bg_replace",
    "status": "processing",
    "progress": 0.6
}

{
    "type": "step_complete",
    "step_id": "uuid",
    "status": "done",
    "result_image_url": "/api/v1/images/uuid/file"
}
```
