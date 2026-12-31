import hashlib, socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 9000))
h = hashlib.sha256()

with open("received.bin", "wb") as f:
    while True:
        data, address = sock.recvfrom(2048)
        if not data:
            break
        f.write(data)
        h.update(data)

print("Received hash:", h.hexdigest())