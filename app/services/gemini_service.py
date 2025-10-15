import os
import time
import logging
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiLLM:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError('GEMINI_API_KEY not set')
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        self.safety_settings = []
        

    def analyze(self, symptoms, context=None):
        prompt = self._generate_prompt(symptoms, context)
        try:
            response = self.model.generate_content(
                prompt,
                safety_settings=self.safety_settings,
                generation_config={"temperature": 0.3, "max_output_tokens": 2048}
            )
            print("Raw Gemini response:", response)
            analysis = ""
            if hasattr(response, "candidates") and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, "content") and hasattr(candidate.content, "parts") and candidate.content.parts:
                    analysis = candidate.content.parts[0].text.strip()
                else:
                    analysis = getattr(candidate, "text", "").strip()
            else:
                analysis = getattr(response, "text", "").strip()
            return {
                "success": True,
                "analysis": analysis
            }
        except Exception as e:
            return {
                "success": False,
                "analysis": "",
                "error": str(e)
            }
    
    def _generate_prompt(self, symptoms, context):
        prompt = (
            "You are a healthcare advisor. Based on the following details, "
            "suggest the most probable medical conditions and recommended next steps. \n"
            f"Symptoms: {symptoms}\n"
        )
        if context:
            if context.get('age'):
                prompt += f"Age: {context.get('age')}\n"
            if context.get('gender'):
                prompt += f"Gender: {context.get('gender')}\n"
            if context.get('location'):
                prompt += f"Location: {context.get('location')}\n"
            if context.get('duration'):
                prompt += f"Duration: {context.get('duration')}\n"
            if context.get('accompanying'):
                prompt += f"Accompanying symptoms: {context.get('accompanying')}\n"
        prompt += "Respond in clear, concise bullet points and format your answer in Markdown."
        return prompt

    def _get_disclaimer(self):
        return "⚠️ This info is educational only. Consult a healthcare professional."

    def _get_emergency_warning(self):
        return "🚨 Urgent: Seek emergency care immediately."

gemini_service = None
try:
    gemini_service = GeminiLLM()
except Exception as e:
    logger.error(f"Failed to init Gemini LLM: {e}")
