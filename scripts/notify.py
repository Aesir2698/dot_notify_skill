#!/usr/bin/env python3
"""dot-notify 推送脚本 — 把里程碑提醒卡片发送到用户的 Dot. 墨水屏设备。

用法:
    python3 notify.py event=done title="重构完成" message="42 个文件全部通过测试"
    python3 notify.py event=step title="后台开发" progress="3/5"
    python3 notify.py event=alert title="构建失败" message="缺少环境变量 DB_URL"

配置文件 ~/.dot-notify.json:
    {"server": "http://192.168.1.5:1887", "device_id": "可选", "agent": "可选"}

退出码: 0 成功, 1 失败（stdout 输出 JSON，失败时含 error 字段）。
"""
import json
import pathlib
import sys
import urllib.error
import urllib.request

CONFIG = pathlib.Path.home() / ".dot-notify.json"

# 本副本所属 agent，显示在提醒卡片底部（命令行 agent= 参数可覆盖）
DEFAULT_AGENT = "Hermes"


def die(msg: str) -> None:
    print(json.dumps({"ok": False, "error": msg}, ensure_ascii=False))
    sys.exit(1)


def main() -> None:
    if not CONFIG.exists():
        die(f"配置文件不存在 {CONFIG}，请先按 SKILL.md 完成首次配置")
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die(f"配置文件解析失败 {CONFIG}，{e}")
    server = str(cfg.get("server") or "").rstrip("/")
    if not server:
        die("配置缺少 server 字段")

    kv = {}
    for arg in sys.argv[1:]:
        if "=" in arg:
            k, v = arg.split("=", 1)
            kv[k.strip()] = v
    title = kv.get("title", "").strip()
    if not title:
        die("缺少 title 参数，例如 title=\"任务完成\"")

    payload = {
        "event": kv.get("event", "done"),
        "title": title,
        "message": kv.get("message", ""),
        "agent": kv.get("agent") or DEFAULT_AGENT,
    }
    if "progress" in kv:
        payload["progress"] = kv["progress"]
    if cfg.get("device_id"):
        payload["device_id"] = cfg["device_id"]

    req = urllib.request.Request(
        server + "/api/notify",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    # 直连不走系统代理（服务器通常在局域网或本机）
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        print(json.dumps(body, ensure_ascii=False, indent=2))
        sys.exit(0)
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read().decode("utf-8")).get("error", "")
        except Exception:
            detail = e.reason
        die(f"HTTP {e.code}，{detail}")
    except urllib.error.URLError as e:
        die(f"无法连接 {server}，{e.reason}")


if __name__ == "__main__":
    main()
