import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

names = ["Decision Tree", "XGBoost", "LightGBM"]
returns_pct = [-2.0366, -3.0174, -2.7883]
passed = np.array([[1, 0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 1]])
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].bar(names, returns_pct, color=["#0f766e", "#2563eb", "#7c3aed"])
axes[0].axhline(0, color="black", linewidth=.7)
axes[0].set_ylabel("Mean daily return x 252 (%)")
axes[0].set_title("Original direction BEFORE costs, 2023–2025")
axes[0].bar_label(axes[0].containers[0], fmt="%.2f%%", padding=3)
axes[1].imshow(passed, cmap=ListedColormap(["#fecaca", "#bbf7d0"]), vmin=0, vmax=1, aspect="auto")
axes[1].set_xticks(range(4), ["IC", "Return", "Alpha", "Copy"])
axes[1].set_yticks(range(3), names)
axes[1].set_title("Exact V3: all four screens must pass")
for i in range(3):
    for j in range(4):
        axes[1].text(j, i, "PASS" if passed[i,j] else "FAIL", ha="center", va="center")
plt.tight_layout()
plt.show()

