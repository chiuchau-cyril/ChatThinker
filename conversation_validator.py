import re
from typing import Dict, List, Tuple

class ConversationValidator:
    """對話真實性檢查器"""
    
    def __init__(self):
        # 過度正式用語檢查
        self.overly_formal_phrases = [
            "非常感謝您", "深感抱歉", "敬請", "懇請", "不勝感激",
            "萬分", "務必", "謹此", "特此", "敬祝", "順頌"
        ]
        
        # 台灣常見口語表達
        self.natural_phrases = [
            "不好意思", "謝謝", "OK", "沒問題", "好的",
            "收到", "了解", "謝啦", "拍謝", "歹勢"
        ]
        
        # 檢查規則
        self.validation_rules = {
            "length": self._check_message_length,
            "formality": self._check_formality_level,
            "specificity": self._check_specificity,
            "line_features": self._check_line_features,
            "natural_flow": self._check_natural_flow
        }
    
    def validate_conversation(self, 
                            conversation: str, 
                            context: Dict[str, str],
                            medium: str = "line") -> Dict[str, any]:
        """
        驗證對話的真實性
        
        Args:
            conversation: 要檢查的對話內容
            context: 包含 user_identity, target_identity, scenario 等資訊
            medium: 溝通媒介 (line, email, face_to_face)
            
        Returns:
            dict: 包含檢查結果和改進建議
        """
        results = {
            "score": 100,  # 起始分數
            "issues": [],
            "suggestions": [],
            "passed": True
        }
        
        # 執行各項檢查
        for rule_name, rule_func in self.validation_rules.items():
            rule_result = rule_func(conversation, context, medium)
            if not rule_result["passed"]:
                results["score"] -= rule_result["penalty"]
                results["issues"].append(rule_result["issue"])
                results["suggestions"].append(rule_result["suggestion"])
        
        # 根據媒介調整評分標準
        if medium == "line":
            results = self._adjust_for_line(results, conversation)
        
        results["passed"] = results["score"] >= 70
        return results
    
    def _check_message_length(self, conversation: str, context: Dict, medium: str) -> Dict:
        """檢查訊息長度是否合理"""
        lines = conversation.strip().split('\n')
        avg_length = sum(len(line) for line in lines) / len(lines)
        
        if medium == "line" and avg_length > 50:
            return {
                "passed": False,
                "penalty": 10,
                "issue": "LINE 訊息過長",
                "suggestion": "將長訊息分成多個短訊息發送"
            }
        elif medium == "face_to_face" and avg_length < 10:
            return {
                "passed": False,
                "penalty": 10,
                "issue": "對話過於簡短",
                "suggestion": "面對面對話可以更自然完整一些"
            }
        
        return {"passed": True, "penalty": 0}
    
    def _check_formality_level(self, conversation: str, context: Dict, medium: str) -> Dict:
        """檢查正式程度是否適當"""
        overly_formal_count = sum(1 for phrase in self.overly_formal_phrases 
                                 if phrase in conversation)
        
        # 根據對話對象調整標準
        target = context.get("target_identity", "")
        if "老闆" in target or "主管" in target or "經理" in target:
            threshold = 2  # 對上級可以稍微正式
        else:
            threshold = 1  # 對同事或一般對象不要太正式
        
        if overly_formal_count > threshold:
            return {
                "passed": False,
                "penalty": 15,
                "issue": "用語過於正式官腔",
                "suggestion": f"減少使用過度正式的詞彙，如：{', '.join(self.overly_formal_phrases[:3])}"
            }
        
        # 檢查是否過度使用「您」
        nin_count = conversation.count("您")
        if nin_count > 3:
            return {
                "passed": False,
                "penalty": 10,
                "issue": "過度使用敬語「您」",
                "suggestion": "台灣職場除非特別正式場合，一般用「你」即可"
            }
        
        return {"passed": True, "penalty": 0}
    
    def _check_specificity(self, conversation: str, context: Dict, medium: str) -> Dict:
        """檢查是否有具體細節"""
        vague_phrases = ["有事", "有點事", "一些事情", "處理一下", "弄一下"]
        scenario = context.get("scenario", "")
        
        # 某些情境需要具體說明
        needs_specifics = ["請假", "申請", "報告", "說明"]
        if any(keyword in scenario for keyword in needs_specifics):
            has_vague = any(phrase in conversation for phrase in vague_phrases)
            has_specifics = any(keyword in conversation for keyword in 
                              ["天", "號", "因為", "需要", "明天", "下週", "這週"])
            
            if has_vague and not has_specifics:
                return {
                    "passed": False,
                    "penalty": 20,
                    "issue": "缺乏具體細節",
                    "suggestion": "加入具體時間、原因等細節，如「下週三」、「家裡有事」"
                }
        
        return {"passed": True, "penalty": 0}
    
    def _check_line_features(self, conversation: str, context: Dict, medium: str) -> Dict:
        """檢查 LINE 特色（僅在 LINE 媒介時）"""
        if medium != "line":
            return {"passed": True, "penalty": 0}
        
        lines = conversation.strip().split('\n')
        
        # 檢查是否有分段（模擬 LINE 的多則訊息）
        speaker_changes = 0
        last_speaker = None
        for line in lines:
            if "：" in line:
                speaker = line.split("：")[0]
                if speaker != last_speaker:
                    speaker_changes += 1
                    last_speaker = speaker
        
        # 檢查表情符號使用（不要過度）
        emoji_pattern = r'[😀-🏿👍🙏💪🎉❤️✨💯🔥⭐️👌✅❌]'
        emoji_count = len(re.findall(emoji_pattern, conversation))
        
        if emoji_count > 5:
            return {
                "passed": False,
                "penalty": 5,
                "issue": "表情符號使用過度",
                "suggestion": "適度使用表情符號，每段對話 1-2 個即可"
            }
        
        return {"passed": True, "penalty": 0}
    
    def _check_natural_flow(self, conversation: str, context: Dict, medium: str) -> Dict:
        """檢查對話流程是否自然"""
        lines = [line for line in conversation.strip().split('\n') if line]
        
        # 檢查是否有不自然的話語順序
        if len(lines) < 2:
            return {"passed": True, "penalty": 0}
        
        # 檢查開場是否自然
        first_line = lines[0]
        if "：" in first_line:
            first_message = first_line.split("：", 1)[1].strip()
            
            # 不自然的開場
            unnatural_openings = ["我想要", "我需要", "請問可以", "是否能夠"]
            if any(opening in first_message for opening in unnatural_openings):
                return {
                    "passed": False,
                    "penalty": 10,
                    "issue": "開場過於生硬",
                    "suggestion": "使用更自然的開場，如「老闆早」、「嗨」、「在嗎」"
                }
        
        return {"passed": True, "penalty": 0}
    
    def _adjust_for_line(self, results: Dict, conversation: str) -> Dict:
        """針對 LINE 媒介的特殊調整"""
        # LINE 對話應該要簡潔、分段
        lines = conversation.strip().split('\n')
        
        # 加分項目
        bonus_features = {
            "has_greeting": any(greeting in conversation for greeting in ["早", "嗨", "哈囉"]),
            "has_emoji": bool(re.search(r'[😀-🏿👍🙏]', conversation)),
            "proper_segments": len(lines) > 2 and all(len(line) < 50 for line in lines)
        }
        
        bonus_score = sum(5 for feature, exists in bonus_features.items() if exists)
        results["score"] = min(100, results["score"] + bonus_score)
        
        return results
    
    def get_improvement_suggestions(self, conversation: str, validation_results: Dict) -> List[str]:
        """根據驗證結果提供具體的改進建議"""
        suggestions = validation_results["suggestions"].copy()
        
        # 額外的改進建議
        if validation_results["score"] < 70:
            suggestions.append("參考對話範例庫中的真實案例")
            suggestions.append("考慮使用更口語化的表達方式")
        
        return suggestions
    
    def compare_conversations(self, original: str, improved: str, context: Dict) -> Dict:
        """比較兩個版本的對話"""
        original_results = self.validate_conversation(original, context)
        improved_results = self.validate_conversation(improved, context)
        
        comparison = {
            "score_improvement": improved_results["score"] - original_results["score"],
            "fixed_issues": [issue for issue in original_results["issues"] 
                           if issue not in improved_results["issues"]],
            "remaining_issues": improved_results["issues"],
            "recommendation": "採用改進版" if improved_results["score"] > original_results["score"] 
                            else "保留原版"
        }
        
        return comparison