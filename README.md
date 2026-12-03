# dot-notify

把 Agent 的工作进展实时推送到 [Dot.](https://dotinc.co/) 墨水屏设备。任务完成、阶段推进、出错受阻或等待确认时，设备会显示对应样式的提醒卡片。

## 安装

```bash
# 克隆到 Trae skills 目录
git clone https://github.com/Aesir2698/dot_notify_skill.git ~/.trae-cn/skills/dot-notify
```

需要在环境中安装 Trae 的 Skill 系统。skill 通过 `quote0_server` 桥接服务与 Dot 设备通信。

## 配置

首次启用时，需提供 quote0_server 部署地址和设备 ID（可选）。配置写入 `~/.dot-notify.json`：

```json
{"server": "http://192.168.1.5:1887", "device_id": "你的设备ID", "agent": "Hermes"}
```

## 使用

在 Trae 对话中激活 `dot-notify` skill 后，Agent 会在以下节点自动推送：

| 节点 | event | 触发条件 |
|------|-------|----------|
| 任务完成 | `done` | 任务全部完成且验证通过 |
| 阶段推进 | `step` | 完成一个大阶段，后续仍有工作 |
| 重大交付 | `reply` | 产出报告、文档、长文交付 |
| 出错受阻 | `alert` | 任务失败、报错或被阻塞 |
| 等待确认 | `wait` | 需要用户选择或补充信息 |

> **推送是附属品，不是回复本身。** Agent 会先输出完整正文，再附加推送。推送不影响回复的内容量和质量。

手动调用：

```bash
python3 scripts/notify.py event=done title="部署完成" message="生产环境已上线"
```

## API 参考

完整请求参数、事件别名和响应格式见 [references/api.md](references/api.md)。

## 前置条件

- 目标设备的循环列表中需有至少一个「画板 API」内容项（Dot. App → Content Studio 添加）
- quote0_server 需在局域网或公网可达