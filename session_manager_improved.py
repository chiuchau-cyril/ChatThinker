import os
import json
import redis
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

class SessionManager:
    def __init__(self):
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.session_ttl = 3600 * 24  # 24 hours
    
    def _get_session_key(self, user_id):
        return f"session:{user_id}"
    
    def _get_prompt_key(self, user_id):
        return f"prompt:{user_id}"
    
    def get_session_data(self, user_id):
        key = self._get_session_key(user_id)
        data = self.redis_client.get(key)
        if data:
            return json.loads(data)
        return {}
    
    def set_session_data(self, user_id, data):
        key = self._get_session_key(user_id)
        self.redis_client.setex(key, self.session_ttl, json.dumps(data))
    
    def get_state(self, user_id):
        data = self.get_session_data(user_id)
        return data.get('state')
    
    def set_state(self, user_id, state):
        data = self.get_session_data(user_id)
        data['state'] = state
        self.set_session_data(user_id, data)
    
    def set_user_identity(self, user_id, identity):
        data = self.get_session_data(user_id)
        data['user_identity'] = identity
        self.set_session_data(user_id, data)
    
    def set_target_identity(self, user_id, target):
        data = self.get_session_data(user_id)
        data['target_identity'] = target
        self.set_session_data(user_id, data)
    
    def set_context(self, user_id, context):
        data = self.get_session_data(user_id)
        data['context'] = context
        self.set_session_data(user_id, data)
    
    def get_context(self, user_id):
        data = self.get_session_data(user_id)
        return data.get('context', '')
    
    def set_past_conversation(self, user_id, conversation):
        data = self.get_session_data(user_id)
        data['past_conversation'] = conversation
        self.set_session_data(user_id, data)
    
    # 新增方法：設定情境類別
    def set_scenario_category(self, user_id, category):
        data = self.get_session_data(user_id)
        data['scenario_category'] = category
        self.set_session_data(user_id, data)
    
    def get_scenario_category(self, user_id):
        data = self.get_session_data(user_id)
        return data.get('scenario_category', '')
    
    # 新增方法：設定公司文化
    def set_company_culture(self, user_id, culture):
        data = self.get_session_data(user_id)
        data['company_culture'] = culture
        self.set_session_data(user_id, data)
    
    def get_company_culture(self, user_id):
        data = self.get_session_data(user_id)
        return data.get('company_culture', '一般')
    
    # 新增方法：設定溝通媒介
    def set_communication_medium(self, user_id, medium):
        data = self.get_session_data(user_id)
        data['communication_medium'] = medium
        self.set_session_data(user_id, data)
    
    def get_communication_medium(self, user_id):
        data = self.get_session_data(user_id)
        return data.get('communication_medium', 'LINE')
    
    # 新增方法：儲存對話歷史
    def add_conversation_history(self, user_id, conversation):
        key = f"history:{user_id}"
        history = self.redis_client.get(key)
        if history:
            history = json.loads(history)
        else:
            history = []
        
        history.append({
            'timestamp': datetime.now().isoformat(),
            'conversation': conversation,
            'context': self.get_session_data(user_id)
        })
        
        # 只保留最近 10 筆
        if len(history) > 10:
            history = history[-10:]
        
        self.redis_client.setex(key, self.session_ttl, json.dumps(history))
    
    def get_conversation_history(self, user_id):
        key = f"history:{user_id}"
        history = self.redis_client.get(key)
        if history:
            return json.loads(history)
        return []
    
    def clear_session(self, user_id):
        session_key = self._get_session_key(user_id)
        prompt_key = self._get_prompt_key(user_id)
        self.redis_client.delete(session_key)
        self.redis_client.delete(prompt_key)
        # 保留歷史記錄
    
    def save_last_prompt(self, user_id, prompt):
        key = self._get_prompt_key(user_id)
        self.redis_client.setex(key, self.session_ttl, json.dumps(prompt))
    
    def get_last_prompt(self, user_id):
        key = self._get_prompt_key(user_id)
        data = self.redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    
    # 新增方法：取得會話統計
    def get_session_stats(self, user_id):
        history = self.get_conversation_history(user_id)
        stats = {
            'total_conversations': len(history),
            'common_scenarios': {},
            'common_targets': {}
        }
        
        for item in history:
            context = item.get('context', {})
            scenario = context.get('scenario_category', 'unknown')
            target = context.get('target_identity', 'unknown')
            
            stats['common_scenarios'][scenario] = stats['common_scenarios'].get(scenario, 0) + 1
            stats['common_targets'][target] = stats['common_targets'].get(target, 0) + 1
        
        return stats