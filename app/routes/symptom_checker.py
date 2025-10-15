from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.init import db
from app.models.consultation import Consultation
from app.services.llm_service import get_llm_response
import logging

symptom_bp = Blueprint("symptom", __name__)
logger = logging.getLogger(__name__)

@symptom_bp.route("/analyze", methods=["POST"])
@login_required
def analyze():
    data = request.json
    symptoms = data.get("symptoms", "").strip()
    if not symptoms:
        return jsonify({"success": False, "error": "Symptoms required."}), 400

    context = {
        "age": data.get("age"),
        "gender": data.get("gender"),
        "medical_history": data.get("medical_history")
    }

    result = get_llm_response(symptoms, context)
    if result.get("success", True):
        cons = Consultation(
            user_id=current_user.id,
            symptoms_input=symptoms,
            llm_response=result.get("analysis", ""),
            risk_level=result.get("risk_level", "LOW"),
            confidence_score=result.get("confidence_score", 0.0),
            model_used=result.get("model_used", "llm-model"),
            response_time=result.get("response_time", 0.0)
        )

        try:
            db.session.add(cons)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to save consultation: {e}")

        response = {
            "success": True,
            "analysis": result.get("analysis", ""),
            "risk_level": result.get("risk_level", "LOW"),
            "confidence_score": result.get("confidence_score", 0.0),
            "disclaimer": result.get("disclaimer", "Educational purpose only."),
            "consultation_id": cons.id
        }

        if result.get("emergency_warning"):
            response["emergency_warning"] = result["emergency_warning"]

        return jsonify(response)

    return jsonify(result), 500

@symptom_bp.route("/history")
@login_required
def history():
    try:
        user_consultations = Consultation.query.filter_by(user_id=current_user.id).order_by(Consultation.created_at.desc()).limit(20).all()
        data = [{
            "id": c.id,
            "symptoms": c.symptoms_input[:100],
            "risk_level": c.risk_level,
            "created_at": c.created_at.isoformat()
        } for c in user_consultations]
        return jsonify({"success": True, "history": data})
    except Exception as e:
        logger.error(f"Error fetching history: {e}")
        return jsonify({"success": False, "error": "Could not fetch history"}), 500
