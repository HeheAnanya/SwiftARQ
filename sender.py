import hashlib, socket, sys, random

ADDR = ("127.0.0.1", 9000)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(0.5)
h = hashlib.sha256()
seq = 0

def send_reliably(data):
    packet = seq.to_bytes(4, "big") + data
    for attempt in range(20):
        if random.random() > 0.1:
            sock.sendto(packet, ADDR)
        try:
            ack, _ = sock.recvfrom(2048)
            if int.from_bytes(ack, "big") == seq:
                return
        except (socket.timeout, ConnectionResetError):
            print("Resend", seq)
    sys.exit("Receiver se jawab nahi aaya")

with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        send_reliably(chunk)
        seq += 1

send_reliably(b"")
print("Sent hash:", h.hexdigest())