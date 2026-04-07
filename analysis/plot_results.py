import pandas as pd
import matplotlib.pyplot as plt
import os

RESULTS_DIR = "spark/results"
PLOTS_DIR = f"{RESULTS_DIR}/plots"

os.makedirs(PLOTS_DIR, exist_ok=True)

df = pd.read_csv(f"{RESULTS_DIR}/metrics.csv")

colors = ["gray" if "BASE" in x else "green" for x in df["experiment"]]



# TOTAL TIME

plt.figure()
plt.bar(df["experiment"], df["total_time"], color=colors)

plt.title("Total Execution Time")
plt.xlabel("Experiment")
plt.ylabel("Seconds")
plt.grid(axis='y')

for i, v in enumerate(df["total_time"]):
    plt.text(i, v, f"{v:.2f}", ha='center')

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(f"{PLOTS_DIR}/total_time.png")
plt.close()


# TRANSFORM TIME

plt.figure()
plt.bar(df["experiment"], df["transform_time"], color=colors)

plt.title("Transform Time")
plt.xlabel("Experiment")
plt.ylabel("Seconds")
plt.grid(axis='y')

for i, v in enumerate(df["transform_time"]):
    plt.text(i, v, f"{v:.2f}", ha='center')

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(f"{PLOTS_DIR}/transform_time.png")
plt.close()


# RAM

plt.figure()
plt.bar(df["experiment"], df["ram_end"], color=colors)

plt.title("RAM Usage")
plt.xlabel("Experiment")
plt.ylabel("MB")
plt.grid(axis='y')

for i, v in enumerate(df["ram_end"]):
    plt.text(i, v, f"{v:.1f}", ha='center')

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(f"{PLOTS_DIR}/ram.png")
plt.close()


# SPEEDUP

def calc_speedup(base, opt):
    t_base = df[df["experiment"] == base]["transform_time"].values[0]
    t_opt = df[df["experiment"] == opt]["transform_time"].values[0]
    return t_base / t_opt

speedups = [
    calc_speedup("1DN_BASE", "1DN_OPT"),
    calc_speedup("3DN_BASE", "3DN_OPT"),
    calc_speedup("BIG_BASE", "BIG_OPT"),
]

labels = ["1DN", "3DN", "BIG"]

plt.figure()
plt.bar(labels, speedups)

plt.title("Speedup (BASE / OPT)")
plt.ylabel("Times Faster")
plt.grid(axis='y')

for i, v in enumerate(speedups):
    plt.text(i, v, f"{v:.2f}x", ha='center')

plt.savefig(f"{PLOTS_DIR}/speedup.png")
plt.close()



# READ vs TRANSFORM

plt.figure()

read = df["read_time"]
transform = df["transform_time"]

plt.bar(df["experiment"], read, label="Read")
plt.bar(df["experiment"], transform, bottom=read, label="Transform")

plt.title("Read vs Transform Time")
plt.xlabel("Experiment")
plt.ylabel("Seconds")
plt.legend()
plt.grid(axis='y')

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(f"{PLOTS_DIR}/read_vs_transform.png")
plt.close()


print("All plots saved!")