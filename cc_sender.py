import hashlib, socket, sys, time
import packet, simulator

ADDR = ("127.0.0.1", 9000)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(0.01)
h = hashlib.sha256()

packets = []
with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        packets.append(packet.make(packet.DATA, len(packets), chunk))
packets.append(packet.make(packet.END, len(packets)))

base = next_seq = resends = recover = 0
acked, sent_at, tries = set(), {}, {}
cwnd, ssthresh = 1.0, 16.0
srtt, rttvar, rto = None, 0, 0.5
start = time.time()
log = open("cwnd.csv", "w")

while base < len(packets):
    while next_seq < min(base + int(cwnd), len(packets)):
        simulator.send(sock, packets[next_seq], ADDR)
        sent_at[next_seq] = time.time()
        next_seq += 1

    try:
        reply = packet.parse(sock.recvfrom(2048)[0])
    except (socket.timeout, ConnectionResetError):
        reply = None

    if reply and reply[0] == packet.ACK:
        n = reply[1]
        if base <= n < next_seq and n not in acked:
            acked.add(n)
            if n not in tries:
                sample = time.time() - sent_at[n]
                if srtt is None:
                    srtt, rttvar = sample, sample / 2
                else:
                    rttvar = 0.75 * rttvar + 0.25 * abs(srtt - sample)
                    srtt = 0.875 * srtt + 0.125 * sample
                rto = max(0.2, srtt + 4 * rttvar)
            cwnd += 1 if cwnd < ssthresh else 1 / cwnd
            cwnd = min(cwnd, 64)
            log.write(f"{time.time() - start},{cwnd}\n")

    while base in acked:
        base += 1
        print(f"\rAcked {base}/{len(packets)}", end="", flush=True)

    for i in range(base, next_seq):
        if i not in acked and time.time() - sent_at[i] > rto:
            if i >= recover:
                ssthresh = max(cwnd / 2, 2)
                cwnd = 1.0
                recover = next_seq
                rto = min(rto * 2, 2)
                log.write(f"{time.time() - start},{cwnd}\n")
            tries[i] = tries.get(i, 0) + 1
            if tries[i] == 20:
                sys.exit("No response from receiver")
            simulator.send(sock, packets[i], ADDR)
            sent_at[i] = time.time()
            resends += 1

log.close()
print("Resends:", resends)
print("Sent hash:", h.hexdigest())