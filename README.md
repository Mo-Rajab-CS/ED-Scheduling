# ENCS3340 Emergency Department Scheduling

The standard mode optimizes makespan with one server per station.

## Windows setup

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Use the existing interpreter at .venv/Scripts/python.exe in PyCharm.
Run main.py for A, or run these commands from the project folder in PowerShell.

    .\.venv\Scripts\python.exe main.py a --seed 42
    .\.venv\Scripts\python.exe main.py b --seed 42
    .\.venv\Scripts\python.exe main.py c --seed 42

To trace the original round-robin example (94 minutes), change parameters,
or run the automated tests, respectively, use these commands.

    .\.venv\Scripts\python.exe main.py a --trace
    .\.venv\Scripts\python.exe main.py c --population 80 --generations 150 --mutation 0.3 --crossover 0.9 --seed 7
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

## How the search works

Defaults are 60 chromosomes, 100 generations, seed 42, crossover probability
0.9 and swap mutation probability 0.2 per child. Each tournament takes the
best of three random candidates (two for a population of two). Crossover
keeps all occurrences of a subset of patients from one parent and fills
the remaining positions in the other parent's order. One elite survives
unchanged. The history list stores best and mean makespan from generation
zero through the final generation.

Charts open together in interactive Matplotlib windows. Use the toolbar to
zoom or pan. Close the windows to finish, or use --no-show for PNGs only.

    .\.venv\Scripts\python.exe main.py c --no-show

After validation the program prints visits by station in start-time order.
Each run saves gantt.png and convergence.png under results/instance_a/seed_42/
for instance A and seed 42, with corresponding folders for other inputs.
Reusing an instance and seed replaces its charts. Use --output results/trial2
to keep a separate set. The --trace option also prints gene order and only
saves a Gantt chart, since there are no generations in that mode.

Each visit starts once the patient and station
are both available. The decoder does not insert visits into earlier idle gaps.

## Standard makespan lower bound

The lower bound is the larger of the longest patient service total and
the busiest single-server station workload. Repeated visits count separately.
The gap in minutes is makespan minus lower bound. The percentage divides
this gap by the lower bound and multiplies by 100. A positive gap alone
does not establish that a better schedule exists.

## Mutation rate and population size experiments

    .\.venv\Scripts\python.exe experiments.py

Run both comparisons on A, B and C with seeds 42 through 46, crossover
probability 0.90 and 100 generations.

- Vary mutation probability (1%, 20%, 80%) with population fixed at 60.
- Vary population size (10, 60, 150) with mutation fixed at 20%.

Both comparisons use the same runs at population 60 and mutation 20%.
There are 75 unique runs. Larger populations evaluate more chromosomes
per generation, so this compares solutions at a fixed generation count.

Results are saved in results/experiments/three_settings/. Rerunning replaces
the matching files. Each comparison has its own summary CSV and chart.
The charts average the best makespan at each generation over all five seeds.

- summary.csv has one row per distinct configuration and instance. It reports
  the best and mean final makespan, the best run's gap above the lower bound,
  and the average generation when runs first reached their own final best.
- runs.csv contains the settings and final makespan for every seed.
- history.csv records each run's best and population mean for generations 0 to 100.
- Each configuration folder contains the best run's schedule.csv, gantt.png
  and convergence.png. Ties are resolved by taking the first seed.
