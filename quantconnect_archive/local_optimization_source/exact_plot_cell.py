import matplotlib.pyplot as plt
import numpy as np

names = ["Decision Tree", "XGBoost", "LightGBM"]
annual_mean_return_pct = [39.3, 24.1, 29.6]
passes = np.array([[0, 1, 0, 0], [0, 0, 0, 0], [0, 1, 0, 0]])
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].bar(names, annual_mean_return_pct, color=["#0f766e", "#2563eb", "#7c3aed"])
axes[0].set_title("V3 annualized mean return BEFORE costs")
axes[0].set_ylabel("Mean daily return x 252 (%)")
axes[0].bar_label(axes[0].containers[0], fmt="%.1f%%")
axes[1].imshow(passes, cmap=plt.matplotlib.colors.ListedColormap(["#fecaca", "#bbf7d0"]), vmin=0, vmax=1, aspect="auto")
axes[1].set_xticks(range(4), ["IC", "Return", "Alpha", "Copy"])
axes[1].set_yticks(range(3), names)
axes[1].set_title("Exact V3 screens: ALL four must pass")
for row in range(3):
    for col in range(4):
        axes[1].text(col, row, "PASS" if passes[row, col] else "FAIL", ha="center", va="center")
fig.suptitle("High portfolio returns do not establish a qualifying timing factor")
plt.tight_layout()
plt.show()

