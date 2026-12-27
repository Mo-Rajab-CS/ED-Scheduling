from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator


class Visualizer:
    """Print the station timetable and save charts for one scheduling run."""

    def __init__(self, title: str, output_dir: Path, interactive: bool = False):
        self.title = title
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.interactive = interactive

    @staticmethod
    def group_by_station(schedule: list[dict]) -> dict[str, list[dict]]:
        order = ["Triage", "Registration", "Lab", "Xray", "Physician",
                 "Observation", "Discharge"]
        grouped = {}
        for visit in schedule:
            grouped.setdefault(visit["station"], []).append(visit)
        for visits in grouped.values():
            visits.sort(key=lambda visit: visit["start"])
        names = [name for name in order if name in grouped]
        names.extend(name for name in grouped if name not in order)
        return {name: grouped[name] for name in names}

    def print_schedule(self, schedule: list[dict]):
        print("\nStation schedule (minutes)")
        for station, visits in self.group_by_station(schedule).items():
            print(station)
            for visit in visits:
                print(f"  {visit['patient']:<8} {visit['start']:>5} - {visit['end']:<5}")
        print(f"Makespan: {max(v['end'] for v in schedule)} minutes")

    def plot_gantt_chart(self, schedule: list[dict]) -> Path:
        grouped = self.group_by_station(schedule)
        makespan = max(visit["end"] for visit in schedule)
        palette = [
            "#145590", "#08776D", "#A04420", "#714CA4", "#A22E5C",
            "#436324", "#056B91", "#804A32", "#424C99", "#9B5703",
            "#256442", "#983B32", "#644075", "#324B5E", "#7A6010",
        ]
        patients = sorted({v["patient"] for v in schedule}, key=lambda pid: (len(pid), pid))
        colors = {pid: palette[i % len(palette)] for i, pid in enumerate(patients)}

        # Only interactive figures need a window managed by pyplot.
        create_figure = plt.figure if self.interactive else Figure
        figure = create_figure(figsize=(14, 1.8 + 0.75 * len(grouped)), layout="constrained")
        ax = figure.subplots()
        ax.set_title(f"{self.title}   |   Makespan {makespan} min",
                     loc="left", pad=18, fontsize=15, weight="bold")
        ax.set_xlabel("Time (minutes)")
        ax.set_xlim(0, makespan)
        ax.set_yticks(range(len(grouped)), labels=list(grouped))
        ax.invert_yaxis()
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#DDE4EA")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8)

        for row, visits in enumerate(grouped.values()):
            ax.axhspan(row - 0.4, row + 0.4, color="#F1F5F9", zorder=0)
            for visit in visits:
                pid = visit["patient"]
                start = visit["start"]
                duration = visit["end"] - start
                ax.barh(row, duration, left=start, height=0.76,
                        color=colors[pid], edgecolor="white")
                narrow = duration / makespan < 0.009 * len(pid)
                ax.text(start + duration / 2, row, pid, ha="center", va="center",
                        rotation=90 if narrow else 0, color="white",
                        fontsize=8 if narrow else 10, weight="bold")

        path = self.output_dir / "gantt.png"
        figure.savefig(path, dpi=160)
        return path

    def plot_convergence(self, history: list[dict]) -> Path:
        generations = [row["generation"] for row in history]
        best = [row["best"] for row in history]
        averages = [row["average"] for row in history]

        create_figure = plt.figure if self.interactive else Figure
        figure = create_figure(figsize=(10, 4.6), layout="constrained")
        ax = figure.subplots()
        ax.set_title(f"{self.title}   |   Best {best[-1]} min",
                     loc="left", pad=16, fontsize=14, weight="bold")
        ax.set_xlabel("Generation")
        ax.set_ylabel("Makespan (minutes)")
        ax.xaxis.set_major_locator(MaxNLocator(nbins=10, integer=True))
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DDE4EA")
        ax.spines[["top", "right"]].set_visible(False)
        marker = "o" if len(history) == 1 else None
        ax.plot(generations, averages, color="#B65322", label="Population average",
                linewidth=1.6, marker=marker)
        ax.step(generations, best, where="post", color="#145590", label="Best",
                linewidth=2.2, marker=marker)
        if len(history) > 1:
            ax.set_xlim(generations[0], generations[-1])
        else:
            ax.set_xticks(generations)
        ax.legend(frameon=False, loc="best")
        path = self.output_dir / "convergence.png"
        figure.savefig(path, dpi=160)
        return path
