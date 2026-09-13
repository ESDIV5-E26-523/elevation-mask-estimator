from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from mask_estimator.data import Result


def save_msk_csv(outfile: Path, result: Result):
    with open(outfile, "w") as f:
        f.write(f";index,azimuth(φ),elevation(θ)\n")
        f.write(f";elevation mask, all values are in radians\n")
        for i in range(len(result.azimuth)):
            f.write(f"{i:04},{result.azimuth[i]:.5f},{result.elevation[i]:.5f}\n")

# todo: make this plot better / more pretty
def plot_msk(outfile: Path, result: Result):
    fig, ax = plt.subplots(1,1, figsize=(5,8), subplot_kw={"projection": "polar"}, layout="constrained")
    ax.plot(result.azimuth, result.elevation)
    ax.set_rmax(np.pi*0.5)
    ax.grid(True)
    plt.savefig(outfile)