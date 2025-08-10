import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage, QuickReply, QuickReplyButton, MessageAction
from dotenv import load_dotenv
from session_manager import SessionManager
from chat_processor import ChatProcessor
from conversation_examples import get_example_conversation

load_dotenv()

app = Flask(__name__)

line_bot_api = LineBotApi(os.getenv('LINE_CHANNEL_ACCESS_TOKEN'))
handler = WebhookHandler(os.getenv('LINE_CHANNEL_SECRET'))

session_manager = SessionManager()
chat_processor = ChatProcessor(session_manager)

# 預設情境選項
SCENARIO_CATEGORIES = {
    "職場": ["請假", "請示上級", "同事溝通", "會議討論"],
    "客戶": ["詢問回覆", "問題處理", "報價討論", "售後服務"],
    "生活": ["朋友聊天", "家人溝通", "約時間", "借東西"],
    "其他": ["自訂情境"]
}

# 公司文化類型
COMPANY_CULTURES = {
    "新創": "輕鬆、直接、彈性",
    "傳產": "正式、階層、傳統",
    "外商": "專業、效率、國際化",
    "一般": "中等正式度"
}

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    
    return 'OK'

def create_quick_reply(options):
    """建立快速回覆按鈕"""
    items = []
    for option in options:
        items.append(
            QuickReplyButton(
                action=MessageAction(label=option[:20], text=option)
            )
        )
    return QuickReply(items=items[:13])  # LINE 限制最多 13 個按鈕

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_id = event.source.user_id
    user_message = event.message.text
    
    if user_message == '/new':
        session_manager.clear_session(user_id)
        session_manager.set_state(user_id, 'awaiting_scenario_category')
        
        # 建立情境類別選項
        categories = list(SCENARIO_CATEGORIES.keys())
        quick_reply = create_quick_reply(categories)
        
        reply_text = "🎯 開始新的對話！\n\n請選擇對話類別："
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=reply_text, quick_reply=quick_reply)
        )
        return
    
    elif user_message == '/more':
        last_prompt = session_manager.get_last_prompt(user_id)
        if last_prompt:
            reply_text = chat_processor.generate_more(last_prompt)
        else:
            reply_text = "沒有找到之前的對話內容。請先開始一個新的對話（輸入 /new）"
    
    elif user_message == '/example':
        # 顯示範例對話
        example = get_example_conversation("請假", "預先請假")
        if example:
            reply_text = "📝 範例對話：\n\n" + example[0]
        else:
            reply_text = "暫無範例"
    
    elif user_message == '/help':
        reply_text = """💡 使用說明：

/new - 開始新對話
/more - 生成更多版本
/example - 查看對話範例
/help - 顯示說明

🔸 小技巧：
1. 選擇符合的情境類別
2. 簡短描述你的身份
3. 說明對話對象關係
4. 可參考範例修改"""
    
    else:
        current_state = session_manager.get_state(user_id)
        
        if current_state is None:
            reply_text = """👋 歡迎使用 ChatThinker！

我能幫你生成適合台灣職場的對話內容

請輸入：
/new - 開始新對話
/help - 查看說明"""
        
        elif current_state == 'awaiting_scenario_category':
            if user_message in SCENARIO_CATEGORIES:
                session_manager.set_scenario_category(user_id, user_message)
                scenarios = SCENARIO_CATEGORIES[user_message]
                
                if user_message == "其他":
                    session_manager.set_state(user_id, 'awaiting_custom_scenario')
                    reply_text = "請描述你的對話情境："
                else:
                    session_manager.set_state(user_id, 'awaiting_scenario')
                    quick_reply = create_quick_reply(scenarios)
                    reply_text = f"你選擇了：{user_message}\n\n請選擇具體情境："
                    line_bot_api.reply_message(
                        event.reply_token,
                        TextSendMessage(text=reply_text, quick_reply=quick_reply)
                    )
                    return
            else:
                reply_text = "請從選項中選擇一個類別"
        
        elif current_state == 'awaiting_scenario':
            session_manager.set_context(user_id, user_message)
            session_manager.set_state(user_id, 'awaiting_company_culture')
            
            cultures = list(COMPANY_CULTURES.keys())
            quick_reply = create_quick_reply(cultures)
            reply_text = "請選擇你的公司文化類型："
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=reply_text, quick_reply=quick_reply)
            )
            return
        
        elif current_state == 'awaiting_custom_scenario':
            session_manager.set_context(user_id, user_message)
            session_manager.set_state(user_id, 'awaiting_company_culture')
            
            cultures = list(COMPANY_CULTURES.keys())
            quick_reply = create_quick_reply(cultures)
            reply_text = "請選擇你的公司文化類型："
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=reply_text, quick_reply=quick_reply)
            )
            return
        
        elif current_state == 'awaiting_company_culture':
            if user_message in COMPANY_CULTURES:
                session_manager.set_company_culture(user_id, user_message)
                session_manager.set_state(user_id, 'awaiting_user_identity')
                reply_text = f"公司文化：{user_message}（{COMPANY_CULTURES[user_message]}）\n\n請簡短描述你的身份：\n例如：新進員工、部門主管、業務"
            else:
                reply_text = "請從選項中選擇公司文化類型"
        
        elif current_state == 'awaiting_user_identity':
            session_manager.set_user_identity(user_id, user_message)
            session_manager.set_state(user_id, 'awaiting_target_identity')
            
            # 提供常見對象選項
            common_targets = ["直屬主管", "老闆", "同事", "客戶", "下屬", "其他"]
            quick_reply = create_quick_reply(common_targets)
            reply_text = f"你的身份：{user_message}\n\n請選擇或輸入對話對象："
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=reply_text, quick_reply=quick_reply)
            )
            return
        
        elif current_state == 'awaiting_target_identity':
            session_manager.set_target_identity(user_id, user_message)
            session_manager.set_state(user_id, 'awaiting_communication_medium')
            
            mediums = ["LINE", "面對面", "電話", "Email"]
            quick_reply = create_quick_reply(mediums)
            reply_text = f"對話對象：{user_message}\n\n請選擇溝通方式："
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=reply_text, quick_reply=quick_reply)
            )
            return
        
        elif current_state == 'awaiting_communication_medium':
            session_manager.set_communication_medium(user_id, user_message)
            session_manager.set_state(user_id, 'awaiting_additional_info')
            reply_text = "有其他補充資訊嗎？\n（例如：明天請假、下週的會議）\n\n如果沒有，請輸入「無」"
        
        elif current_state == 'awaiting_additional_info':
            if user_message != "無":
                # 將補充資訊加入 context
                current_context = session_manager.get_context(user_id)
                session_manager.set_context(user_id, f"{current_context}，{user_message}")
            
            session_manager.set_state(user_id, 'awaiting_mode_selection')
            
            modes = ["生成對話", "潤飾草稿", "看範例"]
            quick_reply = create_quick_reply(modes)
            reply_text = "資訊收集完成！\n\n請選擇："
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=reply_text, quick_reply=quick_reply)
            )
            return
        
        elif current_state == 'awaiting_mode_selection':
            if user_message == '生成對話':
                session_data = session_manager.get_session_data(user_id)
                # 加入公司文化和溝通媒介資訊
                enhanced_context = f"{session_data.get('context', '')}（{session_data.get('company_culture', '一般')}公司文化，透過{session_data.get('communication_medium', 'LINE')}）"
                session_data['context'] = enhanced_context
                
                reply_text = "🤖 生成中...\n\n" + chat_processor.generate_conversation(session_data, user_id)
                session_manager.set_state(user_id, 'conversation_complete')
                
                # 加入後續選項
                reply_text += "\n\n---\n輸入 /more 生成其他版本"
                
            elif user_message == '潤飾草稿':
                session_manager.set_state(user_id, 'awaiting_draft')
                reply_text = "請貼上你的對話草稿，我會幫你優化："
                
            elif user_message == '看範例':
                category = session_manager.get_scenario_category(user_id)
                context = session_manager.get_context(user_id)
                examples = get_example_conversation(category, None, context)
                
                if examples:
                    reply_text = f"📝 相關範例：\n\n{examples[0]}\n\n---\n請選擇「生成對話」或「潤飾草稿」"
                    session_manager.set_state(user_id, 'awaiting_mode_selection')
                else:
                    reply_text = "暫無相關範例\n\n請選擇「生成對話」或「潤飾草稿」"
            else:
                reply_text = "請選擇「生成對話」、「潤飾草稿」或「看範例」"
        
        elif current_state == 'awaiting_draft':
            session_data = session_manager.get_session_data(user_id)
            # 加入文化和媒介資訊
            enhanced_context = f"{session_data.get('context', '')}（{session_data.get('company_culture', '一般')}公司文化，透過{session_data.get('communication_medium', 'LINE')}）"
            session_data['context'] = enhanced_context
            
            reply_text = "✨ 優化結果：\n\n" + chat_processor.polish_conversation(session_data, user_message, user_id)
            session_manager.set_state(user_id, 'conversation_complete')
            
            reply_text += "\n\n---\n輸入 /more 生成其他版本"
        
        elif current_state == 'conversation_complete':
            reply_text = """✅ 對話已完成！

你可以：
- 輸入 /more 生成更多版本
- 輸入 /new 開始新對話
- 直接複製使用對話內容"""
        
        else:
            reply_text = "系統錯誤，請輸入 /new 重新開始"
    
    # 一般文字訊息回覆（沒有快速回覆按鈕）
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )

if __name__ == "__main__":
    app.run(debug=False, port=5000)