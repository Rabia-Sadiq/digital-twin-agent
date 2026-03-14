# agents/pattern_matcher.py

import os
import statistics
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from utils.database import get_supabase
import json

# Groq LLM initialize karo
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant",  # Fast + free
    temperature=0.1
)

def pattern_matcher_agent(sensor_data: dict) -> dict:
    """
    Sensor reading lo, historical data se compare karo,
    anomaly hai ya nahi batao.
    """
    supabase = get_supabase()
    machine_id = sensor_data["machine_id"]
    sensor_type = sensor_data["sensor_type"]
    current_value = sensor_data["value"]

    # Step 1: Historical data lo (last 30 days)
    thirty_days_ago = (datetime.now() - timedelta(days=30)).isoformat()

    response = supabase.table("sensor_readings") \
        .select("value, timestamp") \
        .eq("machine_id", machine_id) \
        .eq("sensor_type", sensor_type) \
        .gte("timestamp", thirty_days_ago) \
        .execute()

    history = response.data

    # Step 2: Current reading save karo
    supabase.table("sensor_readings").insert({
        "machine_id": machine_id,
        "machine_name": sensor_data["machine_name"],
        "sensor_type": sensor_type,
        "value": current_value,
        "unit": sensor_data["unit"],
        "location": sensor_data.get("location", "Unknown")
    }).execute()

    # Pehli baar data aa raha hai
    if len(history) < 15:
        return {
            "is_anomaly": False,
            "reason": "Insufficient history — collecting baseline data",
            "history_count": len(history)
        }

    # Step 3: Statistics calculate karo
    values = [h["value"] for h in history]
    avg = statistics.mean(values)
    std_dev = statistics.stdev(values)
    deviation_percent = ((current_value - avg) / avg) * 100

    # Step 4: Groq se analysis karwao
    prompt = f"""You are an industrial IoT anomaly detection expert.

Machine: {sensor_data['machine_name']} (ID: {machine_id})
Sensor Type: {sensor_type}
Current Reading: {current_value} {sensor_data['unit']}
Historical Average (30 days): {avg:.4f} {sensor_data['unit']}
Standard Deviation: {std_dev:.4f}
Deviation from normal: {deviation_percent:.1f}%
Total historical readings: {len(values)}

Based on this data, determine if this reading is anomalous.

Respond ONLY with valid JSON, no extra text:
{{
    "is_anomaly": true or false,
    "severity": "low" or "medium" or "high" or "critical",
    "confidence": 0-100,
    "reasoning": "one sentence explanation",
    "possible_causes": ["cause1", "cause2"]
}}"""

    response = llm.invoke([
        SystemMessage(content="You are an expert IoT anomaly detector. Respond only with valid JSON."),
        HumanMessage(content=prompt)
    ])

    # JSON parse karo
    try:
        # Groq kabhi kabhi backticks add karta hai — clean karo
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        analysis = json.loads(content)
    except json.JSONDecodeError:
        # Fallback: simple threshold check
        analysis = {
            "is_anomaly": abs(deviation_percent) > 15,
            "severity": "medium" if abs(deviation_percent) > 15 else "low",
            "confidence": 75,
            "reasoning": f"Deviation of {deviation_percent:.1f}% detected",
            "possible_causes": ["Unknown — manual inspection needed"]
        }

    # Step 5: Anomaly hai to database mein save karo
    anomaly_id = None
    if analysis["is_anomaly"]:
        result = supabase.table("anomalies").insert({
            "machine_id": machine_id,
            "machine_name": sensor_data["machine_name"],
            "sensor_type": sensor_type,
            "detected_value": current_value,
            "normal_avg": avg,
            "deviation_percent": deviation_percent,
            "severity": analysis["severity"],
            "ai_reasoning": analysis["reasoning"]
        }).execute()
        anomaly_id = result.data[0]["id"]

    return {
        "is_anomaly": analysis["is_anomaly"],
        "anomaly_id": anomaly_id,
        "severity": analysis.get("severity", "low"),
        "confidence": analysis.get("confidence", 0),
        "reasoning": analysis.get("reasoning", ""),
        "possible_causes": analysis.get("possible_causes", []),
        "deviation_percent": deviation_percent,
        "normal_avg": avg,
        **sensor_data
    }