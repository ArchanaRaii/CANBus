import can
import time
import csv


dbc = {
    0x12: {   # Powertrain Data
        'EngineSpeed': {'start_bit': 24, 'length': 16, 'endianess': 'little', 'factor': 0.125, 'offset': 0, 'unit': 'RPM'},
        'ThrottlePosition': {'start_bit': 8, 'length': 8, 'endianess': 'little', 'factor': 0.4, 'offset': 0, 'unit': '%'},
        'CoolantTemp': {'start_bit': 0, 'length': 8, 'endianess': 'little', 'factor': 1, 'offset': -40, 'unit': '°C'}
    },
    0xAB: {   # Vehicle Status
        'VehicleSpeed': {'start_bit': 0, 'length': 16, 'endianess': 'little', 'factor': 0.01, 'offset': 0, 'unit': 'km/h'},
        'FuelLevel': {'start_bit': 16, 'length': 8, 'endianess': 'little', 'factor': 0.5, 'offset': 0, 'unit': '%'},
        'Odometer': {'start_bit': 24, 'length': 32, 'endianess': 'little', 'factor': 1, 'offset': 0, 'unit': 'km'}
    }
}


BITRATE = 500_000    
INTERVAL = 1.0        


def get_signal_value(data_bytes, start_bit, length, endianess='little'):
    val = int.from_bytes(data_bytes, byteorder='little' if endianess == 'little' else 'big')
    return (val >> start_bit) & ((1 << length) - 1)

def calculate_bus_load(bits_sent, interval, bitrate):
    return (bits_sent / (bitrate * interval)) * 100.0


def main():
    bus = can.interface.Bus(channel="vcan0", interface="socketcan")
    role = "NODE C (RECEIVER)"
    start_time = time.time()

    payload_bits = 0
    total_bits = 0
    frame_count = 0

    print(f"{'Time':>8} {'Frames':>6} {'PayloadBits':>12} {'TotalBits':>10} {'BusLoad%':>10}")

    with open("can_high_log.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp (s)", "Sender", "Message ID", "Signal Name", "Decoded Value", "Unit"])

        try:
            while True:
                msg = bus.recv(timeout=INTERVAL)
                if msg:
                    
                    if msg.arbitration_id == 0x12:
                        sender = "NODE A"
                    elif msg.arbitration_id == 0xAB:
                        sender = "NODE B"
                    else:
                        sender = "UNKNOWN"

                    if msg.arbitration_id in dbc:
                        timestamp = time.time() - start_time
                        for signal_name, props in dbc[msg.arbitration_id].items():
                            raw_val = get_signal_value(msg.data, props['start_bit'], props['length'], props['endianess'])
                            phys_val = raw_val * props.get('factor', 1) + props.get('offset', 0)
                            unit = props.get('unit', '')
                            writer.writerow([f"{timestamp:.3f}", sender, f"0x{msg.arbitration_id:X}", signal_name, phys_val, unit])

                    
                    payload_bits += msg.dlc * 8
                    total_bits += msg.dlc * 8 + 47
                    frame_count += 1

                
                if time.time() - start_time >= INTERVAL:
                    bus_load = calculate_bus_load(total_bits, INTERVAL, BITRATE)
                    print(f"{time.strftime('%H:%M:%S')} {frame_count:6} {payload_bits:12} {total_bits:10} {bus_load:10.2f}%")

                    
                    payload_bits = 0
                    total_bits = 0
                    frame_count = 0
                    start_time = time.time()

        except KeyboardInterrupt:
            print("\nTerminating receiver and closing CAN bus...")
            bus.shutdown()


if __name__ == "__main__":
    main()
