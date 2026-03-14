# agents/troubleshooter.py

import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from rag.retriever import retrieve_relevant_chunks
from utils.database import get_supabase

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant",
    temperature=0.2
)

def troubleshooter_agent(anomaly_data: dict) -> dict:
    """
    Anomaly data lo, PDF manual se relevant sections dhundo,
    repair steps generate karo, work order banao.
    """
    supabase = get_supabase()

    machine_id = anomaly_data["machine_id"]
    machine_name = anomaly_data["machine_name"]
    sensor_type = anomaly_data["sensor_type"]
    possible_causes = anomaly_data.get("possible_causes", [])
    deviation = anomaly_data.get("deviation_percent", 0)

    # Step 1: Manual se relevant chunks lo
    search_query = (
        f"{sensor_type} anomaly {' '.join(possible_causes)} "
        f"repair maintenance troubleshooting"
    )
    chunks = retrieve_relevant_chunks(search_query, machine_id)

    # Context banao
    if chunks:
        context = "\n\n".join([
            f"[Page {c['page_number']}]: {c['content']}"
            for c in chunks
        ])
        manual_available = True
    else:
        context = "No manual available. Use general industrial maintenance knowledge."
        manual_available = False

    # Step 2: Groq se diagnosis aur repair steps lo
    prompt = f"""You are a senior industrial maintenance engineer.

ANOMALY REPORT:
- Machine: {machine_name} (ID: {machine_id})
- Issue: {sensor_type} is {deviation:.1f}% above normal
- Possible causes identified: {', '.join(possible_causes)}
- AI Reasoning: {anomaly_data.get('reasoning', 'N/A')}

RELEVANT MANUAL SECTIONS:
{context}

Based on this information, provide a complete maintenance response.

Respond ONLY with valid JSON:
{{
    "diagnosis": "specific diagnosis in one sentence",
    "repair_steps": [
        "Step 1: ...",
        "Step 2: ...",
        "Step 3: ..."
    ],
    "required_parts": ["part name and code"],
    "estimated_time": "X hours",
    "urgency": "immediate" or "within_24h" or "within_week",
    "manual_reference": "Page X, Section Y" or "General knowledge",
    "safety_warnings": ["warning1"]
}}"""

    response = llm.invoke([
        SystemMessage(content="You are an expert maintenance engineer. Respond only with valid JSON."),
        HumanMessage(content=prompt)
    ])

    # Parse response
    try:
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        repair_info = json.loads(content)
    except json.JSONDecodeError:
        repair_info = {
            "diagnosis": f"{sensor_type} anomaly detected — manual inspection required",
            "repair_steps": ["Inspect machine immediately", "Check sensor calibration", "Contact senior engineer"],
            "required_parts": ["To be determined"],
            "estimated_time": "2-4 hours",
            "urgency": "within_24h",
            "manual_reference": "N/A",
            "safety_warnings": ["Follow standard safety protocols"]
        }

    # Step 3: Work order banao
    wo_number = f"WO-{anomaly_data['anomaly_id']:04d}"

    priority_map = {
        "immediate": "critical",
        "within_24h": "high",
        "within_week": "medium"
    }

    result = supabase.table("work_orders").insert({
        "anomaly_id": anomaly_data["anomaly_id"],
        "machine_id": machine_id,
        "title": f"{repair_info['diagnosis']} — {machine_name}",
        "diagnosis": repair_info["diagnosis"],
        "repair_steps": repair_info["repair_steps"],
        "required_parts": repair_info["required_parts"],
        "estimated_time": repair_info["estimated_time"],
        "urgency": repair_info["urgency"],
        "manual_reference": repair_info.get("manual_reference", "N/A"),
        "status": "pending"
    }).execute()

    work_order_id = result.data[0]["id"]

    return {
        "work_order_id": work_order_id,
        "work_order_number": wo_number,
        "diagnosis": repair_info["diagnosis"],
        "repair_steps": repair_info["repair_steps"],
        "required_parts": repair_info["required_parts"],
        "estimated_time": repair_info["estimated_time"],
        "urgency": repair_info["urgency"],
        "manual_reference": repair_info.get("manual_reference"),
        "safety_warnings": repair_info.get("safety_warnings", [])
    }