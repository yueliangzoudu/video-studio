"""
视频剪辑店铺客服 - 扣子工作流桥接服务器
用于将闲鱼客户咨询智能回复，支持本地知识库快速回复 + 扣子工作流兜底
"""

import os
import json
import random
import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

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
PORT = 9091

# 微信联系方式
WECHAT_ID = "zzzkkk540"
WECHAT_NAME = "点一点视频制作"

# 对话记录目录
CHAT_LOGS_DIR = Path("chat_logs")


# ============== 本地知识库 ==============

class LocalKnowledgeBase:
    """
    本地Q&A知识库
    规则：
    - 回复尽量简洁，一般不超过10个字
    - 每种问题3-4种随机回复，等概率选择
    - human_handling=True 的问题直接引导加微信
    """
    
    def __init__(self):
        self.knowledge_base = {
            # === 问候类 ===
            "greeting": {
                "keywords": ["你好", "在吗", "哈喽", "hi", "hello", "嗨", "嘿", "您好", "在不在", "你好呀", "你好啊", "在么"],
                "replies": ["你好", "在的", "是需要视频剪辑吗？", "你好呀"]
            },
            # === 服务范围 ===
            "service_scope": {
                "keywords": ["做什么", "能做什么", "有哪些服务", "做哪种视频", "剪什么视频", "业务", "服务范围", "可以剪", "能剪什么", "服务内容"],
                "replies": ["各类视频剪辑", "剪视频加字幕配乐", "短视频剪辑制作", "全品类视频剪辑"]
            },
            # === 价格 ===
            "price": {
                "keywords": ["多少钱", "价格", "报价", "怎么收费", "贵不贵", "多少钱一条", "收费", "多少钱一个"],
                "replies": ["看需求报价", "加微详聊价格", "不同需求不同价", "价格实惠的"]
            },
            # === 优惠/砍价 ===
            "discount": {
                "keywords": ["便宜点", "能优惠吗", "打折吗", "便宜", "优惠", "能少吗", "少点", "砍价", "最低多少"],
                "replies": ["量大可优惠", "加微聊优惠", "可以商量", "看单子量"]
            },
            # === 时间/交期 ===
            "time": {
                "keywords": ["多久", "几天", "要多久", "什么时候", "当天能出吗", "时间", "交期", "多久能好", "多长时间", "什么时候能出"],
                "replies": ["一般1-3天", "看视频长度", "通常2天左右", "简单款当天出"]
            },
            # === 加急 ===
            "urgent": {
                "keywords": ["急用", "加急", "快点", "赶时间", "急", "今天能出吗", "马上要"],
                "replies": ["可加急处理", "加急当天出", "加急加收50%", "加微安排加急"]
            },
            # === 修改 ===
            "modification": {
                "keywords": ["修改", "改几次", "不满意怎么办", "能改吗", "修改要钱吗", "能修改吗", "免费改吗"],
                "replies": ["包3次修改", "免费改3次", "小改免费", "修改到满意"]
            },
            # === 素材 ===
            "materials": {
                "keywords": ["要提供什么", "怎么发素材", "素材怎么给", "要什么材料", "要发什么给你", "素材", "怎么给你们", "源文件"],
                "replies": ["发素材给我就行", "网盘或邮箱发来", "照片视频片段都行", "整理好发给我就行"]
            },
            # === 案例/作品 ===
            "portfolio": {
                "keywords": ["有作品吗", "能看看案例", "有样片吗", "看看之前做的", "作品", "案例", "样片", "效果"],
                "replies": ["有的", "可以发您看", "加微发您作品", "有样片参考"]
            },
            # === 字幕 ===
            "subtitle": {
                "keywords": ["能加字幕吗", "有字幕吗", "带字幕吗", "字幕", "加字幕", "字幕收费吗"],
                "replies": ["包字幕", "免费加字幕", "带字幕的"]
            },
            # === 配乐 ===
            "music": {
                "keywords": ["能配音乐吗", "有背景音乐吗", "能加BGM吗", "音乐", "配乐", "背景音乐", "BGM", "背景音"],
                "replies": ["包配乐", "免费配BGM", "帮您选合适的曲"]
            },
            # === 配音 ===
            "voiceover": {
                "keywords": ["能配音吗", "AI配音", "能配人声吗", "配音", "人声", "AI配音", "解说", "旁白", "录音"],
                "replies": ["支持AI配音", "可加旁白", "配音另收费"]
            },
            # === 调色 ===
            "color_grading": {
                "keywords": ["能调色吗", "能美化吗", "能修画面吗", "调色", "美化", "修画面", "颜色", "色彩"],
                "replies": ["包调色", "免费调色", "画面美化包的"]
            },
            # === 格式 ===
            "format": {
                "keywords": ["什么格式", "能导出什么格式", "MP4吗", "1080P吗", "4K吗", "格式", "导出", "MP4", "1080", "4K", "分辨率", "清晰度"],
                "replies": ["MP4 1080P", "高清输出", "支持4K", "默认1080P"]
            },
            # === 水印 ===
            "watermark": {
                "keywords": ["有水印吗", "带水印吗", "无水印吗", "水印", "去水印", "带水印"],
                "replies": ["无水印", "成品无水印", "高清无水印"]
            },
            # === 付款 ===
            "payment": {
                "keywords": ["怎么付款", "怎么交易", "怎么下单", "在哪下单", "付款", "交易", "下单", "支付", "闲鱼下单"],
                "replies": ["闲鱼下单", "走闲鱼交易", "闲鱼有保障"]
            },
            # === 宣传视频 ===
            "video_type_promotion": {
                "keywords": ["能做宣传视频吗", "宣传片", "企业宣传", "公司宣传", "宣传"],
                "replies": ["能做", "没问题", "承接宣传视频"]
            },
            # === 抖音/短视频 ===
            "video_type_douyin": {
                "keywords": ["能做抖音视频吗", "抖音", "短视频", "小红书视频", "快手视频"],
                "replies": ["能做", "专业短视频", "没问题"]
            },
            # === Vlog ===
            "video_type_vlog": {
                "keywords": ["能做Vlog吗", "vlog", "生活记录", "旅行视频", "日常视频"],
                "replies": ["能做", "Vlog没问题", "可以的"]
            },
            # === 婚礼视频 ===
            "video_type_wedding": {
                "keywords": ["能做婚礼视频吗", "婚礼", "婚纱", "结婚", "婚庆"],
                "replies": ["能做", "婚礼视频OK", "婚庆剪辑没问题"]
            },
            # === 产品视频 ===
            "video_type_product": {
                "keywords": ["能做产品视频吗", "产品", "商品视频", "电商视频", "带货视频"],
                "replies": ["能做", "电商视频OK", "带货视频专业"]
            },
            # === 教程视频 ===
            "video_type_tutorial": {
                "keywords": ["能做教程视频吗", "教程", "课程", "教学", "讲解视频"],
                "replies": ["能做", "教程视频OK", "没问题"]
            },
            # === 卡点视频 ===
            "video_type_kajie": {
                "keywords": ["能做卡点视频吗", "卡点", "踩点", "节奏视频"],
                "replies": ["能做", "专业卡点", "节奏感拉满"]
            },
            # === 混剪 ===
            "video_type_mix": {
                "keywords": ["能做混剪吗", "混剪", "合集", "集锦"],
                "replies": ["能做", "混剪OK", "没问题"]
            },
            # === 长视频 ===
            "long_video": {
                "keywords": ["能做长视频吗", "长视频", "10分钟", "半小时", "1小时"],
                "replies": ["能做", "看具体时长", "长视频也可以"]
            },
            # === 拍摄 ===
            "shooting": {
                "keywords": ["能拍吗", "有拍摄服务吗", "能上门拍吗", "拍摄", "上门拍", "实拍"],
                "replies": ["只做后期剪辑", "暂不提供拍摄", "纯剪辑服务"]
            },
            # === 退款 ===
            "refund": {
                "keywords": ["不满意能退款吗", "做不好能退吗", "能退款吗", "退款", "退钱"],
                "replies": ["先改到满意", "包您满意", "有问题先沟通"],
                "human_handling": True
            },
            # === 版权 ===
            "copyright": {
                "keywords": ["音乐有版权吗", "素材有版权吗", "商用没问题吗", "版权", "商用", "商业用", "授权"],
                "replies": ["可商用", "无版权问题", "素材可商用"]
            },
            # === 特效 ===
            "effect": {
                "keywords": ["能做特效吗", "能加转场吗", "有动画效果吗", "特效", "动画", "转场", "效果", "AE"],
                "replies": ["基础特效OK", "转场包的", "简单动画能做"]
            },
            # === 确认收货 ===
            "confirm_receipt": {
                "keywords": ["要先确认收货吗", "什么时候确认收货", "确认收货", "先确认", "收货"],
                "replies": ["满意再确认", "成品后再确认", "不用提前确认"]
            },
            # === 交付方式 ===
            "delivery": {
                "keywords": ["怎么给我", "怎么交付", "发到哪里", "交付", "发给我", "怎么拿", "成品怎么给"],
                "replies": ["网盘发您", "做好发链接", "网盘交付"]
            },
            # === 对比/优势 ===
            "difference": {
                "keywords": ["和别家有什么区别", "你们好在哪", "为什么选你们", "区别", "好在哪", "为什么选", "优势", "和别人比"],
                "replies": ["性价比高", "专业快速", "服务好", "回头客多"]
            },
            # === 定金 ===
            "deposit": {
                "keywords": ["要定金吗", "要先付定金吗", "要预付吗", "定金", "预付", "先付", "押金"],
                "replies": ["小额定金即可", "预付30%", "先付定金开工"]
            },
            # === 感谢/确认 ===
            "thanks": {
                "keywords": ["谢谢", "感谢", "好的", "收到", "明白了", "知道了", "嗯", "OK", "ok"],
                "replies": ["不客气", "有需要随时问", "随时联系"]
            },
            # === 视频长度相关 ===
            "video_length": {
                "keywords": ["多长的视频", "视频长度", "能做几秒的", "几秒", "一分钟", "几分钟"],
                "replies": ["不限时长", "看具体需求", "长短都可以"]
            },
            # === 批量/长期合作 ===
            "batch": {
                "keywords": ["批量", "长期合作", "长期", "包月", "大量", "很多条"],
                "replies": ["量大优惠", "长期合作可谈", "加微聊合作价"]
            },
            # === 质量相关 ===
            "quality": {
                "keywords": ["质量怎么样", "做的好吗", "水平怎么样", "专业吗", "质量", "做得好"],
                "replies": ["专业出片", "看作品说话", "保证质量"]
            },
            # === 对比/参考视频 ===
            "reference": {
                "keywords": ["参考视频", "参考样片", "有参考", "照着做", "按这个风格", "类似这种"],
                "replies": ["可以参考做", "发参考给我", "按参考风格来"]
            },
            # === 字数/文案 ===
            "copywriting": {
                "keywords": ["文案", "脚本", "写文案", "写脚本", "帮我写"],
                "replies": ["可帮写简单文案", "简单脚本OK", "复杂文案加微聊"]
            },
            # === 比价 ===
            "price_compare": {
                "keywords": ["别家更便宜", "别人更便宜", "太贵了", "别人家才"],
                "replies": ["一分钱一分货", "质量不同价格不同", "加微聊聊"]
            },
        }
    
    def match(self, message: str) -> Tuple[Optional[str], bool]:
        """
        匹配消息，返回(回复内容, 是否需要人工处理)
        如果未匹配到，返回(None, False)
        """
        msg = message.lower().strip()
        
        # 遍历知识库匹配（优先匹配关键词更具体的类别）
        for qtype, qdata in self.knowledge_base.items():
            for keyword in qdata["keywords"]:
                if keyword in msg:
                    # 标记为需要人工处理 → 引导加微信
                    if qdata.get("human_handling"):
                        return None, True
                    
                    # 随机选一个回复，等概率
                    return random.choice(qdata["replies"]), False
        
        # 没匹配到，交给工作流
        return None, False
    
    def get_human_reply(self) -> str:
        """获取需要人工处理的统一回复"""
        return f"请添加店主微信：{WECHAT_ID}（{WECHAT_NAME}），备注闲鱼咨询~"


# ============== 数据模型 ==============

class XianyuMessage(BaseModel):
    """闲鱼消息请求模型（与xianyu-auto-reply对接）"""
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
    
    def call_coze_workflow(self, user_message: str) -> Optional[str]:
        """
        调用扣子工作流API
        最多重试1次，超时30秒
        """
        if not self.workflow_id:
            print("⚠️ WORKFLOW_ID 未设置，跳过工作流调用")
            return None
        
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
            
            # 检查API返回码
            if result.get("code") != 0:
                print(f"❌ 扣子API错误: code={result.get('code')}, msg={result.get('msg')}")
                return None
            
            # 提取AI回复内容
            ai_reply = self._extract_reply(result.get("data"))
            
            if not ai_reply:
                print("⚠️ 扣子工作流返回了空回复")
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
        """从扣子工作流返回的data中提取AI回复"""
        if data is None:
            return ""
        
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except json.JSONDecodeError:
                return data.strip()
        
        if isinstance(data, dict):
            output = data.get("Output") or data.get("output") or data.get("text") or ""
            if output:
                if isinstance(output, str):
                    try:
                        output_parsed = json.loads(output)
                        if isinstance(output_parsed, dict):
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
                return str(data).strip()
        
        return str(data).strip()
    
    def save_chat_log(self, log_entry: Dict[str, Any]) -> bool:
        """保存对话记录到文件"""
        try:
            today = datetime.date.today()
            log_file = CHAT_LOGS_DIR / f"{today.isoformat()}.json"
            
            CHAT_LOGS_DIR.mkdir(parents=True, exist_ok=True)
            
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
            
            logs.append(log_entry)
            
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"❌ 保存对话记录失败: {e}")
            return False


# ============== FastAPI 应用 ==============

app = FastAPI(
    title="视频剪辑店铺客服桥接服务器",
    description="视频剪辑店铺自动回复系统（本地知识库 + 扣子工作流）",
    version="2.0.0"
)

# 创建桥接器和知识库实例
bridge = CozeBridge()
knowledge_base = LocalKnowledgeBase()


def validate_config() -> bool:
    """验证配置是否完整"""
    errors = []
    
    if not COZE_API_TOKEN:
        errors.append("❌ COZE_API_TOKEN 未设置！")
    elif "在这里填入" in COZE_API_TOKEN:
        errors.append("❌ COZE_API_TOKEN 尚未配置，请编辑 .env 文件填入你的API Token！")
    
    if not WORKFLOW_ID:
        print("⚠️ WORKFLOW_ID 未设置，将仅使用本地知识库回复")
    
    if errors:
        print("\n" + "=" * 50)
        print("🚨 配置验证失败！")
        print("=" * 50)
        for error in errors:
            print(error)
        print("=" * 50)
        return False
    
    return True


@app.on_event("startup")
async def startup_event():
    """应用启动时的检查"""
    validate_config()


@app.get("/health")
async def health_check():
    """健康检查接口"""
    config_ok = bool(COZE_API_TOKEN and "在这里" not in COZE_API_TOKEN)
    return {
        "status": "healthy" if config_ok else "config_incomplete",
        "message": "桥接服务器运行正常" if config_ok else "配置不完整，请检查.env文件",
        "knowledge_base": "enabled",
        "wechat": WECHAT_NAME,
        "timestamp": datetime.datetime.now().isoformat()
    }


@app.post("/xianyu/reply")
async def handle_xianyu_message(message: XianyuMessage):
    """
    处理闲鱼自动回复请求
    
    优先使用本地知识库回复 → 需要人工则引导加微信 → 最后调用扣子工作流
    """
    print(f"\n📩 收到消息")
    print(f"   👤 用户: {message.send_user_name}")
    print(f"   💬 内容: {message.send_message[:50]}{'...' if len(message.send_message) > 50 else ''}")
    print(f"   🆔 会话: {message.chat_id}")
    
    reply = None
    source = ""
    need_human = False
    
    # 1. 优先匹配本地知识库
    kb_reply, need_human = knowledge_base.match(message.send_message)
    
    if kb_reply:
        reply = kb_reply
        source = "本地知识库"
        print(f"📚 本地知识库匹配成功")
    elif need_human:
        # 2. 需要人工处理 → 引导加微信
        reply = knowledge_base.get_human_reply()
        source = "人工引导"
        print(f"👤 触发人工引导")
    else:
        # 3. 调用扣子工作流兜底
        print(f"🔄 调用扣子工作流...")
        if WORKFLOW_ID:
            reply = bridge.call_coze_workflow(message.send_message)
            source = "扣子工作流"
        
        if not reply:
            # 工作流未配置或调用失败
            reply = knowledge_base.get_human_reply()
            source = "兜底引导"
            print(f"🔄 工作流无响应，引导加微信")
    
    # 打印回复
    print(f"✅ 回复({source}): {reply}")
    
    # 保存对话记录
    log_entry = {
        "time": datetime.datetime.now().isoformat(),
        "chat_id": message.chat_id,
        "user_name": message.send_user_name,
        "user_id": message.send_user_id,
        "item_id": message.item_id,
        "user_message": message.send_message,
        "ai_reply": reply,
        "source": source,
        "need_human": need_human
    }
    bridge.save_chat_log(log_entry)
    
    return JSONResponse(content={
        "code": 200,
        "data": {
            "send_msg": reply
        }
    })


@app.get("/chat-summary/{date}")
async def get_chat_summary(date: str):
    """
    查询某天对话摘要
    date格式: YYYY-MM-DD
    """
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="日期格式错误，请使用 YYYY-MM-DD 格式"
        )
    
    log_file = CHAT_LOGS_DIR / f"{date}.json"
    
    if not log_file.exists():
        return {
            "date": date,
            "total_chats": 0,
            "human_chats": 0,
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
        raise HTTPException(status_code=500, detail=f"读取对话记录失败: {str(e)}")
    
    total_chats = len(logs)
    human_chats = sum(1 for log in logs if log.get("need_human", False))
    
    # 按来源统计
    source_stats = {}
    for log in logs:
        s = log.get("source", "unknown")
        source_stats[s] = source_stats.get(s, 0) + 1
    
    unique_users = set(log.get("user_name", "") for log in logs)
    
    return {
        "date": date,
        "total_chats": total_chats,
        "human_chats": human_chats,
        "unique_users": len(unique_users),
        "source_stats": source_stats,
        "chats": logs
    }


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "视频剪辑店铺客服桥接服务器",
        "version": "2.0.0",
        "features": ["本地知识库快速回复", "随机回复等概率", "扣子工作流兜底"],
        "wechat": f"{WECHAT_NAME} ({WECHAT_ID})",
        "endpoints": {
            "health": "/health",
            "xianyu_reply": "/xianyu/reply (POST)",
            "chat_summary": "/chat-summary/{date} (GET)"
        }
    }


# ============== 启动服务器 ==============

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🚀 视频剪辑店铺客服 - 扣子工作流桥接服务器")
    print("=" * 50)
    
    validate_config()
    
    print(f"\n📋 配置信息:")
    if WORKFLOW_ID:
        print(f"   • 工作流ID: {WORKFLOW_ID}")
    else:
        print(f"   • 工作流ID: 未配置（仅使用本地知识库）")
    print(f"   • API地址: {COZE_API_URL}")
    print(f"   • 服务端口: {PORT}")
    print(f"   • 日志目录: {CHAT_LOGS_DIR.absolute()}")
    print(f"   • 知识库: 已启用（30+问题类型）")
    print(f"   • 微信客服: {WECHAT_NAME} ({WECHAT_ID})")
    
    print(f"\n🌐 访问地址:")
    print(f"   • 健康检查: http://127.0.0.1:{PORT}/health")
    print(f"   • 服务首页: http://127.0.0.1:{PORT}/")
    print(f"   • 闲鱼回复: http://127.0.0.1:{PORT}/xianyu/reply")
    
    print("\n" + "=" * 50)
    print("✅ 桥接服务器启动成功！")
    print("=" * 50 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=PORT,
        log_level="info"
    )
