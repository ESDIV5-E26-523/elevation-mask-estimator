from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

def calc_r_max(
        r_vals: npt.NDArray[np.float64],
        tick_size: int
    ) -> int:
    m_val = np.max(r_vals)
    int_m = int(m_val)
    modulus = int_m % tick_size
    r_max = int_m + (tick_size - modulus if modulus!=0 else 0)
    return r_max

def load_data(
        csv: Path
    ) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    data = np.genfromtxt(
        csv,
        delimiter=",",
        comments=";",
        dtype=np.float64,
    )
    azimuth = data[:, 1]
    elevation = data[:, 2]
    return azimuth, elevation

def configure_polar(
        ax,
        azimuth: npt.NDArray[np.float64],
        elevation: npt.NDArray[np.float64],
        r_max: int,
    ) -> None:
    if r_max > 0:
        ax.set_rlim(bottom=0, top=r_max)
        f_col = "tab:blue"
        p_col = "w"
    else:
        ax.set_rlim(bottom=abs(r_max), top=0)
        f_col = "w"
        p_col = "tab:blue"

    ax.set_facecolor(f_col)
    ax.fill(azimuth, elevation, p_col)

    ax.set_rlabel_position(-22.5)

    rticks = range(0, abs(r_max), 15)
    ax.set_rticks(rticks, labels=[f"{r}°" for r in rticks])

    ax.set_thetagrids(
        range(0, 360, 45),
        ("E", "SE", "S", "SW", "W", "NW", "N", "NE"),
    )
    ax.set_theta_direction(-1)

def rev_plot_msk(
        azimuth: npt.NDArray[np.float64],
        elevation: npt.NDArray[np.float64],
        outfile: Path | None = None,
    ) -> None:
    ele_deg = np.rad2deg(elevation)

    fig, ax = plt.subplots(
        subplot_kw={"projection": "polar"},
        figsize=(6,6),
    )
    configure_polar(ax, azimuth, ele_deg, -calc_r_max(ele_deg, 15))

    if outfile:
        fig.savefig(outfile)
    plt.show()
    plt.close(fig)

def plot_msk(
        azimuth: npt.NDArray[np.float64],
        elevation: npt.NDArray[np.float64],
        outfile: Path | None = None,
    ) -> None:
    ele_deg = np.rad2deg(elevation)

    fig, ax = plt.subplots(
        subplot_kw={"projection": "polar"},
        figsize=(6,6),
    )
    configure_polar(ax, azimuth, ele_deg, -90)

    if outfile:
        fig.savefig(outfile)
    plt.show()
    plt.close(fig)

def plot_msk_comp(
        azimuth: npt.NDArray[np.float64],
        elevation: npt.NDArray[np.float64],
        title: str,
        outfile: Path | None = None,
    ) -> None:
    ele_deg = np.rad2deg(elevation)

    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3,
        subplot_kw={"projection": "polar"},
        figsize=(18, 6),
    )

    configure_polar(ax1, azimuth, ele_deg, calc_r_max(ele_deg, 15))
    ax1.set_title("Elevation angle capped at max blocked angle")
    configure_polar(ax2, azimuth, ele_deg, 90)
    ax2.set_title("Elevation angle capped at 90°")
    configure_polar(ax3, azimuth, ele_deg, -90)
    ax3.set_title("Elevation angle capped at 90° (reversed)")

    fig.suptitle(title, fontsize=16)
    fig.tight_layout()
    if outfile:
        fig.savefig(outfile)
    plt.show()
    plt.close(fig)

root = Path(__file__).parent

def main() -> None:
    azimuth, elevation = load_data(root / "mask_no_trees.csv")
    plot_msk(azimuth, elevation, outfile=root / "no_trees.svg")
    # plot_msk_comp(azimuth, elevation, "Polar plot of antenna sky visibility (blue) without trees")

    azimuth, elevation = load_data(root / "mask_trees.csv")
    plot_msk(azimuth, elevation, outfile=root / "trees.svg")
    # plot_msk_comp(azimuth, elevation, "Polar plot of antenna sky visibility (blue) with trees")


if __name__ == "__main__":
    main()