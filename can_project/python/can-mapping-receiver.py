import can
import struct

dbc = {
    0x123: {
        'EngineSpeed': {
            'start_bit': 24,
            'length': 16,
            'endianess': 'little',
        },
        'ThrottlePosition': {
            'start_bit': 8,
            'length': 8,
            'endianess': 'little',
        }
    }
}


def extract_signal(raw_data, start_bit, length, endianess):
    start_byte = start_bit // 8
    end_byte = (start_bit + length - 1) // 8
    signal_bytes = raw_data[start_byte:end_byte + 1]
    
    if endianess == 'little':
        signal_bytes.reverse()
    
    signal_value = 0
    for i, byte in enumerate(signal_bytes):
        signal_value |= byte << (8 * i)
    
    return signal_value

# Decode the CAN message
def decode_can_message(can_id, raw_data, dbc):
    decoded_signals = {}

    if can_id in dbc:
        signals = dbc[can_id]
        for signal_name, signal_info in signals.items():
            start_bit = signal_info['start_bit']
            length = signal_info['length']
            endianess = signal_info['endianess']
            
            signal_value = extract_signal(raw_data, start_bit, length, endianess)
            decoded_signals[signal_name] = hex(signal_value)

    return decoded_signals

# Listen for CAN messages
def listen_for_can_messages():
    bus = can.interface.Bus(channel='vcan0', interface='socketcan')

    while True:
    	message = bus.recv()  # Receive a CAN message
    	print(f"Received message: {message}")

    	# Decode the message using the DBC
    	decoded_message = decode_can_message(message.arbitration_id, message.data, dbc)

   	 # Print the decoded signals
    	print("Decoded Signals:")
    	for signal_name, signal_value in decoded_message.items():
   		 print(f"{signal_name}: {signal_value}")

    bus.shutdown() 
# Main function to start listening for messages
if __name__ == '__main__':
    try:
        listen_for_can_messages()  # Start listening for CAN messages
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
