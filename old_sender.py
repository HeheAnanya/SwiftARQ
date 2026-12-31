import hashlib, socket, sys, time, random

# ADDR--> reciever ka address, portno
ADDR = ("127.0.0.1", 9000)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
h = hashlib.sha256()

with open(sys.argv[1], "rb") as f:
    while chunk := f.read(1024):
        h.update(chunk)
        if random.random() > 0.1:      # naya
            sock.sendto(chunk, ADDR)  
        time.sleep(0.001)

sock.sendto(b"", ADDR)
print("Sent hash:", h.hexdigest())
