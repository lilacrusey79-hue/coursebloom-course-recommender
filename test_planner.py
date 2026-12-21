"""Offline checks of the Python rules (no API key needed). Run: python test_planner.py"""
import pandas as pd
import planner

df = planner.clean_catalogue(pd.read_csv("data/course_catalogue.csv"))
assert len(df) >= 100 and not planner.bad_courses(df)
cands, rel = planner.find_candidates(df, ["SQL"], "Beginner", set(), 100)
ids = list(cands.course_id)
good = [{"course_id": i, "reason": "x"} for i in ids]
assert planner.validate_path(good, cands, set(), 100) == []
assert planner.validate_path(good[::-1], cands, set(), 100)              # wrong order
assert planner.validate_path(good, cands, set(), 5)                      # over budget
assert planner.validate_path([{"course_id": "FAKE", "reason": "x"}], cands, set(), 100)
assert planner.find_candidates(df, ["SQL"], "Beginner", set(), 2)[0].empty
assert planner.weekly_schedule(cands, 7).Hours.sum() == cands.hours.sum()
circ = planner.clean_catalogue(pd.read_csv("data/circular_test.csv"))
assert planner.bad_courses(circ) == ["C001", "C002", "C003"]
try:
    planner.clean_catalogue(pd.DataFrame({"a": [1]}))
    raise SystemExit("wrong file was accepted")
except ValueError:
    pass
print("All offline checks passed")
