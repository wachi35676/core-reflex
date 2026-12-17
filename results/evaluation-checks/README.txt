Extra description of the first runs (33 games) and the follow-up runs (32 games). Not planned, made after the results were known.
ITEMS.txt is the list, written before anything was computed. checks.py reads the saved records and writes checks.json and checks-effect-table.tex.
It first reproduces the 15 planned differences and stops if one of them does not match. Run: python checks.py
python checks.py --games33 adds the replayed OpenArena and writes checks-33.json (33 games in both runs).
After the first run one field was added to item 6, the part in control one step earlier. All other numbers stayed the same.
