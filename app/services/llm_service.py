from app.services.gemini_service import gemini_service

def get_llm_response(symptom_text: str, context=None):
    try:
        response = gemini_service.analyze(symptom_text, context)

        analysis = response.get("analysis", "")
        disclaimer = response.get("disclaimer", "For educational use only.")
        risk_level = response.get("risk_level", "")
        emergency_warning = response.get("emergency_warning", "")

        return {
            "analysis": analysis,
            "risk_level": risk_level,
            "disclaimer": disclaimer,
            "emergency_warning": emergency_warning,
            "success": response.get("success", False),
            "error": response.get("error", "")
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "analysis": "",
            "risk_level": "",
            "disclaimer": "",
            "emergency_warning": ""
        }