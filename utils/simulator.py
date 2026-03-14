# utils/simulator.py

import httpx, time, random

API_URL = "http://localhost:8000/sensor-data"

machines = [
    {"id": "MOTOR-01", "name": "Fan Motor 1"},
    {"id": "MOTOR-04", "name": "Fan Motor 4"},
]

def send_reading(machine, sensor_type, value, unit):
    data = {
        "machine_id": machine["id"],
        "machine_name": machine["name"],
        "sensor_type": sensor_type,
        "value": value,
        "unit": unit,
        "location": "Building B, Floor 3"
    }
    r = httpx.post(API_URL, json=data)
    print(f"  [{machine['id']}] {sensor_type}: {value:.3f} {unit} → {r.json()}")

if __name__ == "__main__":
    print("📊 Sending normal readings for 30 seconds...")

    # Normal readings bhejo (baseline banao)
    for i in range(30):
        send_reading(machines[1], "vibration", 0.73 + random.uniform(-0.03, 0.03), "mm/s")
        send_reading(machines[1], "temperature", 65 + random.uniform(-2, 2), "celsius")
        time.sleep(1)

    print("\n🚨 Sending ANOMALY now!")
    send_reading(machines[1], "vibration", 0.87, "mm/s")  # 19% above normal