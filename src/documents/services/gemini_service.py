import os
import json
import google.generativeai as genai
from typing import Dict, Any

class GeminiService:
    def __init__(self):
        # Configure Gemini API Key from environment variables
        api_key = os.environ.get("GEMINI_API_KEY", "")
        genai.configure(api_key=api_key)
        
        # We need the flash model with a system instruction
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction="你是一位大專院校的行政秘書，請將輸入內容轉換為標準公文，必須包含主旨與說明。請強制回傳 JSON 格式，必須包含 'subject' (字串) 與 'descriptions' (字串陣列) 兩個屬性。",
            generation_config={"response_mime_type": "application/json"}
        )

    def generate_official_document(self, plain_text: str) -> Dict[str, Any]:
        """
        接收一段白話文字串，呼叫 Gemini API，轉換成公文的 JSON 格式。
        """
        if not plain_text.strip():
            raise ValueError("輸入內容不能為空")
            
        try:
            response = self.model.generate_content(plain_text)
            
            # The response should be a valid JSON string due to generation_config
            result_text = response.text
            
            # Parse JSON safely
            document_data = json.loads(result_text)
            
            # Basic validation
            if "subject" not in document_data or "descriptions" not in document_data:
                raise ValueError("AI 回傳的 JSON 格式缺少必要的 'subject' 或 'descriptions' 欄位")
                
            return document_data
            
        except json.JSONDecodeError as e:
            # Fallback if the AI returned markdown wrapped JSON occasionally
            try:
                # Try to clean up markdown code blocks if any
                clean_text = result_text.replace("```json", "").replace("```", "").strip()
                document_data = json.loads(clean_text)
                return document_data
            except Exception:
                raise RuntimeError(f"解析 AI 回傳結果失敗，非預期的 JSON 格式: {str(e)}")
        except Exception as e:
            # Handle API errors or other generic exceptions
            raise RuntimeError(f"Gemini API 呼叫失敗: {str(e)}")
