import hashlib, socket
import packet, simulator

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 9000))
h = hashlib.sha256()
expected = 0
buffer = {}

with open("received.bin", "wb") as f:
    while True:
        try:
            raw, addr = sock.recvfrom(2048)
        except socket.timeout:
            break
        except ConnectionResetError:
            continue

        msg = packet.parse(raw)
        if msg is None:
            continue
        ptype, seq, data = msg
        if seq >= expected + 64:
            continue

        simulator.send(sock, packet.make(packet.ACK, seq), addr)
        if seq >= expected:
            buffer[seq] = (ptype, data)

        while expected in buffer:
            ptype, data = buffer.pop(expected)
            if ptype == packet.END:
                sock.settimeout(3)
            else:
                f.write(data)
                h.update(data)
            expected += 1

print("Received hash:", h.hexdigest())