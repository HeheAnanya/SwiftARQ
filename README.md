# SwiftARQ

Reliable file transfer over UDP, built in Python with the standard `socket` library.

## Problem

UDP does not guarantee delivery, order or integrity. A file sent over plain UDP
can arrive with missing or damaged parts, and neither side is told.

## Solution

SwiftARQ adds reliability on top of UDP:

- Sequence numbers to restore order and detect duplicates.
- CRC32 on every packet to reject corrupted data.
- ACKs, timeouts and retransmission to recover lost packets.
- SHA-256 of the whole file to verify the transfer.

## Key points

Sender                      Receiver
  | -- DATA 0 ------------>  |  write
  | <----------- ACK 0 ----  |
  | -- DATA 1 ----X          |  lost
  |      (timeout)           |
  | -- DATA 1 ------------>  |  write
  | <----------- ACK 1 ----  |

- Stop-and-Wait, Go-Back-N and Selective Repeat.
- A sender with slow start, AIMD and RTT-based timeout.
- A simulator for loss, corruption and reordering.
- Automated tests and a one-command benchmark.

Packet format:

| type | sequence number | data length | CRC32 | data |
|---|---|---|---|---|
| 1 byte | 4 bytes | 2 bytes | 4 bytes | 0 to 1024 bytes |

## How to run

Python 3.8+. The benchmark graphs need `pip install matplotlib`.

    python3 cli.py receive sr              # terminal 1
    python3 cli.py send sr test.txt        # terminal 2

Protocols: `sw`, `gbn`, `sr`, `cc`.

    python3 -m unittest discover tests     # tests
    python3 benchmark.py                   # benchmark and graphs

## Results

Median of 5 runs, 200 kB file, window 8 (Stop-and-Wait: 1), on localhost.

| Protocol | Loss | Throughput (kB/s) | Retransmissions |
|---|---|---|---|
| Stop-and-Wait | 0% | 1279.1 | 0 |
| Stop-and-Wait | 5% | 18.1 | 21 |
| Stop-and-Wait | 10% | 10.3 | 38 |
| Go-Back-N | 0% | 1683.7 | 0 |
| Go-Back-N | 5% | 47.2 | 64 |
| Go-Back-N | 10% | 17.6 | 176 |
| Selective Repeat | 0% | 1664.5 | 0 |
| Selective Repeat | 5% | 34.3 | 18 |
| Selective Repeat | 10% | 16.0 | 50 |

![Throughput](throughput.png)
![Retransmissions](retransmissions.png)

Congestion window over time (separate run of the `cc` sender, 1 MB file, 10% loss):

![Congestion window](cwnd_high_loss.png)

- Selective Repeat needed far fewer retransmissions than Go-Back-N.
- Go-Back-N was still slightly faster here. On localhost, extra packets are cheap.
- Throughput falls sharply with loss, as lost packets wait for a timeout.

## Limitations

- Tested only on localhost with simulated loss.
- No encryption or authentication. One transfer at a time.
- No fast retransmit.
- Benchmark times include sender start-up.

## Demo video
![Demo Video](demo.mov)