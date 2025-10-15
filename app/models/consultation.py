from datetime import datetime
from app.init import db

class Consultation(db.Model):
    __tablename__ = "consultations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    symptoms_input = db.Column(db.Text, nullable=False)
    llm_response = db.Column(db.Text, nullable=False)
    risk_level = db.Column(db.String(10), default="LOW")
    confidence_score = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    model_used = db.Column(db.String(50), default="gemini-pro")
    response_time = db.Column(db.Float, default=0.0)
    user_rating = db.Column(db.Integer, nullable=True)
    user_feedback = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "symptoms_input": self.symptoms_input,
            "llm_response": self.llm_response,
            "risk_level": self.risk_level,
            "confidence_score": self.confidence_score,
            "created_at": self.created_at.isoformat(),
            "model_used": self.model_used,
            "user_rating": self.user_rating,
            "user_feedback": self.user_feedback
        }

    def __repr__(self):
        return f"<Consultation {self.id} User {self.user_id}>"
