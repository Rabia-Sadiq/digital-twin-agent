# api/server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents.orchestrator import process_sensor_reading
from utils.database import get_supabase

app = FastAPI(title="Digital Twin Agent API")

class SensorReading(BaseModel):
    machine_id: str
    machine_name: str
    sensor_type: str
    value: float
    unit: str
    location: str = "Unknown"

@app.post("/sensor-data")
async def receive_sensor_data(reading: SensorReading):
    try:
        result = process_sensor_reading(reading.dict())

        pattern = result.get("pattern_result")
        troubleshoot = result.get("troubleshoot_result")

        is_anomaly = False
        severity = "none"
        work_order = None

        if pattern and isinstance(pattern, dict):
            is_anomaly = pattern.get("is_anomaly", False)
            severity = pattern.get("severity", "none")

        if troubleshoot and isinstance(troubleshoot, dict):
            work_order = troubleshoot.get("work_order_number")

        return {
            "status": "processed",
            "is_anomaly": is_anomaly,
            "severity": severity,
            "work_order": work_order
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard")
async def get_dashboard_data():
    supabase = get_supabase()
    anomalies = supabase.table("anomalies") \
        .select("*, work_orders(*)") \
        .order("created_at", desc=True) \
        .limit(20).execute()
    return {"anomalies": anomalies.data}

@app.get("/health")
async def health_check():
    return {"status": "running", "agents": ["pattern_matcher", "troubleshooter"]}