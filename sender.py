import hashlib, socket, sys
import packet, simulator

ADDR = ("127.0.0.1", 9000)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(0.5)
h = hashlib.sha256()

def send_reliably(ptype, seq, data=b""):
    for attempt in range(20):
        simulator.send(sock, packet.make(ptype, seq, data), ADDR)
        try:
            reply = packet.parse(sock.recvfrom(2048)[0])
            if reply and reply[0] == packet.ACK and reply[1] == seq:
                return
        except (socket.timeout, ConnectionResetError):
            print("Resend", seq)
    sys.exit("Receiver se jawab nahi aaya")

seq = 0
with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        send_reliably(packet.DATA, seq, chunk)
        seq += 1

send_reliably(packet.END, seq)
print("Sent hash:", h.hexdigest())