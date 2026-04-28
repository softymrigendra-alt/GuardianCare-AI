import math
import random
from collections import deque
from datetime import datetime, timezone

from app.core.config import DEFAULT_PATIENT_ID


class WearableSimulator:
    """Generates ECG-like waveforms, heart rate, and glucose data with anomalies."""

    def __init__(self, patient_id: str = DEFAULT_PATIENT_ID):
        self.patient_id = patient_id
        self.tick = 0
        self.ecg_window: deque[float] = deque(maxlen=64)
        self._force_glucose_drop_until = 0
        self._force_hr_spike_until = 0

    def next_reading(self) -> dict:
        self.tick += 1

        if self.tick % 31 == 0:
            self._force_glucose_drop_until = self.tick + 6
        if self.tick % 43 == 0:
            self._force_hr_spike_until = self.tick + 5

        heart_rate = self._heart_rate()
        glucose = self._glucose()
        ecg_sample = self._ecg_sample(heart_rate)
        self.ecg_window.append(ecg_sample)

        return {
            "type": "vitals",
            "patient_id": self.patient_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "heart_rate": round(heart_rate, 1),
            "glucose": round(glucose, 1),
            "ecg": round(ecg_sample, 4),
            "ecg_window": [round(value, 4) for value in self.ecg_window],
        }

    def _heart_rate(self) -> float:
        base = 78 + 5 * math.sin(self.tick / 8)
        noise = random.uniform(-3, 3)
        if self.tick < self._force_hr_spike_until:
            return random.uniform(128, 152)
        return base + noise

    def _glucose(self) -> float:
        base = 118 + 10 * math.sin(self.tick / 17)
        noise = random.uniform(-5, 5)
        if self.tick < self._force_glucose_drop_until:
            return random.uniform(50, 66)
        return base + noise

    def _ecg_sample(self, heart_rate: float) -> float:
        # A lightweight ECG-like signal: sinus rhythm plus sharp R-wave peaks.
        beat_period = max(0.4, 60 / heart_rate)
        phase = (self.tick * 0.12) % beat_period
        baseline = 0.08 * math.sin(self.tick / 3)
        r_wave = 1.1 * math.exp(-((phase - 0.06) ** 2) / 0.0007)
        t_wave = 0.25 * math.exp(-((phase - 0.24) ** 2) / 0.01)
        return baseline + r_wave + t_wave + random.uniform(-0.025, 0.025)
