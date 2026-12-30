import os, random

LOSS = float(os.environ.get("LOSS", 0.10))
CORRUPT = float(os.environ.get("CORRUPT", 0.05))
REORDER = float(os.environ.get("REORDER", 0.10))
held = None

def send(sock, packet, addr):
    global held
    if random.random() < LOSS:
        return
    if random.random() < CORRUPT:
        packet = packet[:-1] + bytes([packet[-1] ^ 1])
    if held is None and random.random() < REORDER:
        held = (packet, addr)
        return
    sock.sendto(packet, addr)
    if held:
        sock.sendto(*held)
        held = None
