import can
import time
import random

def main():
    bus = can.Bus(channel='vcan0', interface='socketcan')

    try:
        while True:
            msg_id = random.choice([1, 2, 3]) 
            payload = [random.randint(0,255) for _ in range (8)]
            bool_value = random.choice([True, False])

            msg = can.Message(arbitration_id=msg_id, data=payload, is_extended_id=bool_value)
            bus.send(msg)
            print(f"Sent message: ID={msg_id}, data={msg.data.hex()}")
            time.sleep(0.01)  
    except KeyboardInterrupt:
        bus.shutdown()
        print("Sender stopped.")

if __name__ == "__main__":
    main()
