import hashlib, socket, random

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 9000))
h = hashlib.sha256()
expected = 0

with open("received.bin", "wb") as f:
    while True:
        try:
            packet, addr = sock.recvfrom(2048)
        except socket.timeout:
            break
        # if random.random() > 0.1:
        #     sock.sendto(packet[:4], addr)
        number = int.from_bytes(packet[:4], "big")
        data = packet[4:]

        if number == expected:
            if data:
                f.write(data)
                h.update(data)
            else:
                sock.settimeout(3)
            expected += 1
        if random.random() > 0.1:
            sock.sendto(packet[:4], addr)

print("Received hash:", h.hexdigest())