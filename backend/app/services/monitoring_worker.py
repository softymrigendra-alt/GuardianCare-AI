import asyncio
from datetime import datetime, timezone

from app.core.config import DEFAULT_PATIENT_ID, STREAM_INTERVAL_SECONDS
from app.db.database import get_patient, insert_alert
from app.ingestion.simulator import WearableSimulator
from app.ml.anomaly_detector import SimpleAnomalyDetector
from app.reasoning.rag import ClinicalReasoner
from app.services.connection_manager import connection_manager


class MonitoringWorker:
    """Background pipeline: simulate wearable data, detect anomalies, reason, alert."""

    def __init__(self):
        self.simulator = WearableSimulator()
        self.detector = SimpleAnomalyDetector()
        self.reasoner = ClinicalReasoner()
        self.task: asyncio.Task | None = None
        self.running = False

    async def start(self) -> None:
        self.running = True
        self.task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def _run(self) -> None:
        while self.running:
            reading = self.simulator.next_reading()
            await connection_manager.broadcast(reading)

            patient = get_patient(DEFAULT_PATIENT_ID)
            for anomaly in self.detector.detect(reading):
                reasoning = self.reasoner.reason(anomaly, patient, reading)
                alert = {
                    "type": "alert",
                    "patient_id": DEFAULT_PATIENT_ID,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "anomaly_type": anomaly["anomaly_type"],
                    "risk_level": reasoning["risk_level"],
                    "explanation": reasoning["explanation"],
                    "suggested_action": reasoning["suggested_action"],
                    "payload": {"reading": reading, "anomaly": anomaly, "context": reasoning["retrieved_context"]},
                }
                saved_alert = insert_alert(alert)
                await connection_manager.broadcast(saved_alert)

            await asyncio.sleep(STREAM_INTERVAL_SECONDS)


monitoring_worker = MonitoringWorker()
