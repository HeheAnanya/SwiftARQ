import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import packet
from benchmark import transfer

class PacketTests(unittest.TestCase):
    def test_round_trip(self):
        raw = packet.make(packet.DATA, 7, b"hello")
        self.assertEqual(packet.parse(raw), (packet.DATA, 7, b"hello"))

    def test_corrupted_packet_is_rejected(self):
        raw = packet.make(packet.DATA, 7, b"hello")
        self.assertIsNone(packet.parse(raw[:-1] + b"x"))

    def test_short_packet_is_rejected(self):
        self.assertIsNone(packet.parse(b"abc"))

class TransferTests(unittest.TestCase):
    def check(self, protocol):
        result = transfer(protocol, os.urandom(30_000), loss=0.10, corrupt=0.05, reorder=0.10)
        self.assertTrue(result["ok"])

    def test_stop_and_wait(self):
        self.check("sw")

    def test_go_back_n(self):
        self.check("gbn")

    def test_selective_repeat(self):
        self.check("sr")

    def test_congestion_control(self):
        self.check("cc")

if __name__ == "__main__":
    unittest.main()
