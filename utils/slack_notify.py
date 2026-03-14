# utils/slack_notify.py

import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

def send_slack_alert(pattern_result: dict, troubleshoot_result: dict):
    client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))
    channel = os.getenv("SLACK_CHANNEL", "#maintenance-alerts")

    severity_emoji = {
        "low": "🟡", "medium": "🟠",
        "high": "🔴", "critical": "🚨"
    }
    urgency_map = {
        "immediate": "⚡ IMMEDIATE ACTION REQUIRED",
        "within_24h": "🕐 Within 24 Hours",
        "within_week": "📅 Within This Week"
    }

    severity = pattern_result.get("severity", "medium")
    emoji = severity_emoji.get(severity, "⚠️")
    repair_steps = "\n".join([
        f"  {i+1}. {step}"
        for i, step in enumerate(troubleshoot_result.get("repair_steps", []))
    ])
    parts = ", ".join(troubleshoot_result.get("required_parts", ["TBD"]))

    message = f"""
{emoji} *ANOMALY ALERT — {pattern_result['machine_name']}*

📍 *Machine ID:* `{pattern_result['machine_id']}`
📊 *Sensor:* {pattern_result['sensor_type'].upper()}
📈 *Reading:* {pattern_result['value']} {pattern_result['unit']} *(+{pattern_result['deviation_percent']:.1f}% above normal)*
🎯 *Severity:* {severity.upper()} | Confidence: {pattern_result.get('confidence', 0)}%

🤖 *AI Diagnosis:*
_{troubleshoot_result['diagnosis']}_

🔧 *Repair Steps:*
{repair_steps}

🔩 *Required Parts:* {parts}
⏱️ *Estimated Time:* {troubleshoot_result['estimated_time']}
📋 *Manual Reference:* {troubleshoot_result.get('manual_reference', 'N/A')}

{urgency_map.get(troubleshoot_result['urgency'], '⚠️ Review needed')}
✅ *Work Order #{troubleshoot_result['work_order_number']}* created!
""".strip()

    try:
        client.chat_postMessage(channel=channel, text=message)
        print(f"✅ Slack alert sent to {channel}")
    except SlackApiError as e:
        print(f"❌ Slack error: {e.response['error']}")