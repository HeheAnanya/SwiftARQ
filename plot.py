import csv
import matplotlib.pyplot as plt

rows = [(float(t), float(w)) for t, w in csv.reader(open("cwnd.csv"))]
plt.plot(*zip(*rows))
plt.xlabel("Time (s)")
plt.ylabel("cwnd (packets)")
plt.savefig("cwnd.png")