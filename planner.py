"""All filtering, totals and checks. No LLM calls here."""
import pandas as pd

REQUIRED = ["course_id", "title", "provider", "level", "hours", "skills_taught", "prerequisite_id"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]


def clean_catalogue(df):
    """Return a cleaned copy, or raise ValueError with a readable message."""
    df = df.rename(columns=lambda c: str(c).strip().lower())
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("The file has no course rows.")
    df = df[REQUIRED].fillna("")
    for col in REQUIRED:
        if col != "hours":
            df[col] = df[col].astype(str).str.strip()
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce")
    df["level"] = df["level"].str.title()
    if (df.course_id == "").any() or df.course_id.duplicated().any():
        raise ValueError("Every course_id must be filled in and unique.")
    if not df.hours.gt(0).all():
        raise ValueError("Every 'hours' value must be a number above 0.")
    if not df.level.isin(LEVELS).all():
        raise ValueError(f"'level' must be one of: {', '.join(LEVELS)}")
    return df


def all_skills(df):
    s = df.skills_taught.str.split(";").explode().str.strip()
    return sorted(s[s != ""].unique())


def chain(cid, prereq, done):
    """Courses needed to take cid, in order. None if circular or broken."""
    path, seen = [], set()
    while cid and cid not in done:
        if cid in seen or cid not in prereq:
            return None
        seen.add(cid)
        path.append(cid)
        cid = prereq[cid]
    return path[::-1]


def bad_courses(df):
    prereq = dict(zip(df.course_id, df.prerequisite_id))
    return [c for c in df.course_id if chain(c, prereq, set()) is None]


def find_candidates(df, skills, level, done, budget, limit=40):
    """Return (courses whose full chain fits the budget, all relevant courses)."""
    prereq = dict(zip(df.course_id, df.prerequisite_id))
    hours = dict(zip(df.course_id, df.hours))
    wanted = {s.lower() for s in skills}
    match = df.skills_taught.apply(
        lambda t: bool(wanted & {x.strip().lower() for x in t.split(";")}))
    level_ok = df.level.map(LEVELS.index) >= LEVELS.index(level)
    targets = df[match & level_ok & ~df.course_id.isin(done)]
    targets = targets.sort_values("level", key=lambda s: s.map(LEVELS.index), kind="stable")

    relevant, fits = set(), []
    for cid in targets.course_id:
        c = chain(cid, prereq, done)
        if c is None:
            continue
        relevant.update(c)
        new = [x for x in c if x not in fits]
        if sum(hours[x] for x in c) <= budget and len(fits) + len(new) <= limit:
            fits += new
    return df[df.course_id.isin(fits)], df[df.course_id.isin(relevant)]


def validate_path(path, candidates, done, budget):
    """Return a list of problems. An empty list means the path is valid."""
    if not isinstance(path, list) or not path:
        return ["'path' must be a non-empty list."]
    if not all(isinstance(p, dict) and isinstance(p.get("course_id"), str) for p in path):
        return ["Each path item needs a text 'course_id' and 'reason'."]
    info = candidates.set_index("course_id")
    errors, seen = [], set(done)
    for item in path:
        cid = item["course_id"]
        if cid not in info.index:
            errors.append(f"{cid} is not in the candidate list.")
            continue
        if cid in seen:
            errors.append(f"{cid} is repeated or already completed.")
        pre = info.at[cid, "prerequisite_id"]
        if pre and pre not in seen:
            errors.append(f"{cid} needs {pre} earlier in the path.")
        if not str(item.get("reason", "")).strip():
            errors.append(f"{cid} has no reason.")
        seen.add(cid)
    ids = [p["course_id"] for p in path]
    total = info.hours[info.index.isin(ids)].sum()
    if total > budget:
        errors.append(f"Total is {total:g} hours but the limit is {budget:g}.")
    return errors


def weekly_schedule(path_df, weekly_hours):
    """Split course hours into weeks, in path order."""
    rows, week, left = [], 1, weekly_hours
    for r in path_df.itertuples():
        remaining = r.hours
        while remaining > 1e-9:
            use = min(remaining, left)
            rows.append({"Week": week, "Course": r.title, "Hours": round(use, 1)})
            remaining -= use
            left -= use
            if left <= 1e-9:
                week, left = week + 1, weekly_hours
    return pd.DataFrame(rows)
