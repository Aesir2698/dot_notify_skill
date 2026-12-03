---
name: dot-notify
description: 任务完成、阶段推进、出错或等待确认时推送提醒卡片到 Dot. 墨水屏设备
version: 1.0.0
platforms: [macos, linux]
metadata:
  hermes:
    tags: [notification, e-ink, milestone]
    category: productivity
---

# Dot 墨水屏任务提醒

把 agent 的工作进展实时推送到用户的 Dot. 墨水屏设备。任务完成、阶段推进、重大交付、出错受阻、等待确认时，设备会显示对应样式的提醒卡片，用户不在电脑前也能第一时间掌握进展。

## When to Use

**核心规则：推送永远是附属品，不是回复本身。你必须先输出完整、详实的回复正文，再在末尾附加推送。严禁用推送替代回复、压缩回复、或将回复折叠成一句话。**

推送唯一的作用是让不在电脑前的用户知道「有新回复，值得看一下」。用户看到卡片后会回到聊天窗口读正文 — 如果正文被压缩了，推送就失去了意义。

每轮回复收尾时自查是否命中下表节点；命中则在回复全部正文之后发送推送，再结束回合。判断标准是「用户此刻不在电脑前，是否需要知道这件事」。

| 节点 | event | 触发条件 | 建议字段 |
|------|-------|----------|----------|
| 任务完成 | done | 用户交代的任务全部完成且验证通过 | message=一句话成果 |
| 阶段推进 | step | 完成一个大阶段、后续仍有工作 | progress="当前/总数"，message=刚完成了什么 |
| 重大交付 | reply | 产出报告、文档、长文、交付文件 | message=交付物一句话概括 |
| 出错受阻 | alert | 任务失败、反复报错、被外部问题阻塞 | message=错误要点 |
| 等待确认 | wait | 需要用户选择、授权或补充信息才能继续 | message=在等什么 |

节流规则：琐碎问答、中间步骤输出、纯聊天不推送；同一里程碑只推 1 条；一轮最多 1 条；用户表示「停止通知」「不用推了」→ 从本轮起停用。

## Quick Reference

```
python3 ${HERMES_SKILL_DIR}/scripts/notify.py event=step title="后台开发" progress="3/5" message="用户模块完成，进入联调"
```

- `title` 必填（建议不超过 16 字）；`message` 一句话（建议不超过 32 字）；`progress` 格式为 "当前/总数"，如 "3/5"。
- `event` 支持中英文别名（完成/done、阶段/step、返回/reply、错误/alert、等待/wait），完整别名表与全部请求参数见 [references/api.md](references/api.md)。
- 推送卡片底部默认显示 Hermes（脚本内置，可用 `agent=` 参数覆盖）。
- 退出码 0 为成功；非 0 为失败，stdout JSON 中含 error 字段。

## Procedure

### 首次启用（一次性配置）

1. 读取配置文件 `~/.dot-notify.json`。存在且含 `server` 字段 → 配置完成，直接进入持续监听。
2. 不存在 → 只问用户一次：服务器地址（quote0_server 部署地址，形如 `http://192.168.1.5:1887`）、设备 ID（可选；服务器已配置默认设备可留空）。写入格式：

   ```json
   {"server": "http://192.168.1.5:1887", "device_id": "你的设备ID", "agent": "Hermes"}
   ```

3. 发一条测试推送确认链路，并请用户看一眼设备：

   ```
   python3 ${HERMES_SKILL_DIR}/scripts/notify.py event=done title="提醒通道已开启" message="skill 配置成功"
   ```

### 持续监听

激活后整个会话每轮持续生效，用户无需再次提醒；命中 When to Use 表中任一节点即推送。

## Pitfalls

- **严禁用推送替换正文**：用户看到推送卡片后会回来读正文，如果正文只剩一句话，等于没有正文。推送不影响回复的内容量和质量。
- 返回 400 且提示设备循环列表中没有画板 API 内容项 → 转告用户：需在 Dot. App 的 Content Studio 中给该设备添加一个「画板 API」内容项后再试。
- 无法连接服务器 → 确认 quote0_server 在运行且局域网可达；最多重试 1 次。
- 推送永远是次要任务：失败最多重试 1 次，仍失败则在回复末尾用一句话告知用户，然后正常结束回合；任何情况下不得因推送失败阻塞、拖延或重做主任务。

## Verification

推送命令退出码 0，stdout 返回 `{"ok": true, ...}`，设备显示对应样式卡片。
