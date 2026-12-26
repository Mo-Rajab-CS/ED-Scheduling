# ENCS3340 Emergency Department Scheduling

This first standard-mode demo traces one round-robin chromosome. Each station
has one server. Fitness is the makespan in minutes. The genetic search is
still to be implemented.

## Windows setup

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Use the existing interpreter at .venv/Scripts/python.exe in PyCharm.
Run main.py for A, or run the following from the project folder in PowerShell.

    .\.venv\Scripts\python.exe main.py a
    .\.venv\Scripts\python.exe main.py b
    .\.venv\Scripts\python.exe main.py c

Rows follow gene order. Each visit starts once the patient and station are
both available. The decoder does not insert visits into earlier idle gaps.
Instance A should finish in 94 minutes.
