"""
闲鱼AI客服 - 扣子工作流桥接服务器
用于将闲鱼自动回复系统的请求转发到扣子AI工作流
"""

import os
import json
import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

import requests
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# ============== 配置 ==============
COZE_API_TOKEN = os.getenv("COZE_API_TOKEN", "").strip()
WORKFLOW_ID = os.getenv("WORKFLOW_ID", "").strip()
COZE_API_URL = "https://api.coze.cn/v1/workflow/run"
PORT = 9090

# 价格相关关键词
PRICE_KEYWORDS = ["价格", "便宜", "报价", "多少钱", "能少", "砍价", "优惠", "打折", "降价", "最低"]

# 对话记录目录
CHAT_LOGS_DIR = Path("chat_logs")

# ============== 数据模型 ==============

class XianyuMessage(BaseModel):
    """闲鱼消息请求模型"""
    msg_time: str
    send_user_id: str
    send_user_name: str
    item_id: str
    send_message: str
    chat_id: str


class CozeBridge:
    """扣子工作流桥接器"""
    
    def __init__(self):
        self.api_token = COZE_API_TOKEN
        self.workflow_id = WORKFLOW_ID
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
    
    def check_price_keywords(self, message: str) -> bool:
        """检查消息是否包含价格相关关键词"""
        message_lower = message.lower()
        for keyword in PRICE_KEYWORDS:
            if keyword in message_lower or keyword in message:
                return True
        return False
    
    def call_coze_workflow(self, user_message: str) -> Optional[str]:
        """
        调用扣子工作流API
        最多重试1次，超时30秒
        """
        payload = {
            "workflow_id": self.workflow_id,
            "parameters": {
                "user_message": user_message
            }
        }
        
        # 第一次尝试
        response = self._make_request(payload)
        if response:
            return response
        
        # 失败则重试一次
        print("🔄 首次请求失败，准备重试...")
        response = self._make_request(payload)
        return response
    
    def _make_request(self, payload: dict) -> Optional[str]:
        """发送请求到扣子API"""
        try:
            response = requests.post(
                COZE_API_URL,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"❌ API返回错误状态码: {response.status_code}")
                print(f"   错误内容: {response.text}")
                return None
            
            result = response.json()
            
            # 调试：打印API返回结果
            print(f"📋 扣子API返回: code={result.get('code')}, msg={result.get('msg')}")
            data_raw = result.get("data")
            if isinstance(data_raw, str):
                print(f"   data类型: 字符串, 长度={len(data_raw)}, 前100字={data_raw[:100]}")
            elif isinstance(data_raw, dict):
                print(f"   data类型: 字典, keys={list(data_raw.keys())}")
            else:
                print(f"   data类型: {type(data_raw)}, 值={str(data_raw)[:100]}")
            
            # 检查API返回码
            if result.get("code") != 0:
                print(f"❌ 扣子API错误: code={result.get('code')}, msg={result.get('msg')}")
                return None
            
            # 提取AI回复内容
            # 注意：扣子工作流API的data字段可能是JSON字符串，不是字典！
            ai_reply = self._extract_reply(result.get("data"))
            
            if not ai_reply:
                print("⚠️ 扣子工作流返回了空回复")
                print(f"   原始data: {result.get('data')}")
                return None
            
            return ai_reply
            
        except requests.exceptions.Timeout:
            print("❌ 请求超时（30秒）")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ 网络请求错误: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"❌ JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"❌ 未知错误: {e}")
            return None
    
    def _extract_reply(self, data) -> str:
        """
        从扣子工作流返回的data中提取AI回复
        data可能是字符串(JSON序列化)或字典，需要兼容处理
        """
        if data is None:
            return ""
        
        # 如果data是字符串，尝试JSON解析
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except json.JSONDecodeError:
                # 不是JSON格式，直接作为回复内容
                return data.strip()
        
        # 如果data是字典，尝试提取回复
        if isinstance(data, dict):
            # 尝试多种可能的输出键名
            output = data.get("Output") or data.get("output") or data.get("text") or ""
            if output:
                # output可能又是一个JSON字符串（嵌套）
                if isinstance(output, str):
                    try:
                        output_parsed = json.loads(output)
                        if isinstance(output_parsed, dict):
                            # 嵌套JSON，尝试提取data/content/text字段
                            ai_reply = (output_parsed.get("data") or 
                                       output_parsed.get("content") or 
                                       output_parsed.get("text") or 
                                       str(output_parsed))
                        else:
                            ai_reply = str(output_parsed)
                    except json.JSONDecodeError:
                        ai_reply = output
                else:
                    ai_reply = str(output)
                return ai_reply.strip()
            else:
                # 没有找到已知键名，把整个dict转字符串
                return str(data).strip()
        
        # 其他类型直接转字符串
        return str(data).strip()
    
    def save_chat_log(self, log_entry: Dict[str, Any]) -> bool:
        """保存对话记录到文件"""
        try:
            today = datetime.date.today()
            log_file = CHAT_LOGS_DIR / f"{today.isoformat()}.json"
            
            # 确保目录存在
            CHAT_LOGS_DIR.mkdir(parents=True, exist_ok=True)
            
            # 读取现有记录
            logs = []
            if log_file.exists():
                try:
                    with open(log_file, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                        if content:
                            logs = json.loads(content)
                            if not isinstance(logs, list):
                                logs = []
                except (json.JSONDecodeError, IOError) as e:
                    print(f"⚠️ 读取历史记录失败，将创建新文件: {e}")
                    logs = []
            
            # 添加新记录
            logs.append(log_entry)
            
            # 写入文件
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"❌ 保存对话记录失败: {e}")
            return False


# ============== FastAPI 应用 ==============

app = FastAPI(
    title="闲鱼AI客服桥接服务器",
    description="将闲鱼自动回复请求转发到扣子AI工作流",
    version="1.1.0"
)

# 创建桥接器实例
bridge = CozeBridge()


def validate_config() -> bool:
    """验证配置是否完整"""
    errors = []
    
    if not COZE_API_TOKEN:
        errors.append("❌ COZE_API_TOKEN 未设置！")
    elif "在这里填入你的扣子" in COZE_API_TOKEN:
        errors.append("❌ COZE_API_TOKEN 尚未配置，请编辑 .env 文件填入你的API Token！")
    
    if not WORKFLOW_ID:
        errors.append("❌ WORKFLOW_ID 未设置！")
    
    if errors:
        print("\n" + "=" * 50)
        print("🚨 配置验证失败！")
        print("=" * 50)
        for error in errors:
            print(error)
        print("=" * 50)
        print("\n请检查 .env 文件配置后重新启动程序。\n")
        return False
    
    return True


@app.on_event("startup")
async def startup_event():
    """应用启动时的检查"""
    if not validate_config():
        print("⚠️ 配置不完整，服务器将无法正常处理请求！")
    else:
        print("✅ 配置验证通过")


@app.get("/health")
async def health_check():
    """健康检查接口"""
    config_ok = bool(COZE_API_TOKEN and WORKFLOW_ID and "在这里" not in COZE_API_TOKEN)
    return {
        "status": "healthy" if config_ok else "config_incomplete",
        "message": "桥接服务器运行正常" if config_ok else "配置不完整，请检查.env文件",
        "timestamp": datetime.datetime.now().isoformat()
    }


@app.post("/xianyu/reply")
async def handle_xianyu_message(message: XianyuMessage):
    """
    处理闲鱼自动回复请求
    
    接收闲鱼的消息，转发给扣子AI工作流，返回AI回复
    """
    print(f"\n📩 收到消息")
    print(f"   👤 用户: {message.send_user_name}")
    print(f"   💬 内容: {message.send_message[:50]}{'...' if len(message.send_message) > 50 else ''}")
    print(f"   🆔 会话: {message.chat_id}")
    
    # 检查是否是价格相关问题
    is_price_related = bridge.check_price_keywords(message.send_message)
    if is_price_related:
        print("🔔 💰 检测到价格相关问题，需要人工报价")
    
    # 调用扣子工作流
    ai_reply = bridge.call_coze_workflow(message.send_message)
    
    if not ai_reply:
        # API调用失败
        print("❌ 未能获取AI回复，返回默认消息")
        ai_reply = "抱歉，我现在比较忙，请稍后再联系我~"
    
    # 如果是价格相关问题，追加提醒
    need_price_alert = False
    if is_price_related:
        ai_reply += "\n\n【⚠️ 需人工报价】"
        need_price_alert = True
        print("🔔 ✨ 已追加价格提醒标识")
    
    # 打印AI回复
    if need_price_alert:
        print(f"🔔 🤖 AI回复: {ai_reply[:80]}{'...' if len(ai_reply) > 80 else ''}")
    else:
        print(f"✅ 🤖 AI回复: {ai_reply[:80]}{'...' if len(ai_reply) > 80 else ''}")
    
    # 保存对话记录
    log_entry = {
        "time": datetime.datetime.now().isoformat(),
        "chat_id": message.chat_id,
        "user_name": message.send_user_name,
        "user_id": message.send_user_id,
        "item_id": message.item_id,
        "user_message": message.send_message,
        "ai_reply": ai_reply,
        "need_price_alert": need_price_alert
    }
    bridge.save_chat_log(log_entry)
    
    return JSONResponse(content={
        "code": 200,
        "data": {
            "send_msg": ai_reply
        }
    })


@app.get("/chat-summary/{date}")
async def get_chat_summary(date: str):
    """
    查询某天对话摘要
    
    date格式: YYYY-MM-DD，例如 2026-04-30
    """
    # 验证日期格式
    try:
        query_date = datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="日期格式错误，请使用 YYYY-MM-DD 格式，例如 2026-04-30"
        )
    
    log_file = CHAT_LOGS_DIR / f"{date}.json"
    
    if not log_file.exists():
        return {
            "date": date,
            "total_chats": 0,
            "price_related_chats": 0,
            "chats": [],
            "message": f"没有找到 {date} 的对话记录"
        }
    
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                logs = []
            else:
                logs = json.loads(content)
                if not isinstance(logs, list):
                    logs = []
    except (json.JSONDecodeError, IOError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"读取对话记录失败: {str(e)}"
        )
    
    # 统计
    total_chats = len(logs)
    price_related_chats = sum(1 for log in logs if log.get("need_price_alert", False))
    
    # 获取唯一用户数
    unique_users = set(log.get("user_name", "") for log in logs)
    
    return {
        "date": date,
        "total_chats": total_chats,
        "price_related_chats": price_related_chats,
        "unique_users": len(unique_users),
        "chats": logs
    }


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "闲鱼AI客服桥接服务器",
        "version": "1.1.0",
        "endpoints": {
            "health": "/health",
            "xianyu_reply": "/xianyu/reply (POST)",
            "chat_summary": "/chat-summary/{date} (GET)"
        }
    }


# ============== 启动服务器 ==============

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🚀 闲鱼AI客服 - 扣子工作流桥接服务器")
    print("=" * 50)
    
    # 验证配置
    if not validate_config():
        print("\n⚠️ 请先配置 .env 文件后再启动服务器！\n")
        exit(1)
    
    print(f"\n📋 配置信息:")
    print(f"   • 工作流ID: {WORKFLOW_ID}")
    print(f"   • API地址: {COZE_API_URL}")
    print(f"   • 服务端口: {PORT}")
    print(f"   • 日志目录: {CHAT_LOGS_DIR.absolute()}")
    
    print(f"\n🌐 访问地址:")
    print(f"   • 健康检查: http://127.0.0.1:{PORT}/health")
    print(f"   • 服务首页: http://127.0.0.1:{PORT}/")
    
    print("\n" + "=" * 50)
    print("✅ 桥接服务器启动成功！")
    print("=" * 50 + "\n")
    
    # 启动服务器
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=PORT,
        log_level="info"
    )
