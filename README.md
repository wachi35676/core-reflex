# CoRe

CoRe (Coach and Reflex) is an agent that tests first person shooter games. The coach decides where to go and what to collect. The reflex policy aims, fires and moves in a fight. The mixed agents combine the two. This repository holds the agent, the program that played the runs of the thesis, the analysis and the results.

The game adapters and the bugs planted in the games are in a second repository, [thesis-env-eval](https://github.com/wachi35676/thesis-env-eval).

## Folders

| Folder | What is in it |
|---|---|
| `coach/` | The rules of the coach. `coach_fighter.py` is the version of the runs and builds on the other files |
| `core_reflex/` | The reflex policy (`reflex_v3.py`), the agents, and the program that plays one game |
| `oq_trial/` | The episode loop, the counters and the loading of the coach |
| `games/` | One folder for each of the 33 games: the settings of the agent, the play and scoring programs, and the confirmed bugs |
| `runner/` | The program that played the thesis runs, its registry of games, the bug lists and the 66 run files |
| `analysis/` | The analysis of the runs and its plan |
| `results/` | The results and tables of the thesis |
| `docs/` | The run plan, written before the runs, and its amendments |
| `tests/` | Tests that need no game |

Good places to start:

* The reflex policy: `core_reflex/reflex_v3.py`
* The mixes: `runner/runner_f4/vendor/mixlab/`. `split_v3` is the division of labour mix, `handover_v3` the fight handover mix and `handover8_v3` the guarded handover mix. The additions that the coach got later are in `coach_v4.py` to `coach_v7.py` there
* The result tables of the first runs: `results/full-runs-33/tables.txt` for all 33 games, after one crashed episode of irr chung was played again (`docs/run-plan-amendment-irr-chung.txt`), and `results/full-runs/tables.txt` for the 32 games before that
* The follow-up runs, in which the fight handover mix played on new seeds: the plan and its changes in `docs/follow-up-plan.txt`, `results/follow-up-handover-33/tables.txt` for all 33 games, and `results/follow-up-handover/tables.txt` for the 32 games before OpenArena was repaired. `results/follow-up-handover-33/COMPARE-32-33.txt` compares the two
* Checks made after the results were known, such as effect sizes: `results/evaluation-checks/`
* The bugs that count in each game: `runner/lists/`

`core_reflex/` is the version that most games share. Where a game was played with its own version of a file, that file is in `games/<game>/agent/` and replaces the shared one. It is mostly the settings of the game in `config_games.py` and `games.py`. For 17 games, `agent/adapters14/` has a thin layer over the adapter of thesis-env-eval, and the play programs import it as `adapters14`.

## Run the tests

Put the two repositories next to each other and install the packages with `pip install -r requirements.txt`. Then, in this folder on Windows:

```
set PYTHONPATH=.;..\thesis-env-eval
python -m pytest tests oq_trial/tests
python analysis/test_analyse_full_runs.py
```

`tests/test_published_files.py` checks that every play file here has the checksum that the runner recorded for the runs. Two tests in `tests/test_v2.py` and `tests/test_v3.py` load the real coach from the folder it had on the computer of the runs. To run them elsewhere, point `R2` and `PREP` in `oq_trial/frozen_coach.py` to `ufa/coach` and `ufa` of thesis-env-eval. The tests in `runner/tests/` need the games or the recorded runs, so they do not work from this repository alone.

## Run the analysis

```
python analysis/analyse_full_runs.py analyse --manifest MANIFEST.json --out OUT --apply-leave-rule
```

The analysis reads the play records. They take 8.7 GB, so they are not here and are available from the author on request. `results/full-runs/manifest.json` has a checksum for each record. Without the records, the tables can be compared with `results/full-runs/results.json`.

## Paths and checksums

The play files keep the folder paths of the computer that played the runs, because their checksums are part of the run plan. To play a game again, these paths must be changed, and the game must be installed and patched first. `games/files.csv` gives, for each play file, its place here, its place on that computer and its checksum.

Commit ids in the thesis refer to this repository. Ids inside files and commit messages written during the work can refer to the working repository.

## What is not here

This is a cleaned extract of the working repository, in which logs, working notes and experiments that the thesis does not use are left out. The games are not included, since each is free from its own project. The play records are left out for their size.
