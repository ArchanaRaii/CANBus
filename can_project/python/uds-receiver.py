import can
import csv
import time
from datetime import datetime

TESTER_ID = 0x700
ECU_ID = 0x708

CSV_FILE = "uds_dtc_1_log.csv"

DTC_DESCRIPTIONS = {
    "P0128": "Engine coolant not reaching proper operating temperature (stuck-open thermostat)",
    "P0217": "Engine over-temperature condition (cooling system failure or insufficient coolant)"
}

def send_uds_request(bus, service, sub_function=0x00):
    """
    service: UDS service ID (0x10 = Start session, 0x19 = Read DTC, 0x14 = Clear DTC)
    sub_function: additional byte if needed
    """
    data = [service, sub_function] + [0x00]*6
    msg = can.Message(arbitration_id=TESTER_ID, data=data, is_extended_id=False)
    bus.send(msg)
    print(f"Sent UDS request: 0x{service:02X}")

def decode_dtc(msg):
    """
    Simple decoder: currently just prints received message bytes.
    In your sender we just send header [0x59, 0x02], so we treat that as a signal that a DTC is active.
    """
    # Here you can extend to parse actual DTC codes from sender
    if msg.data[0] == 0x59:
        # For demo, we just return a dummy DTC based on second byte
        # 0x02 indicates active DTCs
        return ["P0217", "P0128"]  # In real case, parse bytes into actual codes
    return []

def main():
    bus = can.Bus(channel="vcan0", interface="socketcan")

    with open(CSV_FILE, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "DTC_Code", "Description"])

        try:
            # Step 1: Start diagnostic session
            send_uds_request(bus, 0x10, 0x03)  # Extended session
            time.sleep(1)

            while True:
                # Step 2: Request active DTCs
                send_uds_request(bus, 0x19, 0x02)
                time.sleep(1)

                msg = bus.recv(timeout=1)
                if msg and msg.arbitration_id == ECU_ID:
                    dtc_codes = decode_dtc(msg)
                    for dtc_code in dtc_codes:
                        description = DTC_DESCRIPTIONS.get(dtc_code, "Unknown fault")
                        print(f"Received DTC: {dtc_code} - {description}")
                        writer.writerow([datetime.now().isoformat(), dtc_code, description])

                # Optional: clear DTCs after reading
                # send_uds_request(bus, 0x14)
                # time.sleep(1)

                time.sleep(2)

        except KeyboardInterrupt:
            bus.shutdown()

if __name__ == "__main__":
    main()
