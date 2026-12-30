import struct, zlib

DATA, ACK, END = 0, 1, 2

def make(ptype, seq, data=b""):
    head = struct.pack("!BIH", ptype, seq, len(data))
    crc = struct.pack("!I", zlib.crc32(head + data))
    return head + crc + data

def parse(packet):
    if len(packet) < 11:
        return None
    head, data = packet[:7], packet[11:]
    ptype, seq, length = struct.unpack("!BIH", head)
    crc = struct.unpack("!I", packet[7:11])[0]
    if length != len(data) or crc != zlib.crc32(head + data):
        return None
    return ptype, seq, data