"""
闲鱼AI客服 - 桥接服务器 v3.0
功能：对接扣子工作流 + SQLite对话记忆 + Server酱推送 + 后台管理 + 订单系统 + 剪辑师管理

新增功能（相比v2）：
- 编辑师管理：支持剪辑师注册、登录、资料更新
- 订单系统：从AI客服自动创建订单，剪辑师可接单、提交交付
- 小程序API：为微信小程序提供REST API接口

使用方法：
1. 修改下方配置区的3个占位符（API密钥、工作流ID、Server酱）
2. pip install fastapi uvicorn httpx
3. python 桥接服务器v3.py
4. 后台管理：http://localhost:9090/admin
5. 小程序API：http://localhost:9090/api/editor/login 等

作者：AI助手
"""

from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse, HTMLResponse
import httpx
import sqlite3
import json
import time
import re
import os
from datetime import datetime
from typing import Optional, List

# ==================== FastAPI应用初始化 ====================
app = FastAPI(title="闲鱼AI客服桥接服务器", version="3.0")

# ==================== 配置区（请修改以下3项） ====================
# 扣子API令牌（从 https://.coze.cn/settings 检查获取）
COZE_API_TOKEN = os.getenv("COZE_API_TOKEN", "pat_ZtaH5mZ33njiV2XKMe3GepuM6iPAwxywDELyCK3vRqP6jSww3d9izVwSw3LtWVlu")

# 扣子工作流ID（在Coze平台创建的工作流ID）
WORKFLOW_ID = os.getenv("WORKFLOW_ID", "7634011080340537396")

# Server酱SendKey（用于微信推送通知）
# 注册地址：https://sct.ftqq.com/
SERVERCHAN_KEY = os.getenv("SERVERCHAN_KEY", "SCT344885TA61aw28ZbWynwdOcrzjq8sDI")
# ================================================================

COZE_API_URL = "https://api.coze.cn/v1/workflow/run"

# 数据库文件路径（v3使用新的数据库文件）
DB_PATH = "bridge_v3.db"


# ==================== 数据库初始化 ====================
def init_db():
    """
    启动时自动创建数据库和所有需要的表
    
    表结构说明：
    1. customers - 客户信息表（保留v2功能）
    2. messages - 对话记录表（保留v2功能）
    3. editors - 剪辑师信息表（v3新增）
    4. orders - 订单信息表（v3新增）
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # ========== 客户表（保留v2） ==========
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
    
    # ========== 消息表（保留v2） ==========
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
    
    # ========== 剪辑师表（v3新增） ==========
    c.execute("""
        CREATE TABLE IF NOT EXISTS editors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wx_openid TEXT UNIQUE NOT NULL,      -- 微信OpenID（唯一标识）
            nickname TEXT DEFAULT '',             -- 昵称
            avatar_url TEXT DEFAULT '',           -- 头像URL
            phone TEXT DEFAULT '',                -- 联系电话
            skills TEXT DEFAULT '[]',             -- 技能标签，JSON数组如["短视频","宣传片"]
            status TEXT DEFAULT 'active',         -- active=可用, inactive=暂停接单
            rating REAL DEFAULT 5.0,              -- 评分（1-5分）
            completed_orders_count INTEGER DEFAULT 0,  -- 已完成订单数
            created_at TEXT DEFAULT '',           -- 注册时间
            updated_at TEXT DEFAULT ''            -- 最后更新时间
        )
    """)
    
    # ========== 订单表（v3新增） ==========
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,            -- 客户ID（关联customers表）
            editor_id INTEGER,                    -- 剪辑师ID（关联editors表，可为空）
            status TEXT DEFAULT 'pending',         -- 订单状态
            
            -- 从AI客服收集的需求信息（JSON格式）
            collected_info TEXT DEFAULT '{}',
            
            -- 参考视频/素材链接（多个换行分隔）
            reference_videos TEXT DEFAULT '',
            
            -- 订单金额和截止时间
            price REAL DEFAULT 0,                  -- 报价金额
            deadline TEXT DEFAULT '',              -- 截止时间
            
            -- 时间戳记录
            created_at TEXT DEFAULT '',           -- 创建时间
            accepted_at TEXT DEFAULT '',          -- 接单时间
            delivered_at TEXT DEFAULT '',         -- 交付时间
            completed_at TEXT DEFAULT '',         -- 完成时间
            cancelled_at TEXT DEFAULT '',         -- 取消时间
            
            -- 交付相关
            delivery_url TEXT DEFAULT '',         -- 交付链接
            remarks TEXT DEFAULT '',               -- 备注
            
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (editor_id) REFERENCES editors(id)
        )
    """)
    
    conn.commit()
    conn.close()
    print("[数据库] 初始化完成（v3版本）")


# 执行数据库初始化
init_db()


# ==================== 数据库操作函数（v2原有功能） ====================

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


# ==================== 订单相关数据库操作（v3新增） ====================

def create_order_from_customer(customer_id: str, collected_info: dict, reference_videos: str = "") -> int:
    """
    为客户创建一个新订单
    
    Args:
        customer_id: 客户ID
        collected_info: 从AI客服收集的需求信息字典
        reference_videos: 参考视频链接（多个换行分隔）
    
    Returns:
        新创建的订单ID
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 从collected_info中提取截止时间（如果有）
    deadline = collected_info.get("delivery_time", "") if collected_info else ""
    
    c.execute("""
        INSERT INTO orders (
            customer_id, status, collected_info, reference_videos,
            deadline, created_at
        ) VALUES (?, 'pending', ?, ?, ?, ?)
    """, (
        customer_id,
        json.dumps(collected_info, ensure_ascii=False),
        reference_videos,
        deadline,
        now
    ))
    
    order_id = c.lastrowid
    conn.commit()
    conn.close()
    
    print(f"[订单] 创建新订单 #{order_id}，客户={customer_id}")
    return order_id


def get_order_by_id(order_id: int) -> Optional[dict]:
    """根据订单ID获取订单详情"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT o.*, e.nickname as editor_nickname, e.avatar_url as editor_avatar
        FROM orders o
        LEFT JOIN editors e ON o.editor_id = e.id
        WHERE o.id = ?
    """, (order_id,))
    row = c.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return {
        "id": row[0],
        "customer_id": row[1],
        "editor_id": row[2],
        "status": row[3],
        "collected_info": json.loads(row[4]) if row[4] else {},
        "reference_videos": row[5],
        "price": row[6],
        "deadline": row[7],
        "created_at": row[8],
        "accepted_at": row[9],
        "delivered_at": row[10],
        "completed_at": row[11],
        "cancelled_at": row[12],
        "delivery_url": row[13],
        "remarks": row[14],
        "editor_nickname": row[15] if len(row) > 15 else None,
        "editor_avatar": row[16] if len(row) > 16 else None,
    }


def get_available_orders() -> list:
    """获取所有可接的订单（status=pending）"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.customer_id, o.status, o.collected_info, o.reference_videos,
               o.deadline, o.created_at, c.nickname as customer_nickname
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.status = 'pending'
        ORDER BY o.created_at DESC
    """)
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": row[0],
        "customer_id": row[1],
        "status": row[2],
        "collected_info": json.loads(row[3]) if row[3] else {},
        "reference_videos": row[4],
        "deadline": row[5],
        "created_at": row[6],
        "customer_nickname": row[7] or "匿名客户",
    } for row in rows]


def get_editor_orders(editor_id: int) -> list:
    """获取指定剪辑师的所有订单"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT o.id, o.customer_id, o.status, o.collected_info, o.reference_videos,
               o.price, o.deadline, o.created_at, o.accepted_at, o.delivered_at,
               o.completed_at, o.delivery_url, c.nickname as customer_nickname
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.editor_id = ?
        ORDER BY o.created_at DESC
    """, (editor_id,))
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": row[0],
        "customer_id": row[1],
        "status": row[2],
        "collected_info": json.loads(row[3]) if row[3] else {},
        "reference_videos": row[4],
        "price": row[5],
        "deadline": row[6],
        "created_at": row[7],
        "accepted_at": row[8],
        "delivered_at": row[9],
        "completed_at": row[10],
        "delivery_url": row[11],
        "customer_nickname": row[12] or "匿名客户",
    } for row in rows]


def accept_order(order_id: int, editor_id: int) -> bool:
    """
    剪辑师接单
    
    Args:
        order_id: 订单ID
        editor_id: 剪辑师ID
    
    Returns:
        是否成功
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 检查订单是否可接（状态必须是pending）
    c.execute("SELECT status FROM orders WHERE id = ?", (order_id,))
    row = c.fetchone()
    if not row or row[0] != 'pending':
        conn.close()
        return False
    
    # 更新订单状态
    c.execute("""
        UPDATE orders 
        SET status = 'accepted', editor_id = ?, accepted_at = ?
        WHERE id = ? AND status = 'pending'
    """, (editor_id, now, order_id))
    
    conn.commit()
    success = c.rowcount > 0
    conn.close()
    
    if success:
        print(f"[订单] 剪辑师 #{editor_id} 接单 #{order_id}")
    return success


def deliver_order(order_id: int, editor_id: int, delivery_url: str, remarks: str = "") -> bool:
    """
    剪辑师提交交付
    
    Args:
        order_id: 订单ID
        editor_id: 剪辑师ID（验证是否是当前接单的人）
        delivery_url: 交付链接
        remarks: 备注
    
    Returns:
        是否成功
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 检查订单是否可交付（状态必须是accepted且是当前剪辑师接的单）
    c.execute("SELECT status, editor_id FROM orders WHERE id = ?", (order_id,))
    row = c.fetchone()
    if not row or row[0] != 'accepted' or row[1] != editor_id:
        conn.close()
        return False
    
    # 更新订单状态
    c.execute("""
        UPDATE orders 
        SET status = 'delivered', delivery_url = ?, remarks = ?, delivered_at = ?
        WHERE id = ?
    """, (delivery_url, remarks, now, order_id))
    
    conn.commit()
    success = c.rowcount > 0
    conn.close()
    
    if success:
        print(f"[订单] 剪辑师 #{editor_id} 提交交付 #{order_id}")
    return success


def complete_order(order_id: int) -> bool:
    """店主确认订单完成"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    c.execute("""
        UPDATE orders 
        SET status = 'completed', completed_at = ?
        WHERE id = ? AND status = 'delivered'
    """, (now, order_id))
    
    success = c.rowcount > 0
    if success:
        # 更新剪辑师的已完成订单数
        c.execute("SELECT editor_id FROM orders WHERE id = ?", (order_id,))
        row = c.fetchone()
        if row and row[0]:
            c.execute("""
                UPDATE editors 
                SET completed_orders_count = completed_orders_count + 1
                WHERE id = ?
            """, (row[0],))
    
    conn.commit()
    conn.close()
    
    if success:
        print(f"[订单] 订单 #{order_id} 已完成")
    return success


def cancel_order(order_id: int, reason: str = "") -> bool:
    """取消订单"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    c.execute("""
        UPDATE orders 
        SET status = 'cancelled', cancelled_at = ?, remarks = remarks || ?
        WHERE id = ? AND status IN ('pending', 'accepted')
    """, (now, f"\n取消原因: {reason}" if reason else "", order_id))
    
    conn.commit()
    success = c.rowcount > 0
    conn.close()
    
    if success:
        print(f"[订单] 订单 #{order_id} 已取消")
    return success


# ==================== 剪辑师相关数据库操作（v3新增） ====================

def get_or_create_editor(wx_openid: str, nickname: str = "", avatar_url: str = "") -> dict:
    """
    获取或创建剪辑师（用于微信登录）
    如果openid已存在则返回现有信息，否则创建新记录
    
    Args:
        wx_openid: 微信OpenID
        nickname: 昵称
        avatar_url: 头像URL
    
    Returns:
        剪辑师信息字典
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    c.execute("SELECT * FROM editors WHERE wx_openid = ?", (wx_openid,))
    row = c.fetchone()
    
    if not row:
        # 创建新剪辑师
        c.execute("""
            INSERT INTO editors (wx_openid, nickname, avatar_url, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (wx_openid, nickname, avatar_url, now, now))
        conn.commit()
        print(f"[剪辑师] 新剪辑师注册：{wx_openid}")
        row = (c.lastrowid, wx_openid, nickname, avatar_url, "", "[]", "active", 5.0, 0, now, now)
    
    conn.close()
    
    return {
        "id": row[0],
        "wx_openid": row[1],
        "nickname": row[2],
        "avatar_url": row[3],
        "phone": row[4],
        "skills": json.loads(row[5]) if row[5] else [],
        "status": row[6],
        "rating": row[7],
        "completed_orders_count": row[8],
        "created_at": row[9],
        "updated_at": row[10],
    }


def get_editor_by_id(editor_id: int) -> Optional[dict]:
    """根据ID获取剪辑师信息"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM editors WHERE id = ?", (editor_id,))
    row = c.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return {
        "id": row[0],
        "wx_openid": row[1],
        "nickname": row[2],
        "avatar_url": row[3],
        "phone": row[4],
        "skills": json.loads(row[5]) if row[5] else [],
        "status": row[6],
        "rating": row[7],
        "completed_orders_count": row[8],
        "created_at": row[9],
        "updated_at": row[10],
    }


def update_editor_profile(editor_id: int, nickname: str = None, avatar_url: str = None,
                          phone: str = None, skills: list = None, status: str = None) -> bool:
    """
    更新剪辑师资料
    
    Args:
        editor_id: 剪辑师ID
        nickname: 昵称（可选）
        avatar_url: 头像URL（可选）
        phone: 联系电话（可选）
        skills: 技能标签列表（可选）
        status: 状态 active/inactive（可选）
    
    Returns:
        是否成功
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    updates = []
    params = []
    
    if nickname is not None:
        updates.append("nickname = ?")
        params.append(nickname)
    if avatar_url is not None:
        updates.append("avatar_url = ?")
        params.append(avatar_url)
    if phone is not None:
        updates.append("phone = ?")
        params.append(phone)
    if skills is not None:
        updates.append("skills = ?")
        params.append(json.dumps(skills, ensure_ascii=False))
    if status is not None:
        updates.append("status = ?")
        params.append(status)
    
    if not updates:
        conn.close()
        return False
    
    updates.append("updated_at = ?")
    params.append(now)
    params.append(editor_id)
    
    c.execute(f"UPDATE editors SET {', '.join(updates)} WHERE id = ?", params)
    conn.commit()
    success = c.rowcount > 0
    conn.close()
    
    if success:
        print(f"[剪辑师] #{editor_id} 资料已更新")
    return success


def get_all_editors() -> list:
    """获取所有剪辑师列表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM editors ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": row[0],
        "wx_openid": row[1],
        "nickname": row[2],
        "avatar_url": row[3],
        "phone": row[4],
        "skills": json.loads(row[5]) if row[5] else [],
        "status": row[6],
        "rating": row[7],
        "completed_orders_count": row[8],
        "created_at": row[9],
        "updated_at": row[10],
    } for row in rows]


def get_all_orders() -> list:
    """获取所有订单列表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT o.*, e.nickname as editor_nickname, c.nickname as customer_nickname
        FROM orders o
        LEFT JOIN editors e ON o.editor_id = e.id
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        ORDER BY o.created_at DESC
    """)
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": row[0],
        "customer_id": row[1],
        "editor_id": row[2],
        "status": row[3],
        "collected_info": json.loads(row[4]) if row[4] else {},
        "reference_videos": row[5],
        "price": row[6],
        "deadline": row[7],
        "created_at": row[8],
        "accepted_at": row[9],
        "delivered_at": row[10],
        "completed_at": row[11],
        "cancelled_at": row[12],
        "delivery_url": row[13],
        "remarks": row[14],
        "editor_nickname": row[15],
        "customer_nickname": row[16],
    } for row in rows]


# ==================== Server酱推送（v3增强） ====================

def notify_owner(customer_id: str, collected_info: dict, nickname: str = ""):
    """客户确认需求后，推送通知到微信"""
    if not SERVERCHAN_KEY or SERVERCHAN_KEY == "你的Server酱SendKey":
        print("[通知] Server酱Key未配置，跳过推送")
        return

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


def notify_new_order(order_id: int, customer_id: str, collected_info: dict, nickname: str = ""):
    """
    新订单创建时，推送通知到店主
    
    Args:
        order_id: 订单ID
        customer_id: 客户ID
        collected_info: 收集的需求信息
        nickname: 客户昵称
    """
    if not SERVERCHAN_KEY or SERVERCHAN_KEY == "你的Server酱SendKey":
        print("[通知] Server酱Key未配置，跳过推送")
        return

    labels = {
        "duration": "🎬 成片时长",
        "reference_video": "🎥 参考素材",
        "bgm": "🎵 BGM",
        "subtitle": "📝 字幕",
        "color_grading": "🎨 调色",
        "delivery_time": "⏰ 交付时间",
        "urgent": "⚡ 加急",
    }
    info_lines = []
    for key, label in labels.items():
        val = collected_info.get(key, "")
        if key == "urgent":
            val = "是" if val else "否"
        if val:
            info_lines.append(f"- {label}：{val}")

    info_text = "\n".join(info_lines) if info_lines else "暂无详细信息"

    try:
        resp = httpx.post(
            f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send",
            data={
                "title": "📋 新订单待接单！",
                "desp": f"""## 新订单通知

**订单号**：#{order_id}
**客户**：{nickname or customer_id}

**需求详情**：
{info_text}

👉 [点击处理订单](http://localhost:9090/admin/orders)

---
剪辑师可在小程序中接单~
"""
            },
            timeout=10
        )
        result = resp.json()
        print(f"[通知] 新订单推送结果：{result}")
    except Exception as e:
        print(f"[通知] 新订单推送失败：{e}")


# ==================== 从AI回复中提取结构化信息 ====================

def parse_ai_response(ai_text: str) -> dict:
    """从AI回复中提取JSON结构化数据（stage/collected_info/confirmed）"""
    json_match = re.search(r'```json\s*(\{.*?\})\s*```', ai_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    json_match = re.search(r'\{\s*"stage"\s*:.*?\}', ai_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    return {}


def extract_reply_text(ai_text: str) -> str:
    """从AI回复中提取纯文本部分（去掉JSON结构化数据）"""
    text = re.sub(r'```json\s*\{.*?\}\s*```', '', ai_text, flags=re.DOTALL)
    text = re.sub(r'\{\s*"stage"\s*:.*?\}', '', text, flags=re.DOTALL)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


# ==================== 调用扣子工作流 ====================

async def call_coze_workflow(user_message: str, customer_id: str, nickname: str = "") -> str:
    """调用扣子工作流，自动带上对话历史和客户状态"""
    history = get_conversation_history(customer_id)
    history_text = ""
    if history:
        history_lines = []
        for msg in history:
            role_label = "客户" if msg["role"] == "user" else "客服"
            history_lines.append(f"{role_label}：{msg['content']}")
        history_text = "\n".join(history_lines)

    customer = get_or_create_customer(customer_id, nickname)
    collected_info_text = json.dumps(customer["collected_info"], ensure_ascii=False) if customer["collected_info"] else "{}"
    current_stage = customer["status"]

    print(f"[工作流] 调用参数：customer={customer_id}, stage={current_stage}, history_len={len(history)}")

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


# ==================== API路由：闲鱼消息入口（保留v2） ====================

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

    # 2. 调用工作流
    ai_response = await call_coze_workflow(user_message, customer_id, nickname)

    # 3. 解析回复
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
    
    # 4. 处理状态变更
    structured = parse_ai_response(ai_response)
    reply_text = extract_reply_text(ai_response) if structured else ai_response

    if not reply_text:
        reply_text = ai_response

    print(f"[回复] {reply_text[:100]}...")

    # 5. 保存AI回复
    save_message(customer_id, "assistant", reply_text)

    # 6. 处理状态变更和订单创建（v3新增）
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

        # 客户确认需求 → 推送通知 + 创建订单（v3新增）
        if confirmed or stage == "done":
            print(f"[通知] 客户{customer_id}需求已确认，推送通知")
            notify_owner(customer_id, merged, nickname)
            
            # ========== v3新增：自动创建订单 ==========
            # 提取参考视频链接
            reference_videos = merged.get("reference_video", "") or ""
            # 创建订单
            order_id = create_order_from_customer(customer_id, merged, reference_videos)
            # 推送新订单通知
            notify_new_order(order_id, customer_id, merged, nickname)

    return JSONResponse({"reply": reply_text})


# ==================== API路由：小程序接口（v3新增） ====================

@app.post("/api/editor/login")
async def editor_login(request: Request):
    """
    剪辑师微信登录
    
    请求体：{"wx_openid": "微信OpenID", "nickname": "昵称", "avatar_url": "头像URL"}
    返回：剪辑师信息
    
    注意：实际项目中，微信登录的openid应该通过微信授权获取
    这里提供简化版本，直接传入openid（后续可对接微信API）
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="请求格式错误")
    
    wx_openid = body.get("wx_openid", "").strip()
    nickname = body.get("nickname", "")
    avatar_url = body.get("avatar_url", "")
    
    if not wx_openid:
        raise HTTPException(status_code=400, detail="wx_openid不能为空")
    
    # 获取或创建剪辑师
    editor = get_or_create_editor(wx_openid, nickname, avatar_url)
    
    return JSONResponse({
        "success": True,
        "editor": editor,
        "message": "登录成功"
    })


@app.get("/api/editor/profile")
async def get_editor_profile(editor_id: int):
    """获取剪辑师个人资料"""
    editor = get_editor_by_id(editor_id)
    if not editor:
        raise HTTPException(status_code=404, detail="剪辑师不存在")
    
    return JSONResponse({"success": True, "editor": editor})


@app.patch("/api/editor/profile")
async def update_profile(request: Request, editor_id: int):
    """
    更新剪辑师资料
    
    请求体（可选字段）：
    {
        "nickname": "新昵称",
        "avatar_url": "新头像URL",
        "phone": "13800138000",
        "skills": ["短视频", "宣传片"],
        "status": "active"
    }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="请求格式错误")
    
    # 检查剪辑师是否存在
    editor = get_editor_by_id(editor_id)
    if not editor:
        raise HTTPException(status_code=404, detail="剪辑师不存在")
    
    # 更新各字段
    success = update_editor_profile(
        editor_id=editor_id,
        nickname=body.get("nickname"),
        avatar_url=body.get("avatar_url"),
        phone=body.get("phone"),
        skills=body.get("skills"),
        status=body.get("status")
    )
    
    if success:
        updated_editor = get_editor_by_id(editor_id)
        return JSONResponse({
            "success": True,
            "editor": updated_editor,
            "message": "资料更新成功"
        })
    else:
        return JSONResponse({
            "success": False,
            "message": "没有需要更新的内容"
        })


@app.get("/api/orders/available")
async def get_available_order_list():
    """
    获取可接订单列表
    
    返回所有状态为pending（待接单）的订单
    """
    orders = get_available_orders()
    
    return JSONResponse({
        "success": True,
        "count": len(orders),
        "orders": orders
    })


@app.get("/api/orders/{order_id}")
async def get_order_detail(order_id: int):
    """获取订单详情"""
    order = get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return JSONResponse({
        "success": True,
        "order": order
    })


@app.post("/api/orders/{order_id}/accept")
async def accept_order_api(order_id: int, request: Request):
    """
    剪辑师接单
    
    请求体：{"editor_id": 剪辑师ID}
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="请求格式错误")
    
    editor_id = body.get("editor_id")
    if not editor_id:
        raise HTTPException(status_code=400, detail="editor_id不能为空")
    
    # 检查剪辑师是否存在
    editor = get_editor_by_id(editor_id)
    if not editor:
        raise HTTPException(status_code=404, detail="剪辑师不存在")
    
    # 检查剪辑师状态
    if editor["status"] != "active":
        raise HTTPException(status_code=400, detail="当前状态无法接单，请联系管理员")
    
    # 接单
    success = accept_order(order_id, editor_id)
    
    if success:
        return JSONResponse({
            "success": True,
            "message": "接单成功",
            "order": get_order_by_id(order_id)
        })
    else:
        raise HTTPException(status_code=400, detail="接单失败，订单可能已被接走或状态不正确")


@app.post("/api/orders/{order_id}/deliver")
async def deliver_order_api(order_id: int, request: Request):
    """
    剪辑师提交交付
    
    请求体：
    {
        "editor_id": 剪辑师ID,
        "delivery_url": "交付链接",
        "remarks": "备注（可选）"
    }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="请求格式错误")
    
    editor_id = body.get("editor_id")
    delivery_url = body.get("delivery_url", "").strip()
    remarks = body.get("remarks", "")
    
    if not editor_id:
        raise HTTPException(status_code=400, detail="editor_id不能为空")
    if not delivery_url:
        raise HTTPException(status_code=400, detail="delivery_url不能为空")
    
    success = deliver_order(order_id, editor_id, delivery_url, remarks)
    
    if success:
        return JSONResponse({
            "success": True,
            "message": "交付成功",
            "order": get_order_by_id(order_id)
        })
    else:
        raise HTTPException(status_code=400, detail="交付失败，订单可能不是您接的单或状态不正确")


@app.get("/api/editor/my-orders")
async def get_my_orders(editor_id: int):
    """
    获取剪辑师的订单列表
    
    返回该剪辑师的所有订单（按时间倒序）
    """
    editor = get_editor_by_id(editor_id)
    if not editor:
        raise HTTPException(status_code=404, detail="剪辑师不存在")
    
    orders = get_editor_orders(editor_id)
    
    return JSONResponse({
        "success": True,
        "count": len(orders),
        "orders": orders,
        "editor": {
            "id": editor["id"],
            "nickname": editor["nickname"],
            "rating": editor["rating"],
            "completed_orders_count": editor["completed_orders_count"]
        }
    })


# ==================== 辅助接口（保留v2） ====================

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
    """API接口：获取所有客户列表"""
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


# ==================== OpenAI兼容接口（保留v2） ====================

@app.post("/v1/chat/completions")
async def openai_compat(request: Request):
    """兼容OpenAI格式的接口，供xianyu-auto-reply的AI设置调用"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "无效请求"}, status_code=400)

    messages = body.get("messages", [])
    if not messages:
        return JSONResponse({"error": "消息为空"}, status_code=400)

    user_message = ""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            user_message = msg.get("content", "")
            break

    if not user_message:
        user_message = messages[-1].get("content", "")

    user_message = re.sub(r'^\[?\d{4}[-:]\d{2}[-:]\d{2}\s*\d{2}:\d{2}:\d{2}\]?\s*(客户|assistant|user)[：:]\s*', '', user_message)
    user_message = user_message.strip()

    customer_id = "unknown"
    nickname = ""
    for msg in messages:
        content = msg.get("content", "")
        if msg.get("role") == "system":
            try:
                import json as _json
                extra = _json.loads(content)
                if "user_id" in extra:
                    customer_id = str(extra.get("user_id", "unknown"))
                    nickname = extra.get("nickname", "")
            except:
                pass
            uid_match = re.search(r'send_user_id[：:=]\s*(\S+)', content)
            if uid_match and customer_id == "unknown":
                customer_id = uid_match.group(1).strip()
            name_match = re.search(r'send_user_name[：:=]\s*(.+)', content)
            if name_match and not nickname:
                nickname = name_match.group(1).strip()

    print(f"\n{'='*50}")
    print(f"[OpenAI兼容] 客户={customer_id}, 内容={user_message}")

    get_or_create_customer(customer_id, nickname)
    save_message(customer_id, "user", user_message)

    ai_response = await call_coze_workflow(user_message, customer_id, nickname)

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

    save_message(customer_id, "assistant", reply_text)

    # v3新增：处理状态变更和订单创建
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
            
            # ========== v3新增：自动创建订单 ==========
            reference_videos = merged.get("reference_video", "") or ""
            order_id = create_order_from_customer(customer_id, merged, reference_videos)
            notify_new_order(order_id, customer_id, merged, nickname)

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


# ==================== 后台管理页面（增强v2） ====================

@app.get("/admin", response_class=HTMLResponse)
async def admin_page():
    """后台首页 - 客户列表和订单概览"""
    customers = get_all_customers()
    orders = get_all_orders()
    
    status_label = {
        "consulting": "🟡 咨询中",
        "collecting": "🔵 收集需求中",
        "confirming": "🟣 待客户确认",
        "confirmed": "🟢 已确认待报价",
        "completed": "✅ 已完成",
    }
    
    # 订单状态标签
    order_status_label = {
        "pending": "⏳ 待接单",
        "accepted": "🔧 制作中",
        "producing": "🔧 制作中",
        "delivered": "📦 已交付",
        "completed": "✅ 已完成",
        "cancelled": "❌ 已取消",
    }
    
    # 统计数据
    total_customers = len(customers)
    pending_quote = len([c for c in customers if c["status"] == "confirmed"])
    in_progress = len([c for c in customers if c["status"] in ("consulting", "collecting", "confirming")])
    
    # 订单统计
    total_orders = len(orders)
    pending_orders = len([o for o in orders if o["status"] == "pending"])
    active_orders = len([o for o in orders if o["status"] in ("accepted", "producing")])
    
    # 客户列表HTML
    rows_html = ""
    for c in customers:
        label = status_label.get(c["status"], c["status"])
        nickname_display = c["nickname"] or "-"
        info = c["collected_info"]
        info_preview = ""
        if info.get("duration"):
            info_preview += f"时长:{info['duration']} "
        if info.get("reference_video"):
            ref_links = [l.strip() for l in info["reference_video"].split("\n") if l.strip()]
            url_count = len([l for l in ref_links if l.startswith("http")])
            info_preview += f"📎{url_count}个链接 " if url_count > 1 else "📎有参考 "
        if info.get("urgent"):
            info_preview += "⚡加急"
        
        rows_html += f"""
        <tr>
            <td>{c['customer_id'][:16]}...</td>
            <td>{nickname_display}</td>
            <td>{label}</td>
            <td style="font-size:12px;color:#888">{info_preview}</td>
            <td>{c['updated_at']}</td>
            <td><a href="/admin/customer/{c['customer_id']}">📋 详情</a></td>
        </tr>"""

    # 订单列表HTML
    orders_html = ""
    for o in orders[:20]:  # 只显示最近20个
        order_status = order_status_label.get(o["status"], o["status"])
        editor_name = o["editor_nickname"] or "未分配"
        deadline = o["deadline"] or "-"
        
        orders_html += f"""
        <tr>
            <td>#{o['id']}</td>
            <td>{o['customer_id'][:12]}...</td>
            <td>{order_status}</td>
            <td>{editor_name}</td>
            <td>{deadline}</td>
            <td>{o['created_at'][:10]}</td>
            <td>
                <a href="/admin/order/{o['id']}">📋 详情</a>
                {" | <a href='/admin/complete-order/" + str(o['id']) + "'>✅ 完成</a>" if o['status'] == 'delivered' else ""}
            </td>
        </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>闲鱼客服后台 v3.0</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 1100px; margin: 0 auto; padding: 30px 20px; }}
            h1 {{ font-size: 24px; margin-bottom: 20px; }}
            h2 {{ font-size: 18px; margin: 24px 0 12px; color: #333; }}
            .nav {{ margin-bottom: 20px; }}
            .nav a {{ color: #4a90d9; text-decoration: none; margin-right: 16px; font-size: 14px; }}
            .nav a:hover {{ text-decoration: underline; }}
            .stats {{ display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
            .stat-card {{ background: #fff; padding: 16px 24px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); min-width: 120px; }}
            .stat-card .num {{ font-size: 28px; font-weight: 700; color: #4a90d9; }}
            .stat-card .num.orange {{ color: #e67e22; }}
            .stat-card .num.green {{ color: #27ae60; }}
            .stat-card .label {{ font-size: 13px; color: #999; margin-top: 4px; }}
            .table-wrap {{ background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: hidden; margin-bottom: 24px; }}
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
        <h1>📋 闲鱼客服后台 v3.0 <a class="refresh" href="/admin">🔄 刷新</a></h1>
        
        <div class="nav">
            <a href="/admin">🏠 概览</a>
            <a href="/admin/customers">👥 客户列表</a>
            <a href="/admin/orders">📦 订单列表</a>
            <a href="/admin/editors">✂️ 剪辑师</a>
        </div>
        
        <div class="stats">
            <div class="stat-card"><div class="num">{total_customers}</div><div class="label">总客户</div></div>
            <div class="stat-card"><div class="num orange">{pending_quote}</div><div class="label">待报价</div></div>
            <div class="stat-card"><div class="num">{in_progress}</div><div class="label">咨询中</div></div>
            <div class="stat-card"><div class="num">{total_orders}</div><div class="label">总订单</div></div>
            <div class="stat-card"><div class="num orange">{pending_orders}</div><div class="label">待接单</div></div>
            <div class="stat-card"><div class="num green">{active_orders}</div><div class="label">制作中</div></div>
        </div>
        
        <h2>📋 最近订单</h2>
        <div class="table-wrap">
            <table>
                <tr><th>订单号</th><th>客户</th><th>状态</th><th>剪辑师</th><th>截止时间</th><th>创建日期</th><th>操作</th></tr>
                {orders_html or '<tr><td colspan="7" class="empty">暂无订单</td></tr>'}
            </table>
        </div>
        
        <h2>👥 最近客户</h2>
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


@app.get("/admin/customers", response_class=HTMLResponse)
async def admin_customers():
    """客户列表页"""
    customers = get_all_customers()
    
    status_label = {
        "consulting": "🟡 咨询中",
        "collecting": "🔵 收集需求中",
        "confirming": "🟣 待客户确认",
        "confirmed": "🟢 已确认待报价",
        "completed": "✅ 已完成",
    }
    
    rows_html = ""
    for c in customers:
        label = status_label.get(c["status"], c["status"])
        nickname_display = c["nickname"] or "-"
        info = c["collected_info"]
        info_preview = ""
        if info.get("duration"):
            info_preview += f"时长:{info['duration']} "
        if info.get("urgent"):
            info_preview += "⚡加急"
        
        rows_html += f"""
        <tr>
            <td>{c['customer_id'][:20]}...</td>
            <td>{nickname_display}</td>
            <td>{label}</td>
            <td style="font-size:12px;color:#888">{info_preview}</td>
            <td>{c['created_at']}</td>
            <td>{c['updated_at']}</td>
            <td><a href="/admin/customer/{c['customer_id']}">📋 详情</a></td>
        </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>客户列表 - 后台管理</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 1100px; margin: 0 auto; padding: 30px 20px; }}
            h1 {{ font-size: 24px; margin-bottom: 20px; }}
            .nav {{ margin-bottom: 20px; }}
            .nav a {{ color: #4a90d9; text-decoration: none; margin-right: 16px; font-size: 14px; }}
            .table-wrap {{ background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: hidden; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th {{ background: #fafbfc; padding: 12px 14px; text-align: left; font-size: 13px; color: #888; border-bottom: 1px solid #eee; }}
            td {{ padding: 12px 14px; border-bottom: 1px solid #f0f0f0; font-size: 14px; }}
            tr:hover {{ background: #fafbfc; }}
            a {{ color: #4a90d9; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .empty {{ text-align: center; padding: 40px; color: #ccc; font-size: 14px; }}
        </style>
    </head>
    <body>
    <div class="container">
        <h1>👥 客户列表 <a class="refresh" href="/admin/customers" style="font-size:14px">🔄 刷新</a></h1>
        
        <div class="nav">
            <a href="/admin">🏠 概览</a>
            <a href="/admin/customers">👥 客户列表</a>
            <a href="/admin/orders">📦 订单列表</a>
            <a href="/admin/editors">✂️ 剪辑师</a>
        </div>
        
        <div class="table-wrap">
            <table>
                <tr><th>客户ID</th><th>昵称</th><th>状态</th><th>需求摘要</th><th>创建时间</th><th>最后更新</th><th>操作</th></tr>
                {rows_html or '<tr><td colspan="7" class="empty">暂无客户数据</td></tr>'}
            </table>
        </div>
    </div>
    </body>
    </html>
    """


@app.get("/admin/orders", response_class=HTMLResponse)
async def admin_orders():
    """订单列表页"""
    orders = get_all_orders()
    
    order_status_label = {
        "pending": "⏳ 待接单",
        "accepted": "🔧 制作中",
        "producing": "🔧 制作中",
        "delivered": "📦 已交付",
        "completed": "✅ 已完成",
        "cancelled": "❌ 已取消",
    }
    
    rows_html = ""
    for o in orders:
        order_status = order_status_label.get(o["status"], o["status"])
        editor_name = o["editor_nickname"] or "<span style='color:#e67e22'>待分配</span>"
        deadline = o["deadline"] or "-"
        info = o["collected_info"]
        duration = info.get("duration", "-") if info else "-"
        
        rows_html += f"""
        <tr>
            <td>#{o['id']}</td>
            <td>{o['customer_id'][:16]}...</td>
            <td>{o['customer_nickname'] or '-'}</td>
            <td>{order_status}</td>
            <td>{editor_name}</td>
            <td>{duration}</td>
            <td>{deadline}</td>
            <td>{o['price'] or '-'}</td>
            <td>{o['created_at'][:16]}</td>
            <td>
                <a href="/admin/order/{o['id']}">📋 详情</a>
                {" | <a href='/admin/complete-order/" + str(o['id']) + "' style='color:#27ae60'>✅ 完成</a>" if o['status'] == 'delivered' else ""}
                {" | <a href='/admin/cancel-order/" + str(o['id']) + "' style='color:#e74c3c'>❌ 取消</a>" if o['status'] in ('pending', 'accepted') else ""}
            </td>
        </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>订单列表 - 后台管理</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 1200px; margin: 0 auto; padding: 30px 20px; }}
            h1 {{ font-size: 24px; margin-bottom: 20px; }}
            .nav {{ margin-bottom: 20px; }}
            .nav a {{ color: #4a90d9; text-decoration: none; margin-right: 16px; font-size: 14px; }}
            .table-wrap {{ background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: auto; }}
            table {{ width: 100%; border-collapse: collapse; min-width: 900px; }}
            th {{ background: #fafbfc; padding: 12px 14px; text-align: left; font-size: 13px; color: #888; border-bottom: 1px solid #eee; white-space: nowrap; }}
            td {{ padding: 12px 14px; border-bottom: 1px solid #f0f0f0; font-size: 14px; }}
            tr:hover {{ background: #fafbfc; }}
            a {{ color: #4a90d9; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .empty {{ text-align: center; padding: 40px; color: #ccc; font-size: 14px; }}
        </style>
    </head>
    <body>
    <div class="container">
        <h1>📦 订单列表 <a href="/admin/orders" style="font-size:14px">🔄 刷新</a></h1>
        
        <div class="nav">
            <a href="/admin">🏠 概览</a>
            <a href="/admin/customers">👥 客户列表</a>
            <a href="/admin/orders">📦 订单列表</a>
            <a href="/admin/editors">✂️ 剪辑师</a>
        </div>
        
        <div class="table-wrap">
            <table>
                <tr><th>订单号</th><th>客户ID</th><th>昵称</th><th>状态</th><th>剪辑师</th><th>时长</th><th>截止时间</th><th>报价</th><th>创建时间</th><th>操作</th></tr>
                {rows_html or '<tr><td colspan="10" class="empty">暂无订单</td></tr>'}
            </table>
        </div>
    </div>
    </body>
    </html>
    """


@app.get("/admin/order/{order_id}", response_class=HTMLResponse)
async def admin_order_detail(order_id: int):
    """订单详情页"""
    order = get_order_by_id(order_id)
    if not order:
        return HTMLResponse("<h1>订单不存在</h1><a href='/admin/orders'>返回订单列表</a>")
    
    order_status_label = {
        "pending": "⏳ 待接单",
        "accepted": "🔧 制作中",
        "producing": "🔧 制作中",
        "delivered": "📦 已交付",
        "completed": "✅ 已完成",
        "cancelled": "❌ 已取消",
    }
    order_status = order_status_label.get(order["status"], order["status"])
    
    info = order["collected_info"]
    labels = {
        "duration": "🎬 成片时长",
        "reference_video": "🎥 参考素材",
        "bgm": "🎵 BGM",
        "subtitle": "📝 字幕",
        "color_grading": "🎨 画面调色",
        "delivery_time": "⏰ 交付时间",
        "urgent": "⚡ 加急",
    }
    info_html = ""
    for key, label in labels.items():
        val = info.get(key, "") if info else ""
        if key == "urgent":
            val = "是" if val else "否"
        if val:
            info_html += f'<div class="info-item"><span class="info-label">{label}</span><span class="info-value">{val}</span></div>'
    if not info_html:
        info_html = '<div style="color:#999">暂无详细信息</div>'
    
    # 参考视频链接
    ref_videos_html = ""
    if order["reference_videos"]:
        links = [l.strip() for l in order["reference_videos"].split("\n") if l.strip()]
        for link in links:
            if link.startswith("http"):
                ref_videos_html += f'<a href="{link}" target="_blank" class="ref-link">📎 {link[:60]}{"..." if len(link)>60 else ""}</a><br>'
            else:
                ref_videos_html += f'<span class="ref-extra">🔑 {link}</span><br>'
    else:
        ref_videos_html = '<div style="color:#999">暂无参考视频</div>'
    
    # 时间线
    timeline = f"""
        <li><strong>创建时间</strong>：{order['created_at']}</li>
    """
    if order["accepted_at"]:
        timeline += f'<li><strong>接单时间</strong>：{order["accepted_at"]}</li>'
    if order["delivered_at"]:
        timeline += f'<li><strong>交付时间</strong>：{order["delivered_at"]}</li>'
    if order["completed_at"]:
        timeline += f'<li><strong>完成时间</strong>：{order["completed_at"]}</li>'
    if order["cancelled_at"]:
        timeline += f'<li><strong>取消时间</strong>：{order["cancelled_at"]}</li>'
    
    # 交付链接
    delivery_html = ""
    if order["delivery_url"]:
        delivery_html = f'<div class="info-item"><span class="info-label">📦 交付链接</span><a href="{order["delivery_url"]}" target="_blank" class="info-value" style="color:#27ae60">{order["delivery_url"][:60]}...</a></div>'
    if order["remarks"]:
        delivery_html += f'<div class="info-item"><span class="info-label">📝 备注</span><span class="info-value">{order["remarks"]}</span></div>'
    
    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>订单 #{order_id} - 后台管理</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 800px; margin: 0 auto; padding: 30px 20px; }}
            .back {{ margin-bottom: 16px; }}
            .back a {{ color: #4a90d9; text-decoration: none; font-size: 14px; }}
            h1 {{ font-size: 22px; margin-bottom: 8px; }}
            .meta {{ font-size: 13px; color: #888; margin-bottom: 20px; }}
            .info-box {{ background: #fff; padding: 18px 22px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 24px; }}
            .info-box h3 {{ font-size: 16px; color: #4a90d9; margin-bottom: 12px; }}
            .info-item {{ display: flex; margin: 8px 0; font-size: 14px; }}
            .info-label {{ min-width: 100px; color: #666; }}
            .info-value {{ color: #333; font-weight: 500; }}
            .ref-link {{ color: #4a90d9; text-decoration: none; font-size: 13px; word-break: break-all; }}
            .ref-extra {{ color: #e67e22; font-size: 13px; }}
            ul {{ padding-left: 20px; font-size: 14px; }}
            li {{ margin: 6px 0; }}
            .actions {{ margin-top: 20px; }}
            .actions a {{ display: inline-block; padding: 8px 16px; background: #4a90d9; color: #fff; text-decoration: none; border-radius: 6px; margin-right: 10px; font-size: 14px; }}
            .actions a.green {{ background: #27ae60; }}
            .actions a.red {{ background: #e74c3c; }}
        </style>
    </head>
    <body>
    <div class="container">
        <div class="back"><a href="/admin/orders">← 返回订单列表</a></div>
        <h1>📦 订单详情 #{order_id}</h1>
        <div class="meta">
            状态：{order_status} &nbsp;|&nbsp;
            剪辑师：{order["editor_nickname"] or "待分配"} &nbsp;|&nbsp;
            报价：{order["price"] or "-"}元
        </div>
        
        <div class="info-box">
            <h3>📋 需求详情</h3>
            {info_html}
            <div class="info-item"><span class="info-label">🎥 参考视频</span><div>{ref_videos_html}</div></div>
        </div>
        
        {f'<div class="info-box"><h3>📦 交付信息</h3>{delivery_html}</div>' if delivery_html else ''}
        
        <div class="info-box">
            <h3>⏰ 时间线</h3>
            <ul>{timeline}</ul>
        </div>
        
        <div class="actions">
            {"<a href='/admin/complete-order/" + str(order_id) + "' class='green'>✅ 确认完成</a>" if order['status'] == 'delivered' else ""}
            {"<a href='/admin/cancel-order/" + str(order_id) + "' class='red'>❌ 取消订单</a>" if order['status'] in ('pending', 'accepted') else ""}
        </div>
    </div>
    </body>
    </html>
    """


@app.get("/admin/complete-order/{order_id}")
async def admin_complete_order(order_id: int):
    """管理员确认订单完成"""
    success = complete_order(order_id)
    if success:
        return HTMLResponse(f"""
            <html><body>
            <h2>✅ 订单 #{order_id} 已标记为完成</h2>
            <p><a href="/admin/order/{order_id}">返回订单详情</a></p>
            <p><a href="/admin/orders">返回订单列表</a></p>
            <script>setTimeout(() => location.href='/admin/orders', 1500)</script>
            </body></html>
        """)
    else:
        return HTMLResponse(f"""
            <html><body>
            <h2>❌ 操作失败</h2>
            <p>订单状态不正确，只能确认已交付的订单</p>
            <p><a href="/admin/order/{order_id}">返回订单详情</a></p>
            </body></html>
        """, status_code=400)


@app.get("/admin/cancel-order/{order_id}")
async def admin_cancel_order(order_id: int, reason: str = ""):
    """管理员取消订单"""
    success = cancel_order(order_id, reason)
    if success:
        return HTMLResponse(f"""
            <html><body>
            <h2>✅ 订单 #{order_id} 已取消</h2>
            <p><a href="/admin/orders">返回订单列表</a></p>
            <script>setTimeout(() => location.href='/admin/orders', 1500)</script>
            </body></html>
        """)
    else:
        return HTMLResponse(f"""
            <html><body>
            <h2>❌ 操作失败</h2>
            <p>订单状态不正确，只能取消待接单或已接单的订单</p>
            <p><a href="/admin/order/{order_id}">返回订单详情</a></p>
            </body></html>
        """, status_code=400)


@app.get("/admin/editors", response_class=HTMLResponse)
async def admin_editors():
    """剪辑师列表页"""
    editors = get_all_editors()
    
    rows_html = ""
    for e in editors:
        status_label = '<span style="color:#27ae60">✅ 正常</span>' if e["status"] == "active" else '<span style="color:#e74c3c">⛔ 暂停</span>'
        skills_str = ", ".join(e["skills"]) if e["skills"] else "-"
        
        rows_html += f"""
        <tr>
            <td>#{e['id']}</td>
            <td>{e['nickname'] or '-'}</td>
            <td>{e['wx_openid'][:16]}...</td>
            <td>{e['phone'] or '-'}</td>
            <td style="font-size:12px">{skills_str}</td>
            <td>{e['rating']}</td>
            <td>{e['completed_orders_count']}</td>
            <td>{status_label}</td>
            <td>{e['created_at'][:10]}</td>
        </tr>"""

    return f"""
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>剪辑师管理 - 后台</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: -apple-system, "PingFang SC", sans-serif; background: #f5f6fa; color: #333; }}
            .container {{ max-width: 1100px; margin: 0 auto; padding: 30px 20px; }}
            h1 {{ font-size: 24px; margin-bottom: 20px; }}
            .nav {{ margin-bottom: 20px; }}
            .nav a {{ color: #4a90d9; text-decoration: none; margin-right: 16px; font-size: 14px; }}
            .table-wrap {{ background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: auto; }}
            table {{ width: 100%; border-collapse: collapse; min-width: 800px; }}
            th {{ background: #fafbfc; padding: 12px 14px; text-align: left; font-size: 13px; color: #888; border-bottom: 1px solid #eee; }}
            td {{ padding: 12px 14px; border-bottom: 1px solid #f0f0f0; font-size: 14px; }}
            tr:hover {{ background: #fafbfc; }}
            .empty {{ text-align: center; padding: 40px; color: #ccc; font-size: 14px; }}
        </style>
    </head>
    <body>
    <div class="container">
        <h1>✂️ 剪辑师管理</h1>
        
        <div class="nav">
            <a href="/admin">🏠 概览</a>
            <a href="/admin/customers">👥 客户列表</a>
            <a href="/admin/orders">📦 订单列表</a>
            <a href="/admin/editors">✂️ 剪辑师</a>
        </div>
        
        <div class="table-wrap">
            <table>
                <tr><th>ID</th><th>昵称</th><th>微信OpenID</th><th>电话</th><th>技能</th><th>评分</th><th>完成订单</th><th>状态</th><th>注册时间</th></tr>
                {rows_html or '<tr><td colspan="9" class="empty">暂无剪辑师</td></tr>'}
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
            if key == "reference_video":
                links = [l.strip() for l in val.split("\n") if l.strip()]
                link_items = []
                for i, link in enumerate(links):
                    if link.startswith("http"):
                        link_items.append(f'<a href="{link}" target="_blank" class="ref-link">📎 链接{i+1}：{link[:60]}{"..." if len(link)>60 else ""}</a>')
                    else:
                        link_items.append(f'<span class="ref-extra">🔑 {link}</span>')
                val_html = "<br>".join(link_items)
                info_html += f'<div class="info-item"><span class="info-label">{label}</span><div class="info-value links-area">{val_html}</div></div>'
            else:
                info_html += f'<div class="info-item"><span class="info-label">{label}</span><span class="info-value">{val}</span></div>'
    if not info_html:
        info_html = '<div style="color:#999">暂未收集到需求信息</div>'

    chat_html = ""
    for msg in history:
        role_class = "user" if msg["role"] == "user" else "bot"
        role_label = "👤 客户" if msg["role"] == "user" else "🤖 客服"
        content = msg["content"]
        content = re.sub(r'(https?://\S+)', r'<a href="\1" target="_blank">\1</a>', content)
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
            h1 {{ font-size: 22px; margin-bottom: 8px; }}
            .meta {{ font-size: 13px; color: #888; margin-bottom: 20px; }}
            .info-box {{ background: #fff; padding: 18px 22px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 24px; }}
            .info-box h3 {{ font-size: 16px; color: #4a90d9; margin-bottom: 12px; }}
            .info-item {{ display: flex; margin: 8px 0; font-size: 14px; }}
            .info-label {{ min-width: 110px; color: #666; }}
            .info-value {{ color: #333; font-weight: 500; }}
            .links-area {{ display: flex; flex-direction: column; gap: 6px; }}
            .ref-link {{ color: #4a90d9; text-decoration: none; font-size: 13px; word-break: break-all; }}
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


# ==================== 启动 ====================

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("闲鱼AI客服桥接服务器 v3.0 启动中...")
    print("=" * 60)
    print(f"数据库路径：{DB_PATH}")
    print(f"工作流ID：{WORKFLOW_ID}")
    print(f"Server酱：{'已配置' if SERVERCHAN_KEY != '你的Server酱SendKey' else '未配置'}")
    print("-" * 60)
    print("服务地址：http://localhost:9090")
    print("  - 后台管理：http://localhost:9090/admin")
    print("  - 客户列表：http://localhost:9090/admin/customers")
    print("  - 订单列表：http://localhost:9090/admin/orders")
    print("  - 剪辑师管理：http://localhost:9090/admin/editors")
    print("-" * 60)
    print("小程序API：")
    print("  - POST /api/editor/login")
    print("  - GET  /api/orders/available")
    print("  - GET  /api/orders/{id}")
    print("  - POST /api/orders/{id}/accept")
    print("  - POST /api/orders/{id}/deliver")
    print("  - GET  /api/editor/my-orders")
    print("  - PATCH /api/editor/profile")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=9090)
