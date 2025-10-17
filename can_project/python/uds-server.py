import can
import random
import time

# CAN IDs
TESTER_ID = 0x700  # Tester/Client
ECU_ID = 0x708     # ECU/Server

# Thresholds and DTCs
TEMP_LOW = 70
TEMP_HIGH = 110

DTCs = {
    "P0128": {"desc": "Coolant not reaching proper operating temp", "active": False},
    "P0217": {"desc": "Engine over-temperature", "active": False}
}

def simulate_temperature():
    return random.uniform(65, 120)

def update_dtc(temp):
    if temp < TEMP_LOW:
        DTCs["P0128"]["active"] = True
    else:
        DTCs["P0128"]["active"] = False

    if temp > TEMP_HIGH:
        DTCs["P0217"]["active"] = True
    else:
        DTCs["P0217"]["active"] = False

def handle_uds_request(msg, bus):
    sid = msg.data[0]

    # 0x10: Diagnostic Session Control
    if sid == 0x10:
        # Respond with positive response 0x50
        resp = can.Message(arbitration_id=ECU_ID, data=[0x50, msg.data[1]], is_extended_id=False)
        bus.send(resp)
        print("Diagnostic session started")

    # 0x19: Read DTCs
    elif sid == 0x19:
        active_dtcs = [k for k,v in DTCs.items() if v["active"]]
        resp_data = [0x59, 0x02]  # Positive response header for ReadDTC
        bus.send(can.Message(arbitration_id=ECU_ID, data=resp_data, is_extended_id=False))
        print(f"Sent active DTCs: {active_dtcs if active_dtcs else 'None'}")

    # 0x14: Clear DTCs
    elif sid == 0x14:
        for dtc in DTCs:
            DTCs[dtc]["active"] = False
        bus.send(can.Message(arbitration_id=ECU_ID, data=[0x54], is_extended_id=False))
        print("DTCs cleared")

def main():
    bus = can.Bus(channel="vcan0", interface="socketcan")
    try:
        while True:
            # Simulate temperature and update DTCs
            temp = simulate_temperature()
            update_dtc(temp)
            print(f"Temperature: {temp:.1f}°C | Active DTCs: {[k for k,v in DTCs.items() if v['active']] or 'None'}")

            # Check for tester messages
            msg = bus.recv(timeout=0.1)
            if msg:
                handle_uds_request(msg, bus)

            # Broadcast current temperature (optional, ID 0x123)
            bus.send(can.Message(arbitration_id=0x123, data=[int(temp)], is_extended_id=False))

            time.sleep(1)

    except KeyboardInterrupt:
        bus.shutdown()

if __name__ == "__main__":
    main()
