# quote0_server 通知接口完整参考

## POST /api/notify

发送提醒卡片到用户的 Dot. 墨水屏设备。

### 请求体（JSON，UTF-8）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| event | string | 否 | 事件类型，默认 reply，支持中英文别名 |
| title | string | 是 | 卡片主标题，建议不超过 16 字 |
| message | string | 否 | 补充说明，一行，建议不超过 32 字 |
| agent | string | 否 | agent 名字，显示在卡片底部，默认 Agent |
| progress | string | 否 | 仅 step 事件使用，格式 "当前/总数"，如 "3/5" |
| device_id | string | 否 | 目标设备；省略时使用服务器配置的默认设备 |
| refresh_now | bool | 否 | 默认 true，立即刷新墨水屏 |
| link | string | 否 | 关联链接，随推送记录存入历史 |
| task_key | string | 否 | 高级：指定设备上的画板内容项 key；省略时自动匹配（优先 quote0-notify 专用项，回退第一个画板 API 项） |

### 事件类型与别名

| event | 卡片样式 | 部分别名 |
|-------|----------|----------|
| done | 白底 · 绿圆标记 · TASK DONE | done, complete, success, finish, 完成, 已完成, 已成功 |
| step | 白底 · 方块标记 · 进度条 | step, milestone, stage, phase, progress, 阶段, 阶段完成 |
| reply | 白底 · 引号标记 · REPLY | reply, content, result, answer, 返回, 内容 |
| alert | 黑底反色 · ALERT | alert, error, fail, failed, warning, 错误, 警告, 告警, 报错, 失败, 异常 |
| wait | 白底 · 三角标记 · WAIT | wait, waiting, question, input, confirm, 等待, 确认 |

未匹配的 event 一律按 reply 处理。

### 响应

- `200` — `{"ok": true, "event", "device_id", "task_key", "task_key_mode": "exact|fallback", "result"}`
- `400` — `{"error"}`，常见原因：缺少 title、无可用设备、设备循环列表中没有「画板 API」内容项（需在 Dot. App Content Studio 添加）
- `500` — `{"error"}`，上游 Dot API 报错

### 前置条件

目标设备的循环列表中需至少有一个「画板 API」内容项（Dot. App → Content Studio 添加）。推送会更新该项显示的画板。

## 裸调用（脚本不可用时）

curl（macOS/Linux 自带）：

```bash
curl -s -X POST "http://<server>/api/notify" \
  -H "Content-Type: application/json" \
  -d '{"event":"done","title":"部署完成","message":"生产环境已上线"}'
```

## POST /api/notify/preview

参数与 /api/notify 相同，只返回将要发送的画板 windowData JSON，不真正推送设备。用于调试卡片样式。
