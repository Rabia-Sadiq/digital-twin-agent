# trigger_anomaly.py
import httpx

API_URL = "http://localhost:8000/sensor-data"

print("🚨 Sending ANOMALY reading...")
print("   Normal range: 0.70-0.76 mm/s")
print("   Sending: 0.91 mm/s (+24% above normal)")
print()

r = httpx.post(API_URL, json={
    "machine_id": "MOTOR-04",
    "machine_name": "Fan Motor 4",
    "sensor_type": "vibration",
    "value": 0.91,
    "unit": "mm/s",
    "location": "Building B, Floor 3"
}, timeout=60)

result = r.json()
print("📊 Server Response:")
print(f"   Status     : {result.get('status')}")
print(f"   Is Anomaly : {result.get('is_anomaly')}")
print(f"   Severity   : {result.get('severity')}")
print(f"   Work Order : {result.get('work_order')}")

if result.get('is_anomaly'):
    print()
    print("✅ SUCCESS! Check:")
    print("   1. Slack #maintenance-alerts channel")
    print("   2. Supabase → anomalies table")
    print("   3. Supabase → work_orders table")
else:
    print()
    print("ℹ️  Not anomaly yet — thoda aur baseline data chahiye")
    print("   utils/simulator.py dobara chalao phir try karo")