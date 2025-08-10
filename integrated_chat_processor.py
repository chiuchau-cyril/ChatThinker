import os
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from conversation_examples import get_example_conversation, get_conversation_style
from conversation_validator import ConversationValidator

load_dotenv()

class IntegratedChatProcessor:
    """整合所有優化功能的對話處理器"""
    
    def __init__(self, session_manager=None):
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-3.5-turbo",
            openai_api_key=os.getenv('OPENAI_API_KEY')
        )
        self.session_manager = session_manager
        self.validator = ConversationValidator()
    
    def generate_conversation(self, session_data, user_id=None):
        # 取得相關範例
        category = session_data.get('scenario_category', '')
        context = session_data.get('context', '')
        examples = get_example_conversation(category, None, context)
        example_text = examples[0] if examples else "無相關範例"
        
        # 取得對話風格建議
        company_culture = session_data.get('company_culture', '一般')
        relationship = self._determine_relationship(session_data)
        medium = session_data.get('communication_medium', 'LINE').lower()
        style_guide = get_conversation_style(company_culture, relationship, medium)
        
        # 增強的 prompt 模板
        prompt_template = ChatPromptTemplate.from_template("""
        你是一個台灣職場對話專家，請生成符合真實情境的對話內容。

        重要原則：
        1. 使用台灣職場真實用語，避免過度使用敬語（不要太多「您」）
        2. 簡潔有力，像真的 {communication_medium} 對話
        3. 包含必要細節讓對話可信（具體日期、原因等）
        4. 符合 {company_culture} 公司文化的溝通風格
        5. 適度使用台灣用語（不好意思、謝謝、OK）

        對話資訊：
        - 說話者身份：{user_identity}
        - 對話對象：{target_identity}
        - 對話情境：{context}
        - 公司文化：{company_culture}（{culture_description}）
        - 溝通媒介：{communication_medium}
        - 過去對話紀錄：{past_conversation}

        風格指引：
        - 語氣：{tone}
        - 正式程度：{formality}
        - 表情符號：{emoji_usage}
        - 訊息長度：{message_length}

        參考範例：
        {example}

        生成要求：
        - 第一句要能引起注意但不唐突
        - 要有具體理由（但注意隱私）
        - 預想對方可能的疑問
        - 結尾恰當，不卑不亢
        
        請生成符合以上要求的對話（使用繁體中文）：
        """)
        
        # 準備參數
        culture_descriptions = {
            "新創": "輕鬆、直接、彈性",
            "傳產": "正式、階層、傳統",
            "外商": "專業、效率、國際化",
            "一般": "中等正式度"
        }
        
        chain = prompt_template | self.llm
        
        last_prompt = {
            'user_identity': session_data.get('user_identity', ''),
            'target_identity': session_data.get('target_identity', ''),
            'context': session_data.get('context', ''),
            'past_conversation': session_data.get('past_conversation', '無'),
            'company_culture': company_culture,
            'culture_description': culture_descriptions.get(company_culture, '中等正式度'),
            'communication_medium': session_data.get('communication_medium', 'LINE'),
            'tone': style_guide['tone'],
            'formality': style_guide['formality'],
            'emoji_usage': style_guide['emoji_usage'],
            'message_length': style_guide['message_length'],
            'example': example_text
        }
        
        if self.session_manager and user_id:
            self.session_manager.save_last_prompt(user_id, last_prompt)
        
        # 生成對話
        result = chain.invoke(last_prompt)
        generated_conversation = result.content.strip()
        
        # 驗證對話真實性
        validation_results = self.validator.validate_conversation(
            generated_conversation, 
            session_data,
            medium
        )
        
        # 如果驗證分數太低，重新生成
        if validation_results['score'] < 70:
            # 加入改進建議到 prompt
            last_prompt['improvement_hints'] = '\n'.join(validation_results['suggestions'])
            result = chain.invoke(last_prompt)
            generated_conversation = result.content.strip()
        
        # 儲存到歷史記錄
        if self.session_manager and user_id:
            self.session_manager.add_conversation_history(user_id, generated_conversation)
        
        return generated_conversation
    
    def polish_conversation(self, session_data, draft, user_id=None):
        # 先驗證原始草稿
        medium = session_data.get('communication_medium', 'LINE').lower()
        validation_results = self.validator.validate_conversation(draft, session_data, medium)
        
        # 取得改進建議
        suggestions = self.validator.get_improvement_suggestions(draft, validation_results)
        
        # 取得風格指引
        company_culture = session_data.get('company_culture', '一般')
        relationship = self._determine_relationship(session_data)
        style_guide = get_conversation_style(company_culture, relationship, medium)
        
        prompt_template = ChatPromptTemplate.from_template("""
        你是一個台灣職場對話專家，請優化對話草稿，使其更符合真實情境。

        檢查重點：
        1. 是否太冗長？（{communication_medium} 對話通常很簡短）
        2. 是否太正式？（同事間不會用太多敬語）
        3. 有沒有具體細節？（什麼事、哪一天、怎麼安排）
        4. 語氣是否自然？（符合說話者身份）
        5. 是否符合 {company_culture} 公司文化？

        對話資訊：
        - 說話者身份：{user_identity}
        - 對話對象：{target_identity}
        - 對話情境：{context}
        - 公司文化：{company_culture}
        - 溝通媒介：{communication_medium}

        原始草稿的問題：
        {validation_issues}

        改進建議：
        {improvement_suggestions}

        使用者的對話草稿：
        {draft}

        請根據以上分析，提供優化後的對話（使用繁體中文）：
        """)
        
        chain = prompt_template | self.llm
        
        last_prompt = {
            'user_identity': session_data.get('user_identity', ''),
            'target_identity': session_data.get('target_identity', ''),
            'context': session_data.get('context', ''),
            'past_conversation': session_data.get('past_conversation', '無'),
            'company_culture': company_culture,
            'communication_medium': session_data.get('communication_medium', 'LINE'),
            'validation_issues': '\n'.join(validation_results['issues']) if validation_results['issues'] else '無明顯問題',
            'improvement_suggestions': '\n'.join(suggestions),
            'draft': draft
        }
        
        if self.session_manager and user_id:
            self.session_manager.save_last_prompt(user_id, last_prompt)
        
        result = chain.invoke(last_prompt)
        polished_conversation = result.content.strip()
        
        # 比較改進前後
        comparison = self.validator.compare_conversations(draft, polished_conversation, session_data)
        
        # 如果改進版本更好，返回改進版；否則返回原版並說明
        if comparison['recommendation'] == "採用改進版":
            return polished_conversation
        else:
            return f"{draft}\n\n（原版已經很好，無需大幅修改）"
    
    def generate_more(self, last_prompt):
        if not last_prompt:
            return "沒有找到之前的對話記錄"
        
        # 加入變化指引
        variations = [
            "使用不同的開場白",
            "改變說明的詳細程度", 
            "調整語氣（更輕鬆或更正式）",
            "使用不同的結尾方式"
        ]
        
        import random
        variation_hint = random.choice(variations)
        
        if 'draft' in last_prompt:
            prompt_template = ChatPromptTemplate.from_template("""
            請根據相同資訊，提供另一個版本的對話。

            這次請嘗試：{variation_hint}

            對話資訊：
            說話者身份：{user_identity}
            對話對象：{target_identity}
            對話情境：{context}
            公司文化：{company_culture}
            溝通媒介：{communication_medium}
            過去對話紀錄：{past_conversation}
            
            原始草稿：{draft}
            
            請提供一個不同風格但同樣真實自然的對話版本（使用繁體中文）：
            """)
        else:
            prompt_template = ChatPromptTemplate.from_template("""
            請根據相同資訊，生成另一個版本的對話。

            這次請嘗試：{variation_hint}

            對話資訊：
            說話者身份：{user_identity}
            對話對象：{target_identity}
            對話情境：{context}
            公司文化：{company_culture}
            溝通媒介：{communication_medium}
            過去對話紀錄：{past_conversation}
            
            請生成一段不同但同樣符合台灣職場文化的對話（使用繁體中文）：
            """)
        
        # 加入變化提示
        last_prompt['variation_hint'] = variation_hint
        
        chain = prompt_template | self.llm
        result = chain.invoke(last_prompt)
        return result.content.strip()
    
    def _determine_relationship(self, session_data):
        """根據身份判斷關係親疏"""
        target = session_data.get('target_identity', '').lower()
        
        if any(word in target for word in ['老闆', '主管', '經理', '總監', 'ceo']):
            return 'formal'
        elif any(word in target for word in ['同事', '同學', '朋友']):
            return 'casual'
        elif any(word in target for word in ['客戶', '廠商', '合作']):
            return 'formal'
        else:
            return 'casual'