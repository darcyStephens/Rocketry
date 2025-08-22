import can

def send_hotspots(hotspots):
    """
    Send hotspot data over a virtual CAN bus and receive it for testing.

    hotspots: list of tuples (x, y, temperature)
    """
    channel = 'testbus'  # virtual channel name

    # Sender bus
    bus_tx = can.interface.Bus(channel=channel, interface='virtual')

    # Receiver bus (listens to same virtual channel)
    bus_rx = can.interface.Bus(channel=channel, interface='virtual')

    # Signal start of frame
    bus_tx.send(can.Message(arbitration_id=0x101, data=[], is_extended_id=False))

    # Send each hotspot
    for i, (x, y, temp) in enumerate(hotspots):
        data = bytearray()
        data.append(i)             # hotspot ID
        data.append(x)             # X coordinate
        data.append(y)             # Y coordinate
        data += temp.to_bytes(2,'big')  # Temperature

        bus_tx.send(can.Message(arbitration_id=0x100, data=data, is_extended_id=False))

    # Signal end of frame
    bus_tx.send(can.Message(arbitration_id=0x102, data=[], is_extended_id=False))

    # Receive messages
    received = []
    for _ in range(len(hotspots) + 2):  # start + hotspots + end
        msg = bus_rx.recv(timeout=1)
        if msg:
            received.append(msg)

    # Clean up
    bus_tx.shutdown()
    bus_rx.shutdown()

    return received


# Example usage
hotspots = [
    (50,60,300),
    (45,60,400),
    (40,60,350)
]

msgs = send_hotspots(hotspots)

print("Received messages:")
for m in msgs:
    print(m)
