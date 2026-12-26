"""Check the ENCS3340 project environment before starting the scheduler."""

import sys
from io import BytesIO

import matplotlib
from matplotlib.figure import Figure


def main():
    print("Python", sys.version.split()[0])
    print("Matplotlib", matplotlib.__version__)
    figure = Figure()
    figure.subplots().barh(["Triage"], [5])
    figure.savefig(BytesIO(), format="png")
    print("Plot test passed. Ready to start the scheduler.")


if __name__ == "__main__":
    main()
