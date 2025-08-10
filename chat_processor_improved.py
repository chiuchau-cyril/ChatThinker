import os
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

class ChatProcessor:
    def __init__(self, session_manager=None):
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-3.5-turbo",
            openai_api_key=os.getenv('OPENAI_API_KEY')
        )
        self.session_manager = session_manager
    
    def generate_conversation(self, session_data, user_id=None):
        prompt_template = ChatPromptTemplate.from_template("""
        你是一個台灣職場對話專家，請生成符合真實情境的對話內容。

        重要原則：
        1. 使用台灣職場真實用語，避免過度使用敬語（不要太多「您」）
        2. 簡潔有力，像真的 LINE 或面對面對話
        3. 包含必要細節讓對話可信（具體日期、原因等）
        4. 考慮對話媒介特性（LINE 會分段傳訊息、面對面會更口語）
        5. 符合台灣文化（適度使用「不好意思」「謝謝」，但不要太客套）

        對話資訊：
        說話者身份：{user_identity}
        對話對象：{target_identity}
        對話情境：{context}
        過去對話紀錄：{past_conversation}

        生成要求：
        - 第一句要能引起注意但不唐突
        - 要有具體理由（但注意隱私）
        - 預想對方可能的疑問
        - 結尾恰當，不卑不亢
        - 如果是 LINE 對話，可以適度使用表情符號（🙏😅）

        錯誤示範：
        ❌ "老闆，我想跟您請假" （太正式）
        ❌ "有急事需要處理" （太模糊）
        ❌ "非常感謝您的理解與支持" （太官腔）

        正確示範：
        ✅ "老闆早安，明天想請假一天"
        ✅ "家裡有點急事，長輩需要陪同就醫"
        ✅ "謝謝老闆" 或 "感謝🙏"

        請生成符合以上要求的對話（使用繁體中文）：
        """)
        
        chain = prompt_template | self.llm
        
        last_prompt = {
            'user_identity': session_data.get('user_identity', ''),
            'target_identity': session_data.get('target_identity', ''),
            'context': session_data.get('context', ''),
            'past_conversation': session_data.get('past_conversation', '無')
        }
        
        if self.session_manager and user_id:
            self.session_manager.save_last_prompt(user_id, last_prompt)
        
        result = chain.invoke(last_prompt)
        return result.content.strip()
    
    def polish_conversation(self, session_data, draft, user_id=None):
        prompt_template = ChatPromptTemplate.from_template("""
        你是一個台灣職場對話專家，請優化對話草稿，使其更符合真實情境。

        檢查重點：
        1. 是否太冗長？（LINE/口語對話通常很簡短）
        2. 是否太正式？（同事間不會用太多敬語）
        3. 有沒有具體細節？（什麼事、哪一天、怎麼安排）
        4. 語氣是否自然？（符合說話者身份）
        5. 是否符合台灣職場文化？

        對話資訊：
        說話者身份：{user_identity}
        對話對象：{target_identity}
        對話情境：{context}
        過去對話紀錄：{past_conversation}

        使用者的對話草稿：
        {draft}

        優化方向：
        1. 簡化冗餘用語（例：我想要請您... → 想請假）
        2. 調整過度正式的稱謂（您 → 你，視關係而定）
        3. 加入必要細節（模糊 → 具體）
        4. 保持自然語氣（書面語 → 口語）
        5. 適度加入台灣用語（OK、不好意思、謝謝）
        6. LINE 對話可適度使用表情符號

        請提供優化後的對話（使用繁體中文）：
        """)
        
        chain = prompt_template | self.llm
        
        last_prompt = {
            'user_identity': session_data.get('user_identity', ''),
            'target_identity': session_data.get('target_identity', ''),
            'context': session_data.get('context', ''),
            'past_conversation': session_data.get('past_conversation', '無'),
            'draft': draft
        }
        
        if self.session_manager and user_id:
            self.session_manager.save_last_prompt(user_id, last_prompt)
        
        result = chain.invoke(last_prompt)
        return result.content.strip()
    
    def generate_more(self, last_prompt):
        if not last_prompt:
            return "沒有找到之前的對話記錄"
        
        if 'draft' in last_prompt:
            prompt_template = ChatPromptTemplate.from_template("""
            請根據相同資訊，提供另一個版本的對話，但要有不同的表達風格。

            風格選項：
            1. 更直接簡潔版
            2. 稍微委婉版
            3. 加入更多細節版
            4. 不同開場方式版

            對話資訊：
            說話者身份：{user_identity}
            對話對象：{target_identity}
            對話情境：{context}
            過去對話紀錄：{past_conversation}
            
            原始草稿：{draft}
            
            請提供一個不同風格但同樣真實自然的對話版本（使用繁體中文）：
            """)
        else:
            prompt_template = ChatPromptTemplate.from_template("""
            請根據相同資訊，生成另一個版本的對話，採用不同的表達方式。

            這次可以嘗試：
            1. 不同的開場白
            2. 不同的說明方式
            3. 不同的語氣（但仍要得體）
            4. 不同的細節程度

            對話資訊：
            說話者身份：{user_identity}
            對話對象：{target_identity}
            對話情境：{context}
            過去對話紀錄：{past_conversation}
            
            請生成一段不同但同樣符合台灣職場文化的對話（使用繁體中文）：
            """)
        
        chain = prompt_template | self.llm
        result = chain.invoke(last_prompt)
        return result.content.strip()