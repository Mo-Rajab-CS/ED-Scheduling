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

Output rows follow gene order. Each visit starts once the patient and station
are both available. The decoder does not insert visits into earlier idle gaps.
