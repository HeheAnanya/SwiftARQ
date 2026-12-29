import hashlib, socket, sys, time
import packet, simulator

ADDR = ("127.0.0.1", 9000)
WINDOW = int(sys.argv[2])
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
h = hashlib.sha256()

packets = []
with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        packets.append(packet.make(packet.DATA, len(packets), chunk))
packets.append(packet.make(packet.END, len(packets)))

base = next_seq = tries = resends = 0

while base < len(packets):
    while next_seq < base + WINDOW and next_seq < len(packets):
        if next_seq == base:
            deadline = time.time() + 0.5
        simulator.send(sock, packets[next_seq], ADDR)
        next_seq += 1

    try:
        sock.settimeout(max(deadline - time.time(), 0.001))
        reply = packet.parse(sock.recvfrom(2048)[0])
        if reply and reply[0] == packet.ACK and reply[1] >= base:
            base = reply[1] + 1
            deadline = time.time() + 0.5
            tries = 0
    except (socket.timeout, ConnectionResetError):
        tries += 1
        if tries == 20:
            sys.exit("No response from receiver")
        print("Timeout, resending from packet", base)
        resends += next_seq - base
        next_seq = base

print("Resends:", resends)
print("Sent hash:", h.hexdigest())