import math
import re
from collections import Counter


GUIDELINES = [
    {
        "id": "hypoglycemia",
        "title": "Hypoglycemia response",
        "text": "Glucose below 70 mg/dL may require rapid carbohydrate intake, repeat glucose check, and clinician notification when symptoms or recurrent lows occur.",
    },
    {
        "id": "severe_hypoglycemia",
        "title": "Severe hypoglycemia escalation",
        "text": "Glucose below 54 mg/dL is clinically significant and should be treated urgently. If the patient is confused, unconscious, or cannot swallow, emergency escalation is appropriate.",
    },
    {
        "id": "tachycardia_afib",
        "title": "Irregular heart rate with atrial fibrillation history",
        "text": "Sustained heart rate above 120 bpm or irregular rhythm in a patient with atrial fibrillation history warrants assessment for symptoms, medication adherence, and possible urgent review.",
    },
    {
        "id": "remote_monitoring",
        "title": "Remote monitoring escalation",
        "text": "Remote patient monitoring alerts should combine live vitals, patient history, trend persistence, and symptom check-ins before escalating to emergency response.",
    },
]


class ClinicalReasoner:
    """Small in-memory RAG-like reasoner over mock clinical guidelines."""

    def __init__(self):
        self.index = [(doc, self._embed(doc["text"] + " " + doc["title"])) for doc in GUIDELINES]

    def reason(self, anomaly: dict, patient: dict, reading: dict) -> dict:
        query = " ".join(
            [
                anomaly["anomaly_type"],
                anomaly["message"],
                " ".join(patient.get("conditions", [])),
                str(reading.get("glucose")),
                str(reading.get("heart_rate")),
            ]
        )
        context_docs = self.retrieve(query, top_k=2)
        risk_level = self._risk_level(anomaly, patient)
        action = self._suggested_action(anomaly, risk_level)
        explanation = self._generate_explanation(anomaly, patient, context_docs, risk_level)
        return {
            "risk_level": risk_level,
            "explanation": explanation,
            "suggested_action": action,
            "retrieved_context": context_docs,
        }

    def retrieve(self, query: str, top_k: int = 2) -> list[dict]:
        query_vec = self._embed(query)
        ranked = sorted(
            self.index,
            key=lambda item: self._cosine(query_vec, item[1]),
            reverse=True,
        )
        return [doc for doc, _ in ranked[:top_k]]

    def _risk_level(self, anomaly: dict, patient: dict) -> str:
        if anomaly.get("severity_hint") == "critical":
            return "critical"
        if anomaly["anomaly_type"] == "heart_rate_irregularity" and "Atrial fibrillation history" in patient.get("conditions", []):
            return "critical"
        if anomaly["anomaly_type"] == "hypoglycemia":
            return "medium"
        return "low"

    def _suggested_action(self, anomaly: dict, risk_level: str) -> str:
        if anomaly["anomaly_type"] == "hypoglycemia":
            if risk_level == "critical":
                return "Contact patient immediately, advise fast-acting carbohydrate if awake, and escalate if symptoms are severe."
            return "Prompt patient to take 15g fast-acting carbohydrate and recheck glucose in 15 minutes."
        if risk_level == "critical":
            return "Notify clinician for urgent rhythm assessment and ask patient about chest pain, dizziness, or shortness of breath."
        return "Continue monitoring and re-evaluate if the pattern persists."

    def _generate_explanation(self, anomaly: dict, patient: dict, docs: list[dict], risk_level: str) -> str:
        conditions = ", ".join(patient.get("conditions", [])) or "no known conditions"
        context = " ".join(doc["title"] for doc in docs)
        return (
            f"{anomaly['message']} detected for {patient.get('name')} with history of {conditions}. "
            f"Retrieved guidance: {context}. Risk is {risk_level} based on current value and patient history."
        )

    def _embed(self, text: str) -> Counter:
        return Counter(re.findall(r"[a-z0-9]+", text.lower()))

    def _cosine(self, left: Counter, right: Counter) -> float:
        shared = set(left) & set(right)
        numerator = sum(left[token] * right[token] for token in shared)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return 0.0
        return numerator / (left_norm * right_norm)
