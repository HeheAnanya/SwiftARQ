import random

held = None

def send(sock, packet, addr):
    global held
    r = random.random()
    if r < 0.10:
        return
    if r < 0.15:
        packet = packet[:-1] + bytes([packet[-1] ^ 1])
    if held is None and random.random() < 0.10:
        held = (packet, addr)
        return
    sock.sendto(packet, addr)
    if held:
        sock.sendto(*held)
        held = None