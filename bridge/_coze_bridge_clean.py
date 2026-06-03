"""
è§é¢åªè¾åºéºå®¢æ - æ£å­å·¥ä½æµæ¡¥æ¥æå¡å¨
ç¨äºå°é²é±¼å®¢æ·å¨è¯¢æºè½åå¤ï¼æ¯ææ¬å°ç¥è¯åºå¿«éåå¤ + æ£å­å·¥ä½æµååº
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

# å è½½ç¯å¢åé
load_dotenv()

# ============== éç½® ==============
COZE_API_TOKEN = os.getenv("COZE_API_TOKEN", "").strip()
WORKFLOW_ID = os.getenv("WORKFLOW_ID", "").strip()
COZE_API_URL = "https://api.coze.cn/v1/workflow/run"
PORT = 9091

# å¾®ä¿¡èç³»æ¹å¼
WECHAT_ID = "zzzkkk540"
WECHAT_NAME = "ç¹ä¸ç¹è§é¢å¶ä½"

# å¯¹è¯è®°å½ç®å½
CHAT_LOGS_DIR = Path("chat_logs")


# ============== æ¬å°ç¥è¯åº ==============

class LocalKnowledgeBase:
    """
    æ¬å°Q&Aç¥è¯åº
    è§åï¼
    - åå¤å°½éç®æ´ï¼ä¸è¬ä¸è¶è¿10ä¸ªå­
    - æ¯ç§é®é¢3-4ç§éæºåå¤ï¼ç­æ¦çéæ©
    - human_handling=True çé®é¢ç´æ¥å¼å¯¼å å¾®ä¿¡
    """
    
    def __init__(self):
        self.knowledge_base = {
            # === é®åç±» ===
            "greeting": {
                "keywords": ["ä½ å¥½", "å¨å", "åå½", "hi", "hello", "å¨", "å¿", "æ¨å¥½", "å¨ä¸å¨", "ä½ å¥½å", "ä½ å¥½å", "å¨ä¹"],
                "replies": ["ä½ å¥½", "å¨ç", "æ¯éè¦è§é¢åªè¾åï¼", "ä½ å¥½å"]
            },
            # === æå¡èå´ ===
            "service_scope": {
                "keywords": ["åä»ä¹", "è½åä»ä¹", "æåªäºæå¡", "ååªç§è§é¢", "åªä»ä¹è§é¢", "ä¸å¡", "æå¡èå´", "å¯ä»¥åª", "è½åªä»ä¹", "æå¡åå®¹"],
                "replies": ["åç±»è§é¢åªè¾", "åªè§é¢å å­å¹éä¹", "ç­è§é¢åªè¾å¶ä½", "å¨åç±»è§é¢åªè¾"]
            },
            # === ä»·æ ¼ ===
            "price": {
                "keywords": ["å¤å°é±", "ä»·æ ¼", "æ¥ä»·", "æä¹æ¶è´¹", "è´µä¸è´µ", "å¤å°é±ä¸æ¡", "æ¶è´¹", "å¤å°é±ä¸ä¸ª"],
                "replies": ["çéæ±æ¥ä»·", "å å¾®è¯¦èä»·æ ¼", "ä¸åéæ±ä¸åä»·", "ä»·æ ¼å®æ ç"]
            },
            # === ä¼æ /ç ä»· ===
            "discount": {
                "keywords": ["ä¾¿å®ç¹", "è½ä¼æ å", "ææå", "ä¾¿å®", "ä¼æ ", "è½å°å", "å°ç¹", "ç ä»·", "æä½å¤å°"],
                "replies": ["éå¤§å¯ä¼æ ", "å å¾®èä¼æ ", "å¯ä»¥åé", "çåå­é"]
            },
            # === æ¶é´/äº¤æ ===
            "time": {
                "keywords": ["å¤ä¹", "å å¤©", "è¦å¤ä¹", "ä»ä¹æ¶å", "å½å¤©è½åºå", "æ¶é´", "äº¤æ", "å¤ä¹è½å¥½", "å¤é¿æ¶é´", "ä»ä¹æ¶åè½åº"],
                "replies": ["ä¸è¬1-3å¤©", "çè§é¢é¿åº¦", "éå¸¸2å¤©å·¦å³", "ç®åæ¬¾å½å¤©åº"]
            },
            # === å æ¥ ===
            "urgent": {
                "keywords": ["æ¥ç¨", "å æ¥", "å¿«ç¹", "èµ¶æ¶é´", "æ¥", "ä»å¤©è½åºå", "é©¬ä¸è¦"],
                "replies": ["å¯å æ¥å¤ç", "å æ¥å½å¤©åº", "å æ¥å æ¶50%", "å å¾®å®æå æ¥"]
            },
            # === ä¿®æ¹ ===
            "modification": {
                "keywords": ["ä¿®æ¹", "æ¹å æ¬¡", "ä¸æ»¡ææä¹å", "è½æ¹å", "ä¿®æ¹è¦é±å", "è½ä¿®æ¹å", "åè´¹æ¹å"],
                "replies": ["å3æ¬¡ä¿®æ¹", "åè´¹æ¹3æ¬¡", "å°æ¹åè´¹", "ä¿®æ¹å°æ»¡æ"]
            },
            # === ç´ æ ===
            "materials": {
                "keywords": ["è¦æä¾ä»ä¹", "æä¹åç´ æ", "ç´ ææä¹ç»", "è¦ä»ä¹ææ", "è¦åä»ä¹ç»ä½ ", "ç´ æ", "æä¹ç»ä½ ä»¬", "æºæä»¶"],
                "replies": ["åç´ æç»æå°±è¡", "ç½çæé®ç®±åæ¥", "ç§çè§é¢çæ®µé½è¡", "æ´çå¥½åç»æå°±è¡"]
            },
            # === æ¡ä¾/ä½å ===
            "portfolio": {
                "keywords": ["æä½åå", "è½ççæ¡ä¾", "ææ ·çå", "ççä¹ååç", "ä½å", "æ¡ä¾", "æ ·ç", "ææ"],
                "replies": ["æç", "å¯ä»¥åæ¨ç", "å å¾®åæ¨ä½å", "ææ ·çåè"]
            },
            # === å­å¹ ===
            "subtitle": {
                "keywords": ["è½å å­å¹å", "æå­å¹å", "å¸¦å­å¹å", "å­å¹", "å å­å¹", "å­å¹æ¶è´¹å"],
                "replies": ["åå­å¹", "åè´¹å å­å¹", "å¸¦å­å¹ç"]
            },
            # === éä¹ ===
            "music": {
                "keywords": ["è½éé³ä¹å", "æèæ¯é³ä¹å", "è½å BGMå", "é³ä¹", "éä¹", "èæ¯é³ä¹", "BGM", "èæ¯é³"],
                "replies": ["åéä¹", "åè´¹éBGM", "å¸®æ¨éåéçæ²"]
            },
            # === éé³ ===
            "voiceover": {
                "keywords": ["è½éé³å", "AIéé³", "è½éäººå£°å", "éé³", "äººå£°", "AIéé³", "è§£è¯´", "æç½", "å½é³"],
                "replies": ["æ¯æAIéé³", "å¯å æç½", "éé³å¦æ¶è´¹"]
            },
            # === è°è² ===
            "color_grading": {
                "keywords": ["è½è°è²å", "è½ç¾åå", "è½ä¿®ç»é¢å", "è°è²", "ç¾å", "ä¿®ç»é¢", "é¢è²", "è²å½©"],
                "replies": ["åè°è²", "åè´¹è°è²", "ç»é¢ç¾ååç"]
            },
            # === æ ¼å¼ ===
            "format": {
                "keywords": ["ä»ä¹æ ¼å¼", "è½å¯¼åºä»ä¹æ ¼å¼", "MP4å", "1080På", "4Kå", "æ ¼å¼", "å¯¼åº", "MP4", "1080", "4K", "åè¾¨ç", "æ¸æ°åº¦"],
                "replies": ["MP4 1080P", "é«æ¸è¾åº", "æ¯æ4K", "é»è®¤1080P"]
            },
            # === æ°´å° ===
            "watermark": {
                "keywords": ["ææ°´å°å", "å¸¦æ°´å°å", "æ æ°´å°å", "æ°´å°", "å»æ°´å°", "å¸¦æ°´å°"],
                "replies": ["æ æ°´å°", "æåæ æ°´å°", "é«æ¸æ æ°´å°"]
            },
            # === ä»æ¬¾ ===
            "payment": {
                "keywords": ["æä¹ä»æ¬¾", "æä¹äº¤æ", "æä¹ä¸å", "å¨åªä¸å", "ä»æ¬¾", "äº¤æ", "ä¸å", "æ¯ä»", "é²é±¼ä¸å"],
                "replies": ["é²é±¼ä¸å", "èµ°é²é±¼äº¤æ", "é²é±¼æä¿é"]
            },
            # === å®£ä¼ è§é¢ ===
            "video_type_promotion": {
                "keywords": ["è½åå®£ä¼ è§é¢å", "å®£ä¼ ç", "ä¼ä¸å®£ä¼ ", "å¬å¸å®£ä¼ ", "å®£ä¼ "],
                "replies": ["è½å", "æ²¡é®é¢", "æ¿æ¥å®£ä¼ è§é¢"]
            },
            # === æé³/ç­è§é¢ ===
            "video_type_douyin": {
                "keywords": ["è½åæé³è§é¢å", "æé³", "ç­è§é¢", "å°çº¢ä¹¦è§é¢", "å¿«æè§é¢"],
                "replies": ["è½å", "ä¸ä¸ç­è§é¢", "æ²¡é®é¢"]
            },
            # === Vlog ===
            "video_type_vlog": {
                "keywords": ["è½åVlogå", "vlog", "çæ´»è®°å½", "æè¡è§é¢", "æ¥å¸¸è§é¢"],
                "replies": ["è½å", "Vlogæ²¡é®é¢", "å¯ä»¥ç"]
            },
            # === å©ç¤¼è§é¢ ===
            "video_type_wedding": {
                "keywords": ["è½åå©ç¤¼è§é¢å", "å©ç¤¼", "å©çº±", "ç»å©", "å©åº"],
                "replies": ["è½å", "å©ç¤¼è§é¢OK", "å©åºåªè¾æ²¡é®é¢"]
            },
            # === äº§åè§é¢ ===
            "video_type_product": {
                "keywords": ["è½åäº§åè§é¢å", "äº§å", "ååè§é¢", "çµåè§é¢", "å¸¦è´§è§é¢"],
                "replies": ["è½å", "çµåè§é¢OK", "å¸¦è´§è§é¢ä¸ä¸"]
            },
            # === æç¨è§é¢ ===
            "video_type_tutorial": {
                "keywords": ["è½åæç¨è§é¢å", "æç¨", "è¯¾ç¨", "æå­¦", "è®²è§£è§é¢"],
                "replies": ["è½å", "æç¨è§é¢OK", "æ²¡é®é¢"]
            },
            # === å¡ç¹è§é¢ ===
            "video_type_kajie": {
                "keywords": ["è½åå¡ç¹è§é¢å", "å¡ç¹", "è¸©ç¹", "èå¥è§é¢"],
                "replies": ["è½å", "ä¸ä¸å¡ç¹", "èå¥æææ»¡"]
            },
            # === æ··åª ===
            "video_type_mix": {
                "keywords": ["è½åæ··åªå", "æ··åª", "åé", "éé¦"],
                "replies": ["è½å", "æ··åªOK", "æ²¡é®é¢"]
            },
            # === é¿è§é¢ ===
            "long_video": {
                "keywords": ["è½åé¿è§é¢å", "é¿è§é¢", "10åé", "åå°æ¶", "1å°æ¶"],
                "replies": ["è½å", "çå·ä½æ¶é¿", "é¿è§é¢ä¹å¯ä»¥"]
            },
            # === ææ ===
            "shooting": {
                "keywords": ["è½æå", "ææææå¡å", "è½ä¸é¨æå", "ææ", "ä¸é¨æ", "å®æ"],
                "replies": ["åªååæåªè¾", "æä¸æä¾ææ", "çº¯åªè¾æå¡"]
            },
            # === éæ¬¾ ===
            "refund": {
                "keywords": ["ä¸æ»¡æè½éæ¬¾å", "åä¸å¥½è½éå", "è½éæ¬¾å", "éæ¬¾", "éé±"],
                "replies": ["åæ¹å°æ»¡æ", "åæ¨æ»¡æ", "æé®é¢åæ²é"],
                "human_handling": True
            },
            # === çæ ===
            "copyright": {
                "keywords": ["é³ä¹æçæå", "ç´ ææçæå", "åç¨æ²¡é®é¢å", "çæ", "åç¨", "åä¸ç¨", "ææ"],
                "replies": ["å¯åç¨", "æ çæé®é¢", "ç´ æå¯åç¨"]
            },
            # === ç¹æ ===
            "effect": {
                "keywords": ["è½åç¹æå", "è½å è½¬åºå", "æå¨ç»ææå", "ç¹æ", "å¨ç»", "è½¬åº", "ææ", "AE"],
                "replies": ["åºç¡ç¹æOK", "è½¬åºåç", "ç®åå¨ç»è½å"]
            },
            # === ç¡®è®¤æ¶è´§ ===
            "confirm_receipt": {
                "keywords": ["è¦åç¡®è®¤æ¶è´§å", "ä»ä¹æ¶åç¡®è®¤æ¶è´§", "ç¡®è®¤æ¶è´§", "åç¡®è®¤", "æ¶è´§"],
                "replies": ["æ»¡æåç¡®è®¤", "æåååç¡®è®¤", "ä¸ç¨æåç¡®è®¤"]
            },
            # === äº¤ä»æ¹å¼ ===
            "delivery": {
                "keywords": ["æä¹ç»æ", "æä¹äº¤ä»", "åå°åªé", "äº¤ä»", "åç»æ", "æä¹æ¿", "æåæä¹ç»"],
                "replies": ["ç½çåæ¨", "åå¥½åé¾æ¥", "ç½çäº¤ä»"]
            },
            # === å¯¹æ¯/ä¼å¿ ===
            "difference": {
                "keywords": ["åå«å®¶æä»ä¹åºå«", "ä½ ä»¬å¥½å¨åª", "ä¸ºä»ä¹éä½ ä»¬", "åºå«", "å¥½å¨åª", "ä¸ºä»ä¹é", "ä¼å¿", "åå«äººæ¯"],
                "replies": ["æ§ä»·æ¯é«", "ä¸ä¸å¿«é", "æå¡å¥½", "åå¤´å®¢å¤"]
            },
            # === å®é ===
            "deposit": {
                "keywords": ["è¦å®éå", "è¦åä»å®éå", "è¦é¢ä»å", "å®é", "é¢ä»", "åä»", "æ¼é"],
                "replies": ["å°é¢å®éå³å¯", "é¢ä»30%", "åä»å®éå¼å·¥"]
            },
            # === æè°¢/ç¡®è®¤ ===
            "thanks": {
                "keywords": ["è°¢è°¢", "æè°¢", "å¥½ç", "æ¶å°", "æç½äº", "ç¥éäº", "å¯", "OK", "ok"],
                "replies": ["ä¸å®¢æ°", "æéè¦éæ¶é®", "éæ¶èç³»"]
            },
            # === è§é¢é¿åº¦ç¸å³ ===
            "video_length": {
                "keywords": ["å¤é¿çè§é¢", "è§é¢é¿åº¦", "è½åå ç§ç", "å ç§", "ä¸åé", "å åé"],
                "replies": ["ä¸éæ¶é¿", "çå·ä½éæ±", "é¿ç­é½å¯ä»¥"]
            },
            # === æ¹é/é¿æåä½ ===
            "batch": {
                "keywords": ["æ¹é", "é¿æåä½", "é¿æ", "åæ", "å¤§é", "å¾å¤æ¡"],
                "replies": ["éå¤§ä¼æ ", "é¿æåä½å¯è°", "å å¾®èåä½ä»·"]
            },
            # === è´¨éç¸å³ ===
            "quality": {
                "keywords": ["è´¨éæä¹æ ·", "åçå¥½å", "æ°´å¹³æä¹æ ·", "ä¸ä¸å", "è´¨é", "åå¾å¥½"],
                "replies": ["ä¸ä¸åºç", "çä½åè¯´è¯", "ä¿è¯è´¨é"]
            },
            # === å¯¹æ¯/åèè§é¢ ===
            "reference": {
                "keywords": ["åèè§é¢", "åèæ ·ç", "æåè", "ç§çå", "æè¿ä¸ªé£æ ¼", "ç±»ä¼¼è¿ç§"],
                "replies": ["å¯ä»¥åèå", "ååèç»æ", "æåèé£æ ¼æ¥"]
            },
            # === å­æ°/ææ¡ ===
            "copywriting": {
                "keywords": ["ææ¡", "èæ¬", "åææ¡", "åèæ¬", "å¸®æå"],
                "replies": ["å¯å¸®åç®åææ¡", "ç®åèæ¬OK", "å¤æææ¡å å¾®è"]
            },
            # === æ¯ä»· ===
            "price_compare": {
                "keywords": ["å«å®¶æ´ä¾¿å®", "å«äººæ´ä¾¿å®", "å¤ªè´µäº", "å«äººå®¶æ"],
                "replies": ["ä¸åé±ä¸åè´§", "è´¨éä¸åä»·æ ¼ä¸å", "å å¾®èè"]
            },
        }
    
    def match(self, message: str) -> Tuple[Optional[str], bool]:
        """
        å¹éæ¶æ¯ï¼è¿å(åå¤åå®¹, æ¯å¦éè¦äººå·¥å¤ç)
        å¦ææªå¹éå°ï¼è¿å(None, False)
        """
        msg = message.lower().strip()
        
        # éåç¥è¯åºå¹éï¼ä¼åå¹éå³é®è¯æ´å·ä½çç±»å«ï¼
        for qtype, qdata in self.knowledge_base.items():
            for keyword in qdata["keywords"]:
                if keyword in msg:
                    # æ è®°ä¸ºéè¦äººå·¥å¤ç â å¼å¯¼å å¾®ä¿¡
                    if qdata.get("human_handling"):
                        return None, True
                    
                    # éæºéä¸ä¸ªåå¤ï¼ç­æ¦ç
                    return random.choice(qdata["replies"]), False
        
        # æ²¡å¹éå°ï¼äº¤ç»å·¥ä½æµ
        return None, False
    
    def get_human_reply(self) -> str:
        """è·åéè¦äººå·¥å¤ççç»ä¸åå¤"""
        return f"è¯·æ·»å åºä¸»å¾®ä¿¡ï¼{WECHAT_ID}ï¼{WECHAT_NAME}ï¼ï¼å¤æ³¨é²é±¼å¨è¯¢~"


# ============== æ°æ®æ¨¡å ==============

class XianyuMessage(BaseModel):
    """é²é±¼æ¶æ¯è¯·æ±æ¨¡åï¼ä¸xianyu-auto-replyå¯¹æ¥ï¼"""
    msg_time: str
    send_user_id: str
    send_user_name: str
    item_id: str
    send_message: str
    chat_id: str


class CozeBridge:
    """æ£å­å·¥ä½æµæ¡¥æ¥å¨"""
    
    def __init__(self):
        self.api_token = COZE_API_TOKEN
        self.workflow_id = WORKFLOW_ID
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
    
    def call_coze_workflow(self, user_message: str) -> Optional[str]:
        """
        è°ç¨æ£å­å·¥ä½æµAPI
        æå¤éè¯1æ¬¡ï¼è¶æ¶30ç§
        """
        if not self.workflow_id:
            print("â ï¸ WORKFLOW_ID æªè®¾ç½®ï¼è·³è¿å·¥ä½æµè°ç¨")
            return None
        
        payload = {
            "workflow_id": self.workflow_id,
            "parameters": {
                "user_message": user_message
            }
        }
        
        # ç¬¬ä¸æ¬¡å°è¯
        response = self._make_request(payload)
        if response:
            return response
        
        # å¤±è´¥åéè¯ä¸æ¬¡
        print("ð é¦æ¬¡è¯·æ±å¤±è´¥ï¼åå¤éè¯...")
        response = self._make_request(payload)
        return response
    
    def _make_request(self, payload: dict) -> Optional[str]:
        """åéè¯·æ±å°æ£å­API"""
        try:
            response = requests.post(
                COZE_API_URL,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                print(f"â APIè¿åéè¯¯ç¶æç : {response.status_code}")
                print(f"   éè¯¯åå®¹: {response.text}")
                return None
            
            result = response.json()
            
            # æ£æ¥APIè¿åç 
            if result.get("code") != 0:
                print(f"â æ£å­APIéè¯¯: code={result.get('code')}, msg={result.get('msg')}")
                return None
            
            # æåAIåå¤åå®¹
            ai_reply = self._extract_reply(result.get("data"))
            
            if not ai_reply:
                print("â ï¸ æ£å­å·¥ä½æµè¿åäºç©ºåå¤")
                return None
            
            return ai_reply
            
        except requests.exceptions.Timeout:
            print("â è¯·æ±è¶æ¶ï¼30ç§ï¼")
            return None
        except requests.exceptions.RequestException as e:
            print(f"â ç½ç»è¯·æ±éè¯¯: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"â JSONè§£æéè¯¯: {e}")
            return None
        except Exception as e:
            print(f"â æªç¥éè¯¯: {e}")
            return None
    
    def _extract_reply(self, data) -> str:
        """ä»æ£å­å·¥ä½æµè¿åçdataä¸­æåAIåå¤"""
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
        """ä¿å­å¯¹è¯è®°å½å°æä»¶"""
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
                    print(f"â ï¸ è¯»ååå²è®°å½å¤±è´¥ï¼å°åå»ºæ°æä»¶: {e}")
                    logs = []
            
            logs.append(log_entry)
            
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"â ä¿å­å¯¹è¯è®°å½å¤±è´¥: {e}")
            return False


# ============== FastAPI åºç¨ ==============

app = FastAPI(
    title="è§é¢åªè¾åºéºå®¢ææ¡¥æ¥æå¡å¨",
    description="è§é¢åªè¾åºéºèªå¨åå¤ç³»ç»ï¼æ¬å°ç¥è¯åº + æ£å­å·¥ä½æµï¼",
    version="2.0.0"
)

# åå»ºæ¡¥æ¥å¨åç¥è¯åºå®ä¾
bridge = CozeBridge()
knowledge_base = LocalKnowledgeBase()


def validate_config() -> bool:
    """éªè¯éç½®æ¯å¦å®æ´"""
    errors = []
    
    if not COZE_API_TOKEN:
        errors.append("â COZE_API_TOKEN æªè®¾ç½®ï¼")
    elif "å¨è¿éå¡«å¥" in COZE_API_TOKEN:
        errors.append("â COZE_API_TOKEN å°æªéç½®ï¼è¯·ç¼è¾ .env æä»¶å¡«å¥ä½ çAPI Tokenï¼")
    
    if not WORKFLOW_ID:
        print("â ï¸ WORKFLOW_ID æªè®¾ç½®ï¼å°ä»ä½¿ç¨æ¬å°ç¥è¯åºåå¤")
    
    if errors:
        print("\n" + "=" * 50)
        print("ð¨ éç½®éªè¯å¤±è´¥ï¼")
        print("=" * 50)
        for error in errors:
            print(error)
        print("=" * 50)
        return False
    
    return True


@app.on_event("startup")
async def startup_event():
    """åºç¨å¯å¨æ¶çæ£æ¥"""
    validate_config()


@app.get("/health")
async def health_check():
    """å¥åº·æ£æ¥æ¥å£"""
    config_ok = bool(COZE_API_TOKEN and "å¨è¿é" not in COZE_API_TOKEN)
    return {
        "status": "healthy" if config_ok else "config_incomplete",
        "message": "æ¡¥æ¥æå¡å¨è¿è¡æ­£å¸¸" if config_ok else "éç½®ä¸å®æ´ï¼è¯·æ£æ¥.envæä»¶",
        "knowledge_base": "enabled",
        "wechat": WECHAT_NAME,
        "timestamp": datetime.datetime.now().isoformat()
    }


@app.post("/xianyu/reply")
async def handle_xianyu_message(message: XianyuMessage):
    """
    å¤çé²é±¼èªå¨åå¤è¯·æ±
    
    ä¼åä½¿ç¨æ¬å°ç¥è¯åºåå¤ â éè¦äººå·¥åå¼å¯¼å å¾®ä¿¡ â æåè°ç¨æ£å­å·¥ä½æµ
    """
    print(f"\nð© æ¶å°æ¶æ¯")
    print(f"   ð¤ ç¨æ·: {message.send_user_name}")
    print(f"   ð¬ åå®¹: {message.send_message[:50]}{'...' if len(message.send_message) > 50 else ''}")
    print(f"   ð ä¼è¯: {message.chat_id}")
    
    reply = None
    source = ""
    need_human = False
    
    # 1. ä¼åå¹éæ¬å°ç¥è¯åº
    kb_reply, need_human = knowledge_base.match(message.send_message)
    
    if kb_reply:
        reply = kb_reply
        source = "æ¬å°ç¥è¯åº"
        print(f"ð æ¬å°ç¥è¯åºå¹éæå")
    elif need_human:
        # 2. éè¦äººå·¥å¤ç â å¼å¯¼å å¾®ä¿¡
        reply = knowledge_base.get_human_reply()
        source = "äººå·¥å¼å¯¼"
        print(f"ð¤ è§¦åäººå·¥å¼å¯¼")
    else:
        # 3. è°ç¨æ£å­å·¥ä½æµååº
        print(f"ð è°ç¨æ£å­å·¥ä½æµ...")
        if WORKFLOW_ID:
            reply = bridge.call_coze_workflow(message.send_message)
            source = "æ£å­å·¥ä½æµ"
        
        if not reply:
            # å·¥ä½æµæªéç½®æè°ç¨å¤±è´¥
            reply = knowledge_base.get_human_reply()
            source = "ååºå¼å¯¼"
            print(f"ð å·¥ä½æµæ ååºï¼å¼å¯¼å å¾®ä¿¡")
    
    # æå°åå¤
    print(f"â åå¤({source}): {reply}")
    
    # ä¿å­å¯¹è¯è®°å½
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
    æ¥è¯¢æå¤©å¯¹è¯æè¦
    dateæ ¼å¼: YYYY-MM-DD
    """
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="æ¥ææ ¼å¼éè¯¯ï¼è¯·ä½¿ç¨ YYYY-MM-DD æ ¼å¼"
        )
    
    log_file = CHAT_LOGS_DIR / f"{date}.json"
    
    if not log_file.exists():
        return {
            "date": date,
            "total_chats": 0,
            "human_chats": 0,
            "chats": [],
            "message": f"æ²¡ææ¾å° {date} çå¯¹è¯è®°å½"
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
        raise HTTPException(status_code=500, detail=f"è¯»åå¯¹è¯è®°å½å¤±è´¥: {str(e)}")
    
    total_chats = len(logs)
    human_chats = sum(1 for log in logs if log.get("need_human", False))
    
    # ææ¥æºç»è®¡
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
    """æ ¹è·¯å¾"""
    return {
        "name": "è§é¢åªè¾åºéºå®¢ææ¡¥æ¥æå¡å¨",
        "version": "2.0.0",
        "features": ["æ¬å°ç¥è¯åºå¿«éåå¤", "éæºåå¤ç­æ¦ç", "æ£å­å·¥ä½æµååº"],
        "wechat": f"{WECHAT_NAME} ({WECHAT_ID})",
        "endpoints": {
            "health": "/health",
            "xianyu_reply": "/xianyu/reply (POST)",
            "chat_summary": "/chat-summary/{date} (GET)"
        }
    }


# ============== å¯å¨æå¡å¨ ==============

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("ð è§é¢åªè¾åºéºå®¢æ - æ£å­å·¥ä½æµæ¡¥æ¥æå¡å¨")
    print("=" * 50)
    
    validate_config()
    
    print(f"\nð éç½®ä¿¡æ¯:")
    if WORKFLOW_ID:
        print(f"   â¢ å·¥ä½æµID: {WORKFLOW_ID}")
    else:
        print(f"   â¢ å·¥ä½æµID: æªéç½®ï¼ä»ä½¿ç¨æ¬å°ç¥è¯åºï¼")
    print(f"   â¢ APIå°å: {COZE_API_URL}")
    print(f"   â¢ æå¡ç«¯å£: {PORT}")
    print(f"   â¢ æ¥å¿ç®å½: {CHAT_LOGS_DIR.absolute()}")
    print(f"   â¢ ç¥è¯åº: å·²å¯ç¨ï¼30+é®é¢ç±»åï¼")
    print(f"   â¢ å¾®ä¿¡å®¢æ: {WECHAT_NAME} ({WECHAT_ID})")
    
    print(f"\nð è®¿é®å°å:")
    print(f"   â¢ å¥åº·æ£æ¥: http://127.0.0.1:{PORT}/health")
    print(f"   â¢ æå¡é¦é¡µ: http://127.0.0.1:{PORT}/")
    print(f"   â¢ é²é±¼åå¤: http://127.0.0.1:{PORT}/xianyu/reply")
    
    print("\n" + "=" * 50)
    print("â æ¡¥æ¥æå¡å¨å¯å¨æåï¼")
    print("=" * 50 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=PORT,
        log_level="info"
    )
