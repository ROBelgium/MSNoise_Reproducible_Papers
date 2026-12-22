import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ours = pd.read_csv("analysis/step_04_1.csv", index_col=0).iloc[:, 0]
ours.index = [i.split(".")[1] for i in ours.index]
# read by eye from Donaldson et al. 2019 Fig. 3C (approximate, +-0.05 %; KOLL/FLAT +-0.1 %)
paper = {"FLUR": 0.78, "KVER": 0.50, "HRIM": 0.30, "LIND": 0.12, "KOLL": -0.15, "FLAT": -0.20, "VONK": -0.27, "TOHR": -0.52}
common = [s for s in paper if s in ours.index]
x = np.array([paper[s] for s in common]); y = ours[common].values
r = np.corrcoef(x, y)[0, 1]
fig, ax = plt.subplots(figsize=(5.2, 5))
ax.plot([-1, 1.2], [-1, 1.2], color="0.7", lw=0.8)
ax.scatter(x, y, color="C3", zorder=3)
for s, a, b in zip(common, x, y): ax.annotate(s, (a, b), xytext=(4, 2), textcoords="offset points", fontsize=8)
ax.set_xlabel("Donaldson et al. 2019, Fig. 3C, read by eye (%)"); ax.set_ylabel("MSNoise 2, paper settings (%)")
ax.set_title(f"0.4-1 Hz dv/v step across the 2014 dyke\n(Mar-Jul 2015 minus Mar-Jul 2014, stretching); r = {r:.2f}", fontsize=9)
ax.set_aspect("equal"); fig.tight_layout(); fig.savefig("analysis/step_cmp.png", dpi=110)
print("r", round(r, 3)); print(pd.DataFrame({"paper": paper, "ours": ours.reindex(paper.keys()).round(2)}))
