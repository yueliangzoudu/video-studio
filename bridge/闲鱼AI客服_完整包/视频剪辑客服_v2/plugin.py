from runtime import Args
import random

"""
视频剪辑店铺客服 - 意图识别器
将消息分为三类：社交寒暄、人工服务、专业问题（交知识库检索）

输入参数: user_message
输出参数: type, response, need_rag, original_query
"""

def handler(args) -> dict:
    query = args.input.user_message.strip()
    
    wechat_reply = "请添加店主微信：zzzkkk540（点一点视频制作），备注闲鱼咨询~"
    
    # ==================== 短语集合 ====================
    
    # 打招呼
    greeting_phrases = {
        "你好", "您好", "hi", "hello", "嗨", "哈喽", "嘿",
        "早上好", "下午好", "晚上好", "早", "午安", "晚安",
        "你在吗", "在不在", "在吗", "在线吗", "在么",
        "你好呀", "你好啊", "哈喽啊",
    }
    
    # 感谢
    thank_phrases = {
        "谢谢", "感谢", "多谢", "谢了", "thanks", "thank you", "thx",
        "谢谢你", "感谢你", "非常感谢", "太感谢了", "好的", "收到", "明白了",
    }
    
    # 告别
    goodbye_phrases = {
        "再见", "拜拜", "bye", "byebye", "goodbye", "88",
        "走了", "告辞", "下次见", "回头见", "改天聊",
    }
    
    # 闲聊/测试
    chitchat_phrases = {
        "你是谁", "你是什么", "你叫什么", "介绍一下自己", "自我介绍",
        "你是机器人吗", "你是AI吗", "你是真人吗", "你是客服吗",
        "你能干什么", "你会做什么", "你的功能",
        "测试", "试试", "test",
    }
    
    # 人工服务（投诉、纠纷等）
    human_service_phrases = {
        # 投诉纠纷
        "投诉", "纠纷", "赔偿", "仲裁", "举报", "差评",
        # 人工
        "人工服务", "人工客服", "转人工", "找人工", "要人工",
        "真人", "活人", "人工", "联系客服", "找客服",
        "专人", "一对一",
    }
    
    # ==================== 回复集合 ====================
    
    responses = {
        "greeting": [
            "你好，欢迎咨询视频剪辑~",
            "你好呀，需要视频剪辑服务吗？",
            "在的，请问有什么可以帮您？",
            "您好，视频剪辑服务咨询请说~",
        ],
        "thank": [
            "不客气，有需要随时问~",
            "很高兴能帮到您！",
            "有问题随时找我~",
            "客气啦，随时联系~",
        ],
        "goodbye": [
            "再见，有需要随时来咨询~",
            "拜拜，祝您生活愉快！",
            "再见，期待下次合作~",
            "回头见~",
        ],
        "chitchat": [
            "我是视频剪辑客服小助手，专业为您解答剪辑相关问题~",
            "我是客服小助手，视频剪辑问题可以问我~",
            "视频剪辑问题尽管问我~",
        ],
    }
    
    # ==================== 匹配函数 ====================
    
    def normalize_text(text: str) -> str:
        import re
        return re.sub(r'[^\w\u4e00-\u9fff]', '', text.lower().strip())
    
    def exact_match(query_text: str, phrase_set) -> bool:
        nq = normalize_text(query_text)
        for phrase in phrase_set:
            if normalize_text(phrase) == nq:
                return True
        return False
    
    def contains_match(query_text: str, phrase_set) -> bool:
        nq = normalize_text(query_text)
        if len(nq) <= 15:
            for phrase in phrase_set:
                np = normalize_text(phrase)
                if np in nq or nq in np:
                    return True
        return False
    
    # ==================== 处理逻辑 ====================
    
    if not query:
        return {
            "type": "error",
            "response": "请输入您的问题。",
            "need_rag": False,
            "original_query": query
        }
    
    # 1. 感谢
    if exact_match(query, thank_phrases) or contains_match(query, thank_phrases):
        return {
            "type": "greeting",
            "response": random.choice(responses["thank"]),
            "need_rag": False,
            "original_query": query
        }
    
    # 2. 告别
    if exact_match(query, goodbye_phrases) or contains_match(query, goodbye_phrases):
        return {
            "type": "greeting",
            "response": random.choice(responses["goodbye"]),
            "need_rag": False,
            "original_query": query
        }
    
    # 3. 打招呼
    if exact_match(query, greeting_phrases) or contains_match(query, greeting_phrases):
        return {
            "type": "greeting",
            "response": random.choice(responses["greeting"]),
            "need_rag": False,
            "original_query": query
        }
    
    # 4. 闲聊/测试
    if exact_match(query, chitchat_phrases) or contains_match(query, chitchat_phrases):
        return {
            "type": "greeting",
            "response": random.choice(responses["chitchat"]),
            "need_rag": False,
            "original_query": query
        }
    
    # 5. 人工服务（投诉/纠纷）
    if exact_match(query, human_service_phrases) or contains_match(query, human_service_phrases):
        return {
            "type": "human_service",
            "response": wechat_reply,
            "need_rag": False,
            "original_query": query
        }
    
    # 6. 其他所有问题 → 交给知识库检索
    return {
        "type": "rag_needed",
        "response": "",
        "need_rag": True,
        "original_query": query
    }
