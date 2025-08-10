# 台灣職場對話範例資料庫

CONVERSATION_EXAMPLES = {
    "請假": {
        "預先請假": [
            {
                "scenario": "提前請事假",
                "examples": [
                    """員工：老闆早安，下週三想請假一天
老闆：下週三有什麼事嗎？
員工：家裡有點事要處理，已經約好了
老闆：OK，記得先把工作安排好
員工：好的，我會先處理完，謝謝老闆""",
                    
                    """員工：經理，我下個月5號要請假
員工：那天要去戶政事務所辦些文件
經理：好，那天沒有重要會議吧？
員工：我確認過了，沒有
經理：OK，記得填請假單""",
                ]
            },
            {
                "scenario": "請長假",
                "examples": [
                    """員工：老闆，有件事想跟你討論
員工：我想請下個月15-19號的假
老闆：五天？是有什麼計畫嗎？
員工：家人要一起出國，很久前就規劃了
老闆：那段時間的案子怎麼處理？
員工：我會提前完成，也會請小李協助
老闆：好吧，早點安排交接""",
                ]
            }
        ],
        "緊急請假": [
            {
                "scenario": "家人生病",
                "examples": [
                    """員工：老闆不好意思，今天需要請假
員工：剛接到電話，家人突然送急診
老闆：嚴重嗎？先去處理吧
員工：謝謝，我會儘快處理完回來
老闆：家人要緊，有需要再說""",
                    
                    """員工：經理抱歉，我現在在醫院
員工：小孩發高燒，需要住院觀察
經理：先照顧小孩，工作我先幫你看著
員工：謝謝🙏 穩定了我再回去""",
                ]
            }
        ],
        "病假": [
            {
                "scenario": "身體不適",
                "examples": [
                    """員工：老闆，我今天身體不太舒服
員工：可能需要去看醫生
老闆：是感冒嗎？最近流感很嚴重
員工：應該是，有點發燒
老闆：去看醫生吧，注意休息""",
                    
                    """員工：早安，我昨晚開始上吐下瀉
員工：今天可能無法上班
老闆：食物中毒？要不要去醫院
員工：已經在診所了，醫生說要休息一天
老闆：好好休息，有診斷證明記得補上""",
                ]
            }
        ]
    },
    
    "請示上級": {
        "專案決策": [
            {
                "scenario": "預算申請",
                "examples": [
                    """員工：老闆，關於新專案的預算
員工：廠商報價比預期高了20%
老闆：高多少錢？
員工：大概多15萬
老闆：有比價過嗎？
員工：比過三家，這家品質最穩定
老闆：那就這家吧，品質重要""",
                ]
            }
        ],
        "工作安排": [
            {
                "scenario": "任務優先順序",
                "examples": [
                    """員工：經理，手上有兩個急件
員工：A客戶的案子和B公司的提案
經理：哪個比較急？
員工：都說這週要，但我只能先做一個
經理：先做A客戶的，B公司我去溝通
員工：收到，我專心處理A""",
                ]
            }
        ]
    },
    
    "同事溝通": {
        "請求協助": [
            {
                "scenario": "技術支援",
                "examples": [
                    """同事A：欸，有空嗎？想請教一下
同事B：說吧，什麼事？
同事A：這個API一直報錯，你有遇過嗎？
同事B：我看看...喔這個我上次也卡住
同事B：要加個header，我傳範例給你
同事A：太好了，謝啦！""",
                ]
            }
        ],
        "專案合作": [
            {
                "scenario": "分工討論",
                "examples": [
                    """同事A：下午有空嗎？討論一下專案分工
同事B：OK啊，幾點？
同事A：3點可以嗎？會議室B
同事B：可以，我準備一下資料
同事A：👍""",
                ]
            }
        ]
    },
    
    "客戶應對": {
        "回覆詢問": [
            {
                "scenario": "交期確認",
                "examples": [
                    """客戶：請問訂單什麼時候可以交貨？
員工：您好，讓我確認一下訂單編號
客戶：訂單編號是A12345
員工：查到了，預計下週三可以送達
客戶：可以提前到週二嗎？
員工：我幫您詢問看看，稍後回覆您""",
                ]
            }
        ],
        "處理抱怨": [
            {
                "scenario": "產品問題",
                "examples": [
                    """客戶：你們的產品有問題，用不到一個月就壞了
員工：很抱歉造成您的困擾，可以說明一下狀況嗎？
客戶：就是開關按了沒反應
員工：了解，這確實不應該，我們提供換新服務
員工：麻煩提供購買證明，我馬上安排
客戶：好，我拍照傳給你""",
                ]
            }
        ]
    }
}

# 台灣職場用語特徵
TAIWAN_WORKPLACE_TERMS = {
    "打招呼": {
        "正式": ["您好", "早安", "午安"],
        "一般": ["嗨", "哈囉", "早", "安安"],
        "LINE": ["Hi", "哈囉", "在嗎"]
    },
    "稱呼": {
        "上級": ["老闆", "經理", "[姓]總", "[名字]哥/姐"],
        "同事": ["[名字]", "[英文名]", "[綽號]"],
        "客戶": ["[姓]先生/小姐", "[公司]的[姓]先生", "您"]
    },
    "道歉": {
        "輕微": ["不好意思", "抱歉", "拍謝"],
        "正式": ["很抱歉", "非常抱歉", "深感抱歉"],
        "口語": ["歹勢", "拍謝", "sorry"]
    },
    "感謝": {
        "一般": ["謝謝", "感謝", "謝啦"],
        "正式": ["非常感謝", "十分感謝", "感激不盡"],
        "LINE": ["謝謝", "感恩", "3Q", "👍", "🙏"]
    },
    "確認": {
        "一般": ["OK", "好", "沒問題", "可以"],
        "正式": ["了解", "收到", "知道了", "明白"],
        "LINE": ["OK", "👌", "收到", "Roger", "+1"]
    },
    "結尾": {
        "一般": ["那就這樣", "先這樣", "掰掰"],
        "正式": ["再請您確認", "謝謝您", "祝順心"],
        "LINE": ["👋", "88", "掰", "晚點聊"]
    }
}

# 情境判斷輔助函數
def get_conversation_style(company_culture, relationship, medium):
    """
    根據公司文化、關係親疏、溝通媒介判斷對話風格
    
    Args:
        company_culture: "startup"(新創), "traditional"(傳產), "foreign"(外商)
        relationship: "formal"(正式), "casual"(輕鬆), "close"(親近)
        medium: "line", "email", "face_to_face"
    
    Returns:
        dict: 包含建議的語氣、用詞、表情符號使用等
    """
    style_guide = {
        "tone": "",
        "formality": "",
        "emoji_usage": "",
        "message_length": ""
    }
    
    # 根據公司文化調整
    if company_culture == "startup":
        style_guide["tone"] = "輕鬆直接"
        style_guide["formality"] = "低"
    elif company_culture == "traditional":
        style_guide["tone"] = "禮貌謹慎"
        style_guide["formality"] = "高"
    elif company_culture == "foreign":
        style_guide["tone"] = "專業簡潔"
        style_guide["formality"] = "中"
    
    # 根據溝通媒介調整
    if medium == "line":
        style_guide["emoji_usage"] = "適度使用"
        style_guide["message_length"] = "簡短，可分段"
    elif medium == "email":
        style_guide["emoji_usage"] = "不使用"
        style_guide["message_length"] = "完整但簡潔"
    else:
        style_guide["emoji_usage"] = "不使用"
        style_guide["message_length"] = "自然對話長度"
    
    # 根據關係調整
    if relationship == "close":
        style_guide["formality"] = "低"
    elif relationship == "formal":
        style_guide["formality"] = "高"
    
    return style_guide

# 對話範例查詢函數
def get_example_conversation(category, subcategory=None, scenario=None):
    """
    獲取特定類別的對話範例
    
    Args:
        category: 主類別（如 "請假", "請示上級" 等）
        subcategory: 子類別（如 "預先請假", "緊急請假" 等）
        scenario: 具體情境（如 "提前請事假", "家人生病" 等）
    
    Returns:
        list: 相關的對話範例列表
    """
    if category not in CONVERSATION_EXAMPLES:
        return []
    
    examples = []
    category_data = CONVERSATION_EXAMPLES[category]
    
    if subcategory and subcategory in category_data:
        subcategory_data = category_data[subcategory]
        for item in subcategory_data:
            if scenario and item["scenario"] == scenario:
                examples.extend(item["examples"])
            elif not scenario:
                examples.extend(item["examples"])
    elif not subcategory:
        # 返回該類別下所有範例
        for subcat_data in category_data.values():
            for item in subcat_data:
                examples.extend(item["examples"])
    
    return examples