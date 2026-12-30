import hashlib, socket, sys, time
import packet, simulator

ADDR = ("127.0.0.1", 9000)
WINDOW = int(sys.argv[2])
if not 1 <= WINDOW <= 64:
    sys.exit("Window must be between 1 and 64")
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(0.05)
h = hashlib.sha256()

packets = []
with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        packets.append(packet.make(packet.DATA, len(packets), chunk))
packets.append(packet.make(packet.END, len(packets)))

base = next_seq = resends = 0
acked = set()
sent_at = {}
tries = {}

while base < len(packets):
    while next_seq < min(base + WINDOW, len(packets)):
        simulator.send(sock, packets[next_seq], ADDR)
        sent_at[next_seq] = time.time()
        next_seq += 1

    try:
        reply = packet.parse(sock.recvfrom(2048)[0])
        if reply and reply[0] == packet.ACK:
            acked.add(reply[1])
    except (socket.timeout, ConnectionResetError):
        pass

    while base in acked:
        base += 1

    for i in range(base, next_seq):
        if i not in acked and time.time() - sent_at[i] > 0.5:
            tries[i] = tries.get(i, 0) + 1
            if tries[i] == 20:
                sys.exit("No response from receiver")
            print("Timeout, resending packet", i)
            simulator.send(sock, packets[i], ADDR)
            sent_at[i] = time.time()
            resends += 1

print("Resends:", resends)
print("Sent hash:", h.hexdigest())