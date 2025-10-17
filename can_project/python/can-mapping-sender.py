import can
import time


def send_can_message():

    bus = can.interface.Bus(channel='vcan0', interface='socketcan')


    can_id = 0x123  # Example CAN ID
    raw_data = [0xFF, 0xFF, 0xFF, 0x68, 0x13, 0xFF, 0xFF, 0xFF]

    message = can.Message(arbitration_id=can_id, data=raw_data, is_extended_id=False)

    try:
        bus.send(message)
        print(f"Sent message: {message}")
    except can.CanError:
        print("Error sending message")

    bus.shutdown()

if __name__ == '__main__':
        send_can_message()


