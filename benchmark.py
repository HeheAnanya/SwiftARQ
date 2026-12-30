import csv, hashlib, os, re, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "cli.py")
NAMES = {"sw": "Stop-and-Wait", "gbn": "Go-Back-N", "sr": "Selective Repeat"}
LOSSES = [0, 0.05, 0.10]
RUNS, SIZE, WINDOW = 5, 200_000, 8

def transfer(protocol, data, loss, corrupt=0, reorder=0):
    env = dict(os.environ, LOSS=str(loss), CORRUPT=str(corrupt), REORDER=str(reorder))
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "input.bin"), "wb") as f:
            f.write(data)
        receiver = subprocess.Popen([sys.executable, CLI, "receive", protocol],
                                    cwd=folder, env=env, stdout=subprocess.DEVNULL)
        try:
            time.sleep(0.5)
            start = time.time()
            sender = subprocess.run(
                [sys.executable, CLI, "send", protocol, "input.bin", "--window", str(WINDOW)],
                cwd=folder, env=env, capture_output=True, text=True, timeout=300)
            seconds = time.time() - start
            receiver.wait(timeout=30)
        finally:
            receiver.kill()
            receiver.wait()
        with open(os.path.join(folder, "received.bin"), "rb") as f:
            received = f.read()

    match = hashlib.sha256(received).digest() == hashlib.sha256(data).digest()
    found = re.search(r"Resends: (\d+)", sender.stdout)
    # sender.py prints one "Resend N" line for every timeout
    resends = int(found[1]) if found else len(re.findall(r"^Resend \d+", sender.stdout, re.M))
    return {"ok": sender.returncode == 0 and match, "seconds": seconds, "resends": resends}

def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = os.urandom(SIZE)
    rows = []
    for protocol in NAMES:
        for loss in LOSSES:
            for run in range(1, RUNS + 1):
                r = transfer(protocol, data, loss)
                if not r["ok"]:
                    sys.exit(f"FAILED: {protocol}, loss {loss}, run {run}")
                kbps = SIZE / 1000 / r["seconds"]
                rows.append([protocol, loss, run, round(r["seconds"], 3), round(kbps, 1), r["resends"]])
                print(NAMES[protocol], f"loss={loss:.0%} run={run} {kbps:.1f} KB/s resends={r['resends']}")

    with open("results.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["protocol", "loss", "run", "seconds", "kB_per_s", "resends"])
        out.writerows(rows)

    def median(protocol, loss, column):
        return statistics.median(r[column] for r in rows if r[0] == protocol and r[1] == loss)

    with open("results.md", "w") as f:
        f.write(f"Median of {RUNS} runs, {SIZE // 1000} kB file, window {WINDOW} (Stop-and-Wait: 1).\n\n")
        f.write("| Protocol | Loss | Throughput (kB/s) | Retransmissions |\n|---|---|---|---|\n")
        for protocol in NAMES:
            for loss in LOSSES:
                f.write(f"| {NAMES[protocol]} | {loss:.0%} | {median(protocol, loss, 4)} | {median(protocol, loss, 5)} |\n")

    for column, label, filename in [(4, "Throughput (kB/s)", "throughput.png"),
                                    (5, "Retransmissions", "retransmissions.png")]:
        plt.figure()
        for protocol in NAMES:
            plt.plot([x * 100 for x in LOSSES],
                     [median(protocol, x, column) for x in LOSSES],
                     marker="o", label=NAMES[protocol])
        plt.xlabel("Packet loss (%)")
        plt.ylabel(label)
        if column == 4:
            plt.yscale("log")
        plt.legend()
        plt.savefig(filename)

if __name__ == "__main__":
    main()
