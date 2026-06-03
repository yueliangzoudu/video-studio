"""
闲鱼AI客服 - 桥接服务器 v2.0
功能：对接扣子工作流 + SQLite对话记忆 + Server酱推送通知 + 后台管理页面

使用方法：
1. 修改下方配置区的3个占位符
2. pip install fastapi uvicorn httpx
3. python coze_bridge_v2.py
4. 浏览器打开 http://localhost:9090/admin 查看后台
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
import httpx
import sqlite3
import json
import time
import re
import os
from datetime import datetime

app = FastAPI()

# ==================== 配置区（请修改以下3项） ====================
COZE_API_TOKEN = os.getenv("COZE_API_TOKEN", "pat_ZtaH5mZ33njiV2XKMe3GepuM6iPAwxywDELyCK3vRqP6jSww3d9izVwSw3LtWVlu")
WORKFLOW_ID = os.getenv("WORKFLOW_ID", "7634011080340537396")
SERVERCHAN_KEY = os.getenv("SERVERCHAN_KEY", "SCT344885TA61aw28ZbWynwdOcrzjq8sDI")
# ================================================================

COZE_API_URL = "https://api.coze.cn/v1/workflow/run"
DB_PATH = "xianyu_customers.db"


# ==================== 数据库初始化 ====================
def init_db():
    """启动时自动创建数据库和表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            nickname TEXT DEFAULT '',
            status TEXT DEFAULT 'consulting',
            collected_info TEXT DEFAULT '{}',
            created_at TEXT DEFAULT '',
            updated_at TEXT DEFAULT ''
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)
    conn.commit()
    conn.close()
    print("[数据库] 初始化完成")

init_db()


# ==================== 数据库操作函数 ====================

def get_or_create_customer(customer_id: str, nickname: str = "") -> dict:
    """获取客户记录，不存在则创建"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
    row = c.fetchone()
    if not row:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            "INSERT INTO customers (customer_id, nickname, status, created_at, updated_at) VALUES (?, ?, 'consulting', ?, ?)",
            (customer_id, nickname, now, now)
        )
        conn.commit()
        print(f"[数据库] 新客户创建：{customer_id}")
        row = (customer_id, nickname, "consulting", "{}", now, now)
    conn.close()
    return {
        "customer_id": row[0],
        "nickname": row[1],
        "status": row[2],
        "collected_info": json.loads(row[3]) if row[3] else {},
        "created_at": row[4],
        "updated_at": row[5],
    }


def save_message(customer_id: str, role: str, content: str):
    """保存一条消息到数据库"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO messages (customer_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
        (customer_id, role, content, now)
    )
    c.execute("UPDATE customers SET updated_at = ? WHERE customer_id = ?", (now, customer_id))
    conn.commit()
    conn.close()


def get_conversation_history(customer_id: str, limit: int = 20) -> list:
    """获取客户最近N条对话历史（正序排列）"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT role, content, timestamp FROM messages WHERE customer_id = ? ORDER BY id DESC LIMIT ?",
        (customer_id, limit)
    )
    rows = c.fetchall()
    conn.close()
    # 倒序变正序（最早的消息在前）
    rows = list(reversed(rows))
    return [{"role": row[0], "content": row[1], "timestamp": row[2]} for row in rows]


def update_customer_status(customer_id: str, status: str, collected_info: dict = None):
    """更新客户状态和已收集的需求信息"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if collected_info is not None:
        c.execute(
            "UPDATE customers SET status = ?, collected_info = ?, updated_at = ? WHERE customer_id = ?",
            (status, json.dumps(collected_info, ensure_ascii=False), now, customer_id)
        )
    else:
        c.execute(
            "UPDATE customers SET status = ?, updated_at = ? WHERE customer_id = ?",
            (status, now, customer_id)
        )
    conn.commit()
    conn.close()


def get_all_customers() -> list:
    """获取所有客户列表（按最后更新时间倒序）"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT customer_id, nickname, status, collected_info, created_at, updated_at FROM customers ORDER BY updated_at DESC")
    rows = c.fetchall()
    conn.close()
    return [{
        "customer_id": row[0],
        "nickname": row[1],
        "status": row[2],
        "collected_info": json.loads(row[3]) if row[3] else {},
        "created_at": row[4],
        "updated_at": row[5],
    } for row in rows]


# ==================== Server酱推送 ====================

def notify_owner(customer_id: str, collected_info: dict, nickname: str = ""):
    """客户确认需求后，推送通知到微信"""
    if not SERVERCHAN_KEY or SERVERCHAN_KEY == "你的Server酱SendKey":
        print("[通知] Server酱Key未配置，跳过推送")
        return

    # 把收集的信息格式化
    labels = {
        "duration": "🎬 成片时长",
        "reference_video": "🎥 对标视频/素材链接",
        "bgm": "🎵 BGM",
        "subtitle": "📝 字幕",
        "color_grading": "🎨 画面调色",
        "delivery_time": "⏰ 交付时间",
        "urgent": "⚡ 加急",
    }
    info_lines = []
    for key, label in labels.items():
        val = collected_info.get(key, "")
        if key == "urgent":
            val = "是" if val else "否"
        if val:
            # 多链接换行展示
            if key == "reference_video" and "\n" in val:
                links = [l.strip() for l in val.split("\n") if l.strip()]
                val = "  \n".join(links)
            info_lines.append(f"- {label}：{val}")

    info_text = "\n".join(info_lines) if info_lines else "暂无详细信息"

    try:
        resp = httpx.post(
            f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send",
            data={
                "title": "🔔 客户需求已确认，待报价！",
                "desp": f"""## 客户需求确认

**客户**：{nickname or customer_id}

**需求详情**：
{info_text}

👉 [点击查看完整对话](http://localhost:9090/admin/customer/{customer_id})

---
请及时查看并给出报价~
"""
            },
            timeout=10
        )
        result = resp.json()
        print(f"[通知] 推送结果：{result}")
    except Exception as e:
        print(f"[通知] 推送失败：{e}")


# ==================== 从AI回复中提取结构化信息 ====================

def parse_ai_response(ai_text: str) -> dict:
    """从AI回复中提取JSON结构化数据（stage/collected_info/confirmed）"""
    # 方式1：匹配 ```json ... ``` 代码块
    json_match = re.search(r'```json\s*(\{.*?\})\s*```', ai_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # 方式2：匹配裸JSON对象（包含stage字段）
    json_match = re.search(r'\{\s*"stage"\s*:.*?\}', ai_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    # 没有找到JSON
    return {}


def extract_reply_text(ai_text: str) -> str:
    """从AI回复中提取纯文本部分（去掉JSON结构化数据）"""
    # 去掉 ```json ... ``` 代码块
    text = re.sub(r'```json\s*\{.*?\}\s*```', '', ai_text, flags=re.DOTALL)
    # 去掉残留的裸JSON对象
    text = re.sub(r'\{\s*"stage"\s*:.*?\}', '', text, flags=re.DOTALL)
    # 清理多余空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


# ==================== 调用扣子工作流 ====================

async def call_coze_workflow(user_message: str, customer_id: str, nickname: str = "") -> str:
    """调用扣子工作流，自动带上对话历史和客户状态"""
    # 1. 获取历史对话
    history = get_conversation_history(customer_id)
    history_text = ""
    if history:
        history_lines = []
        for msg in history:
            role_label = "客户" if msg["role"] == "user" else "客服"
            history_lines.append(f"{role_label}：{msg['content']}")
        history_text = "\n".join(history_lines)

    # 2. 获取客户当前状态和已收集信息
    customer = get_or_create_customer(customer_id, nickname)
    collected_info_text = json.dumps(customer["collected_info"], ensure_ascii=False) if customer["collected_info"] else "{}"
    current_stage = customer["status"]

    print(f"[工作流] 调用参数：customer={customer_id}, stage={current_stage}, history_len={len(history)}")

    # 3. 构建请求
    headers = {
        "Authorization": f"Bearer {COZE_API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "workflow_id": WORKFLOW_ID,
        "parameters": {
            "user_message": user_message,
            "conversation_history": history_text,
            "current_stage": current_stage,
            "collected_info": collected_info_text,
        }
    }

    # 4. 发送请求（最多重试1次）
    async with httpx.AsyncClient(timeout=60) as client:
        for attempt in range(2):
            try:
                resp = await client.post(COZE_API_URL, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                if data.get("code") == 0:
                    result = data.get("data", "")
                    print(f"[工作流] 返回成功，长度={len(str(result))}")
                    return result
                else:
                    print(f"[工作流错误] code={data.get('code')}, msg={data.get('msg')}")
                    return "抱歉，系统开小差了，请稍后再试~"
            except httpx.TimeoutException:
                print(f"[工作流超时] 第{attempt+1}次")
                if attempt == 0:
                    continue
                return "抱歉，系统响应较慢，请稍后再试~"
            except Exception as e:
                print(f"[工作流异常] 第{attempt+1}次：{e}")
                if attempt == 0:
                    continue
                return "抱歉，系统繁忙，请稍后再试~"

    return "抱歉，系统繁忙，请稍后再试~"


# ==================== API路由 ====================

@app.post("/xianyu/reply")
async def xianyu_reply(request: Request):
    """
    闲鱼消息入口
    请求体：{"message": "客户消息", "user_id": "客户ID", "nickname": "昵称"}
    返回：{"reply": "AI回复"}
    """
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"reply": "消息格式错误，请重试。"})

    user_message = body.get("message", "").strip()
    customer_id = str(body.get("user_id", "unknown"))
    nickname = body.get("nickname", "")

    if not user_message:
        return JSONResponse({"reply": "请输入您的问题。"})

    print(f"\n{'='*50}")
    print(f"[消息] 客户={customer_id}, 内容={user_message}")

    # 1. 保存客户消息
    get_or_create_customer(customer_id, nickname)
    save_message(customer_id, "user", user_message)

    # 2. 调用工作流（自动带历史+状态）
    ai_response = await call_coze_workflow(user_message, customer_id, nickname)

    # 3. 从扣子工作流返回结果中提取实际回复文本
    # 扣子API返回的data可能是：
    #   - 纯文本（直接是回复）
    #   - JSON字符串，如 {"output":"...", "output1":"...", "response":"..."}
    #   - 闲聊大模型的回复（包含stage/collected_info的JSON）
    # 需要逐层解析，提取出给客户看的文字
    
    # 第一步：尝试解析ai_response为JSON（扣子工作流输出格式）
    parsed_output = None
    if isinstance(ai_response, str):
        try:
            parsed_output = json.loads(ai_response)
        except (json.JSONDecodeError, TypeError):
            pass
    
    # 如果解析成功，尝试从扣子工作流标准输出格式中提取文字
    if isinstance(parsed_output, dict):
        # 扣子工作流"结束"节点的输出格式：{"output":"...", "output1":"...", "response":"..."}
        # 优先取 response，其次取 output
        raw_text = parsed_output.get("response") or parsed_output.get("output") or ""
        if raw_text:
            ai_response = raw_text
    
    # 第二步：在ai_response中提取结构化信息（闲聊大模型的JSON）
    structured = parse_ai_response(ai_response)
    reply_text = extract_reply_text(ai_response) if structured else ai_response

    # 如果提取后纯文本为空，用原始回复
    if not reply_text:
        reply_text = ai_response

    print(f"[回复] {reply_text[:100]}...")

    # 4. 保存AI回复
    save_message(customer_id, "assistant", reply_text)

    # 5. 处理状态变更
    if structured:
        stage = structured.get("stage", "")
        collected_info = structured.get("collected_info", {})
        confirmed = structured.get("confirmed", False)

        # 映射stage到数据库status
        status_map = {
            "greeting": "consulting",
            "collecting": "collecting",
            "confirming": "confirming",
            "done": "confirmed",
        }
        new_status = status_map.get(stage, "consulting")

        # 合并已有信息（AI可能只返回部分字段，保留之前的）
        customer = get_or_create_customer(customer_id, nickname)
        if customer["collected_info"]:
            merged = {**customer["collected_info"], **collected_info}
        else:
            merged = collected_info

        update_customer_status(customer_id, new_status, merged)

        # 客户确认需求 → 推送通知
        if confirmed or stage == "done":
            print(f"[通知] 客户{customer_id}需求已确认，推送通知")
            notify_owner(customer_id, merged, nickname)

    return JSONResponse({"reply": reply_text})


# ==================== 后台管理页面 ====================

@app.get("/admin", response_class=HTMLResponse)
async def admin_page():
    """后台首页 - 客户列表"""
    customers = get_all_customers()
    
    status_label = {
        "consulting": "🟡 咨询中",
        "collecting": "🔵 收集需求中",
        "confirming": "🟣 待客户确认",
        "confirmed": "🟢 已确认待报价",
        "completed": "✅ 已完成",
    }
    
    # 统计数据
    total = len(customers)
    pending_quote = len([c for c in customers if c["status"] == "confirmed"])
    in_progress = len([c for c in customers if c["status"] in ("consulting", "collecting", "confirming")])
    
    rows_html = ""
    for c in customers:
        label = status_label.get(c["status"], c["status"])
        nickname_display = c["nickname"] or "-"
        # 显示收集到的部分信息
        info = c["collected_info"]
        info_preview = ""
        if info.get("duration"):
            info_preview += f"时长:{info['duration']} "
        if info.get("reference_video"):
            # 计算链接数量
            ref_links = [l.strip() for l in info["reference_video"].split("\n") if l.strip()]
            url_count = len([l for l in ref_links if l.startswith("http")])
            info_preview += f"📎{url_count}个链接 " if url_count > 1 else "📎有参考 "
        if info.get("urgent"):
            info_preview += "⚡加急"
        
        rows_html += f"""
        <tr>
            <td>{c['customer_id'][:16]}</td>
            <td>{nickname_display}</td>
            <td>{label}</td>
            <td style="font-size:12px;color:#888">{info_preview}</td>
            <td>{c['updated_at']}</td>
            <td><a href="/admin/customer/{c['customer_id']}">📋 详情</a></td>
        </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>闲鱼客服后台</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 960px; margin: 0 auto; padding: 30px 20px; }}
            h1 {{ font-size: 24px; margin-bottom: 20px; }}
            .stats {{ display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
            .stat-card {{ background: #fff; padding: 16px 24px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); min-width: 140px; }}
            .stat-card .num {{ font-size: 28px; font-weight: 700; color: #4a90d9; }}
            .stat-card .num.pending {{ color: #e67e22; }}
            .stat-card .label {{ font-size: 13px; color: #999; margin-top: 4px; }}
            .table-wrap {{ background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: hidden; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th {{ background: #fafbfc; padding: 12px 14px; text-align: left; font-size: 13px; color: #888; border-bottom: 1px solid #eee; }}
            td {{ padding: 12px 14px; border-bottom: 1px solid #f0f0f0; font-size: 14px; }}
            tr:hover {{ background: #fafbfc; }}
            a {{ color: #4a90d9; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .empty {{ text-align: center; padding: 40px; color: #ccc; font-size: 14px; }}
            .refresh {{ float: right; font-size: 13px; color: #4a90d9; cursor: pointer; }}
        </style>
    </head>
    <body>
    <div class="container">
        <h1>📋 闲鱼客服后台 <a class="refresh" href="/admin">🔄 刷新</a></h1>
        <div class="stats">
            <div class="stat-card"><div class="num">{total}</div><div class="label">总客户</div></div>
            <div class="stat-card"><div class="num pending">{pending_quote}</div><div class="label">待报价</div></div>
            <div class="stat-card"><div class="num">{in_progress}</div><div class="label">咨询中</div></div>
        </div>
        <div class="table-wrap">
            <table>
                <tr><th>客户ID</th><th>昵称</th><th>状态</th><th>需求摘要</th><th>最后更新</th><th>操作</th></tr>
                {rows_html or '<tr><td colspan="6" class="empty">暂无客户数据</td></tr>'}
            </table>
        </div>
    </div>
    </body>
    </html>
    """


@app.get("/admin/customer/{customer_id}", response_class=HTMLResponse)
async def customer_detail(customer_id: str):
    """客户详情页 - 完整对话记录 + 收集的需求信息"""
    customer = get_or_create_customer(customer_id)
    history = get_conversation_history(customer_id, limit=200)

    # 需求信息展示
    info = customer["collected_info"]
    labels = {
        "duration": "🎬 成片时长",
        "reference_video": "🎥 对标视频/素材链接",
        "bgm": "🎵 BGM",
        "subtitle": "📝 字幕",
        "color_grading": "🎨 画面调色",
        "delivery_time": "⏰ 交付时间",
        "urgent": "⚡ 加急",
    }
    info_html = ""
    for key, label in labels.items():
        val = info.get(key, "")
        if key == "urgent":
            val = "是" if val else "否"
        if val:
            # 对标视频/素材链接：多个链接分行展示，每个链接可点击
            if key == "reference_video":
                # 按换行拆分多个链接
                links = [l.strip() for l in val.split("\n") if l.strip()]
                link_items = []
                for i, link in enumerate(links):
                    # 判断是URL还是提取码
                    if link.startswith("http"):
                        link_items.append(f'<a href="{link}" target="_blank" class="ref-link">📎 链接{i+1}：{link[:60]}{"..." if len(link)>60 else ""}</a>')
                    else:
                        # 提取码等附加信息
                        link_items.append(f'<span class="ref-extra">🔑 {link}</span>')
                val_html = "<br>".join(link_items)
                info_html += f'<div class="info-item"><span class="info-label">{label}</span><div class="info-value links-area">{val_html}</div></div>'
            else:
                info_html += f'<div class="info-item"><span class="info-label">{label}</span><span class="info-value">{val}</span></div>'
    if not info_html:
        info_html = '<div style="color:#999">暂未收集到需求信息</div>'

    # 对话记录展示
    chat_html = ""
    for msg in history:
        role_class = "user" if msg["role"] == "user" else "bot"
        role_label = "👤 客户" if msg["role"] == "user" else "🤖 客服"
        content = msg["content"]
        # 把链接变成可点击的
        content = re.sub(r'(https?://\S+)', r'<a href="\1" target="_blank">\1</a>', content)
        # 换行处理
        content = content.replace("\n", "<br>")
        chat_html += f"""
        <div class="msg {role_class}">
            <div class="role">{role_label} <span class="time">{msg['timestamp']}</span></div>
            <div class="content">{content}</div>
        </div>"""

    status_label = {
        "consulting": "🟡 咨询中",
        "collecting": "🔵 收集需求中",
        "confirming": "🟣 待客户确认",
        "confirmed": "🟢 已确认待报价",
        "completed": "✅ 已完成",
    }

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>客户详情 - {customer_id}</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 800px; margin: 0 auto; padding: 30px 20px; }}
            .back {{ margin-bottom: 16px; }}
            .back a {{ color: #4a90d9; text-decoration: none; font-size: 14px; }}
            .back a:hover {{ text-decoration: underline; }}
            h1 {{ font-size: 22px; margin-bottom: 8px; }}
            .meta {{ font-size: 13px; color: #888; margin-bottom: 20px; }}
            .info-box {{ background: #fff; padding: 18px 22px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 24px; }}
            .info-box h3 {{ font-size: 16px; color: #4a90d9; margin-bottom: 12px; }}
            .info-item {{ display: flex; margin: 8px 0; font-size: 14px; }}
            .info-label {{ min-width: 110px; color: #666; }}
            .info-value {{ color: #333; font-weight: 500; }}
            .links-area {{ display: flex; flex-direction: column; gap: 6px; }}
            .ref-link {{ color: #4a90d9; text-decoration: none; font-size: 13px; word-break: break-all; }}
            .ref-link:hover {{ text-decoration: underline; }}
            .ref-extra {{ color: #e67e22; font-size: 13px; font-weight: 600; }}
            h2 {{ font-size: 18px; margin-bottom: 12px; }}
            .chat {{ display: flex; flex-direction: column; gap: 10px; }}
            .msg {{ padding: 12px 16px; border-radius: 10px; max-width: 88%; font-size: 14px; line-height: 1.6; word-break: break-all; }}
            .msg.user {{ background: #e8f5e9; align-self: flex-end; }}
            .msg.bot {{ background: #fff; align-self: flex-start; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
            .role {{ font-size: 12px; color: #999; margin-bottom: 4px; }}
            .role .time {{ margin-left: 8px; color: #bbb; }}
            .content {{ white-space: pre-wrap; }}
            .empty {{ color: #ccc; text-align: center; padding: 40px; }}
        </style>
    </head>
    <body>
    <div class="container">
        <div class="back"><a href="/admin">← 返回客户列表</a></div>
        <h1>📋 客户详情</h1>
        <div class="meta">
            ID：{customer_id} &nbsp;|&nbsp; 
            昵称：{customer['nickname'] or '-'} &nbsp;|&nbsp; 
            状态：{status_label.get(customer['status'], customer['status'])} &nbsp;|&nbsp;
            首次咨询：{customer['created_at']}
        </div>

        <div class="info-box">
            <h3>📋 已收集需求</h3>
            {info_html}
        </div>

        <h2>💬 完整对话记录</h2>
        <div class="chat">
            {chat_html or '<div class="empty">暂无对话记录</div>'}
        </div>
    </div>
    </body>
    </html>
    """


# ==================== 辅助接口 ====================

@app.get("/chat-summary/{date}")
async def chat_summary(date: str):
    """查询某日的对话摘要（按客户分组）"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT customer_id, role, content, timestamp FROM messages WHERE timestamp LIKE ? ORDER BY timestamp",
        (f"{date}%",)
    )
    rows = c.fetchall()
    conn.close()

    summary = {}
    for row in rows:
        cid = row[0]
        if cid not in summary:
            summary[cid] = []
        summary[cid].append({
            "role": row[1],
            "content": row[2],
            "timestamp": row[3],
        })

    return JSONResponse({"date": date, "summary": summary})


@app.get("/api/customers")
async def api_customers():
    """API接口：获取所有客户列表（JSON格式，方便程序调用）"""
    customers = get_all_customers()
    return JSONResponse(customers)


@app.get("/api/customer/{customer_id}")
async def api_customer_detail(customer_id: str):
    """API接口：获取单个客户详情+对话记录"""
    customer = get_or_create_customer(customer_id)
    history = get_conversation_history(customer_id, limit=200)
    return JSONResponse({
        "customer": customer,
        "messages": history,
    })


# ==================== OpenAI兼容接口 ====================
# xianyu-auto-reply 的AI设置走的是OpenAI格式的 /v1/chat/completions 接口
# 这里加一个兼容层，把OpenAI格式转成我们的桥接格式

@app.post("/v1/chat/completions")
async def openai_compat(request: Request):
    """兼容OpenAI格式的接口，供xianyu-auto-reply的AI设置调用"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "无效请求"}, status_code=400)

    # 从OpenAI格式提取消息
    messages = body.get("messages", [])
    if not messages:
        return JSONResponse({"error": "消息为空"}, status_code=400)

    # 提取最后一条用户消息（清理auto-reply附加的时间戳等前缀）
    user_message = ""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            user_message = msg.get("content", "")
            break

    if not user_message:
        user_message = messages[-1].get("content", "")

    # 清理auto-reply添加的时间戳前缀，如 "[2026-05-03 23:16:45] 客服："
    # 只保留客户实际说的内容
    user_message = re.sub(r'^\[?\d{4}[-:]\d{2}[-:]\d{2}\s*\d{2}:\d{2}:\d{2}\]?\s*(客户|assistant|user)[：:]\s*', '', user_message)
    user_message = user_message.strip()

    # 尝试从消息中提取user_id和nickname
    customer_id = "unknown"
    nickname = ""
    for msg in messages:
        content = msg.get("content", "")
        # 从system消息中提取
        if msg.get("role") == "system":
            try:
                import json as _json
                extra = _json.loads(content)
                if "user_id" in extra:
                    customer_id = str(extra.get("user_id", "unknown"))
                    nickname = extra.get("nickname", "")
            except:
                pass
            # 从system消息文本中提取send_user_id
            uid_match = re.search(r'send_user_id[：:=]\s*(\S+)', content)
            if uid_match and customer_id == "unknown":
                customer_id = uid_match.group(1).strip()
            name_match = re.search(r'send_user_name[：:=]\s*(.+)', content)
            if name_match and not nickname:
                nickname = name_match.group(1).strip()

    print(f"\n{'='*50}")
    print(f"[OpenAI兼容] 客户={customer_id}, 内容={user_message}")

    # 保存客户消息
    get_or_create_customer(customer_id, nickname)
    save_message(customer_id, "user", user_message)

    # 调用工作流
    ai_response = await call_coze_workflow(user_message, customer_id, nickname)

    # 解析回复（跟 /xianyu/reply 一样的逻辑）
    parsed_output = None
    if isinstance(ai_response, str):
        try:
            parsed_output = json.loads(ai_response)
        except (json.JSONDecodeError, TypeError):
            pass

    if isinstance(parsed_output, dict):
        raw_text = parsed_output.get("response") or parsed_output.get("output") or ""
        if raw_text:
            ai_response = raw_text

    structured = parse_ai_response(ai_response)
    reply_text = extract_reply_text(ai_response) if structured else ai_response

    if not reply_text:
        reply_text = ai_response

    print(f"[回复] {reply_text[:100]}...")

    # 保存AI回复
    save_message(customer_id, "assistant", reply_text)

    # 处理状态变更
    if structured:
        stage = structured.get("stage", "")
        collected_info = structured.get("collected_info", {})
        confirmed = structured.get("confirmed", False)

        status_map = {
            "greeting": "consulting",
            "collecting": "collecting",
            "confirming": "confirming",
            "done": "confirmed",
        }
        new_status = status_map.get(stage, "consulting")

        customer = get_or_create_customer(customer_id, nickname)
        if customer["collected_info"]:
            merged = {**customer["collected_info"], **collected_info}
        else:
            merged = collected_info

        update_customer_status(customer_id, new_status, merged)

        if confirmed or stage == "done":
            print(f"[通知] 客户{customer_id}需求已确认，推送通知")
            notify_owner(customer_id, merged, nickname)

    # 返回OpenAI格式
    return JSONResponse({
        "id": "chatcmpl-bridge",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": "coze-bridge",
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": reply_text
            },
            "finish_reason": "stop"
        }],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0
        }
    })


# ==================== 启动 ====================

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("闲鱼AI客服桥接服务器 v2.0 启动中...")
    print(f"数据库路径：{DB_PATH}")
    print(f"工作流ID：{WORKFLOW_ID}")
    print(f"Server酱：{'已配置' if SERVERCHAN_KEY != '你的Server酱SendKey' else '未配置'}")
    print(f"后台地址：http://localhost:9090/admin")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=9090)
