import argparse, os, runpy, sys

FILES = {
    "sw": ("sender.py", "receiver.py"),
    "gbn": ("gbn_sender.py", "receiver.py"),
    "sr": ("sr_sender.py", "sr_receiver.py"),
    "cc": ("cc_sender.py", "sr_receiver.py"),
}

parser = argparse.ArgumentParser()
parser.add_argument("role", choices=["send", "receive"])
parser.add_argument("protocol", choices=FILES)
parser.add_argument("file", nargs="?")
parser.add_argument("--window", type=int, default=8)
args = parser.parse_args()

if args.role == "send" and not args.file:
    parser.error("send needs a file")

sender, receiver = FILES[args.protocol]
script = sender if args.role == "send" else receiver
sys.argv = [script, args.file, str(args.window)]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), script),
               run_name="__main__")
