from collections import deque

import torch


class SimpleAnomalyDetector:
    """Threshold detector with a tiny PyTorch fallback score for MVP clarity."""

    def __init__(self):
        self.hr_history: deque[float] = deque(maxlen=8)

    def detect(self, reading: dict) -> list[dict]:
        heart_rate = float(reading["heart_rate"])
        glucose = float(reading["glucose"])
        self.hr_history.append(heart_rate)

        events: list[dict] = []
        if glucose < 70:
            events.append(
                {
                    "anomaly_type": "hypoglycemia",
                    "message": "Glucose below 70 mg/dL",
                    "value": glucose,
                    "unit": "mg/dL",
                    "severity_hint": "critical" if glucose < 55 else "medium",
                }
            )

        hr_variability = self._hr_variability_score()
        if heart_rate > 125 or hr_variability > 18:
            events.append(
                {
                    "anomaly_type": "heart_rate_irregularity",
                    "message": "Elevated or unstable heart rate pattern",
                    "value": heart_rate,
                    "unit": "bpm",
                    "severity_hint": "critical" if heart_rate > 140 else "medium",
                    "model_score": round(hr_variability, 2),
                }
            )

        return events

    def _hr_variability_score(self) -> float:
        if len(self.hr_history) < 4:
            return 0.0
        tensor = torch.tensor(list(self.hr_history), dtype=torch.float32)
        return float(torch.std(tensor))
