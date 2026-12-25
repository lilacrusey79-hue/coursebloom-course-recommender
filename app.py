
import json
import os
import random
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

import planner

load_dotenv()
st.set_page_config(
    page_title="CourseBloom | AI Course Planner",
    page_icon="💙",
    layout="wide"
)


def secret(name, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name, default)


def ask_json(client, prompt_file, payload):
    res = client.chat.completions.create(
        model=secret("GROQ_MODEL", "openai/gpt-oss-120b"),
        messages=[
            {
                "role": "system",
                "content": Path(__file__).parent.joinpath(
                    "prompts", prompt_file
                ).read_text()
            },
            {
                "role": "user",
                "content": json.dumps(payload)
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
        reasoning_effort="low",
        max_completion_tokens=4000,
    )

    data = json.loads(res.choices[0].message.content or "")

    if not isinstance(data, dict):
        raise ValueError("The AI reply was not a JSON object.")

    return data


def number(value, default, low, high):
    try:
        return float(min(max(float(value), low), high))
    except (TypeError, ValueError):
        return float(default)


# --------------------------------------------------
# COURSEBLOOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Montserrat:wght@700;800&display=swap');

/* MAIN BACKGROUND */
.stApp {
    background: #FFFFFF !important;
    color: #175653 !important;
}

/* SIDEBAR - ORIGINAL DESIGN */
[data-testid="stSidebar"] {
    background: #175653;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] button p {
    color: #175653 !important;
}

/* SECTION HEADINGS */
.stApp h3 {
    background: #175653;
    color: #FFFFFF !important;
    display: inline-block;
    padding: 6px 18px;
    text-transform: uppercase;
    font-family: Montserrat, sans-serif;
    font-size: 1.15rem;
}

/* GENERAL TEXT */
[data-testid="stMain"] {
    color: #175653 !important;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4,
[data-testid="stMain"] h5,
[data-testid="stMain"] h6,
[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] li,
[data-testid="stMain"] summary,
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stMetricLabel"] p,
[data-testid="stMain"] [data-testid="stMetricValue"],
[data-testid="stMain"] [data-testid="stText"] {
    color: #175653 !important;
}

/* CARDS - ORIGINAL WHITE DESIGN */
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMetric"],
[data-testid="stExpander"] {
    background: #FFFFFF;
}

[data-testid="stMetricValue"] {
    color: #175653 !important;
}

/* HERO SECTION - ORIGINAL DESIGN */
.hero {
    position: relative;
    overflow: hidden;
    padding: 20px 4px 26px;
    min-height: 230px;
}

.hero .script {
    font-family: 'Great Vibes', cursive;
    font-size: 5rem;
    line-height: 1;
    color: #175653;
}

.hero .big {
    font-family: Montserrat, sans-serif;
    font-weight: 800;
    font-size: clamp(2.6rem, 7vw, 4.6rem);
    line-height: 1;
    color: #175653;
}

.hero .sub {
    max-width: 430px;
    margin-top: 14px;
    color: #175653;
}

.hero .circle {
    position: absolute;
    right: -40px;
    top: -30px;
    width: 270px;
    height: 270px;
    border-radius: 50%;
    background: #175653;
    border: 12px solid #FFFFFF;
    box-shadow: 0 0 0 14px #175653;
}

.hero .dots {
    position: absolute;
    right: 250px;
    bottom: 0;
    width: 130px;
    height: 60px;
    background: radial-gradient(#175653 4px, transparent 5px) 0 0/22px 20px;
}

@media (max-width: 800px) {
    .hero .circle,
    .hero .dots {
        display: none;
    }
}

.hero .sub {
    max-width: min(430px, 55%) !important;
}

/* BUTTONS */
.stApp button[kind="secondary"],
.stApp [data-testid="stBaseButton-secondary"] {
    background: #FFFFFF;
    border: 2px solid #175653;
}

.stApp button[kind="secondary"] p,
.stApp [data-testid="stBaseButton-secondary"] p {
    color: #175653 !important;
}

.stApp button[kind="primary"],
.stApp [data-testid="stBaseButton-primary"] {
    background: #175653;
    border-color: #175653;
}

.stApp button[kind="primary"] p,
.stApp [data-testid="stBaseButton-primary"] p {
    color: #FFFFFF !important;
}

/* INPUTS */
.stApp textarea,
.stApp input,
.stApp [data-baseweb="textarea"],
.stApp [data-baseweb="input"],
.stApp [data-baseweb="base-input"],
.stApp [data-baseweb="select"] > div,
.stApp [data-testid="stFileUploaderDropzone"] {
    background: #FFFFFF !important;
    color: #175653 !important;
}

.stApp textarea::placeholder {
    color: #667777 !important;
}

.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] div {
    color: #175653;
}

/* DROPDOWNS */
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li {
    background: #FFFFFF !important;
    color: #175653 !important;
}

/* TABS */
.stApp [data-baseweb="tab"] p {
    color: #175653 !important;
}

/* ALERTS AND OUTCOME PROMPTS */
.stApp [data-testid="stAlert"] > div,
.stApp [data-testid="stAlertContainer"] {
    background: #FFFFFF !important;
}

.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] li {
    color: #175653 !important;
}

/* HEADER */
[data-testid="stHeader"] {
    background: #FFFFFF !important;
}

[data-testid="stHeader"] * {
    color: #175653 !important;
}

/* EXPANDERS AND METRICS */
.stApp [data-testid="stMetricValue"],
[data-testid="stExpander"] summary * {
    color: #175653 !important;
}

/* JSON AND CODE OUTPUT */
[data-testid="stJson"],
[data-testid="stCode"] {
    background: #FFFFFF !important;
    color: #175653 !important;
}

/* DATAFRAME */
[data-testid="stMain"] [data-testid="stDataFrame"] {
    background: #FFFFFF !important;
}

</style>

<div class="hero">
    <div class="circle"></div>
    <div class="dots"></div>
    <div class="script">Online</div>
    <div class="big">COURSE</div>
    <div class="sub">
        CourseBloom turns your goal and free time into a course path
        in the right order.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# MOTIVATIONAL QUOTES
# --------------------------------------------------

QUOTES = [
    "💙 Great things happen when you stay consistent.",
    "🌟 Every expert was once a beginner.",
    "🎯 Small progress every day leads to big results.",
    "💡 Learn today. Build tomorrow.",
]

if "quote" not in st.session_state:
    st.session_state.quote = random.choice(QUOTES)

st.info(st.session_state.quote)


# --------------------------------------------------
# COURSE CATALOGUE
# --------------------------------------------------

SAMPLE = Path(__file__).parent / "data" / "course_catalogue.csv"

with st.sidebar:
    st.header("Course catalogue")

    file = st.file_uploader(
        "Upload course_catalogue.csv",
        type="csv"
    )

    use_sample = st.toggle(
        "Use sample catalogue",
        value=True,
        disabled=file is not None
    )

    st.caption(
        "The path is a suggestion, not a guarantee of a job. "
        "Do not enter personal or confidential data."
    )

source = file or (SAMPLE if use_sample else None)

if source is None:
    st.info(
        "Upload a catalogue in the sidebar, or switch on the sample catalogue."
    )
    st.stop()

source_id = file.file_id if file else "sample"

try:
    df = planner.clean_catalogue(pd.read_csv(source))

except (
    ValueError,
    pd.errors.ParserError,
    pd.errors.EmptyDataError
) as e:
    st.error(f"Cannot use this file. {e}")
    st.stop()


# --------------------------------------------------
# CATALOGUE OVERVIEW
# --------------------------------------------------

a, b, c = st.columns(3)

a.metric("Courses", len(df), border=True)
b.metric("Skills", len(planner.all_skills(df)), border=True)
c.metric("Total hours", f"{df.hours.sum():,.0f}", border=True)


with st.expander("Browse the catalogue"):

    f1, f2 = st.columns(2)

    levels = f1.multiselect(
        "Level",
        planner.LEVELS,
        default=planner.LEVELS
    )

    picked = f2.multiselect(
        "Skills",
        planner.all_skills(df)
    )

    view = df[df.level.isin(levels)]

    if picked:
        view = view[
            view.skills_taught.apply(
                lambda t: bool(set(picked) & set(t.split(";")))
            )
        ]

    st.dataframe(view, hide_index=True)


bad = planner.bad_courses(df)

if bad:
    st.warning(
        "Circular or missing prerequisites. "
        f"These courses are excluded: {', '.join(bad)}"
    )


# --------------------------------------------------
# GROQ API CONFIGURATION
# --------------------------------------------------

key = secret("GROQ_API_KEY")

if not key:
    st.error(
        "GROQ_API_KEY not found. Add it to .env or Streamlit Secrets."
    )
    st.stop()

client = Groq(api_key=key)


# --------------------------------------------------
# STEP 1: DESCRIBE YOUR GOAL
# --------------------------------------------------

st.subheader("1. Describe your goal")

EXAMPLES = {
    "Data analyst": (
        "Become a data analyst in 3 months. "
        "I am a beginner with 8 hours a week."
    ),
    "Web developer": (
        "Become a web developer in 6 months. "
        "I am a beginner with 6 hours a week."
    ),
    "Machine learning": (
        "I know some Python. Learn machine learning "
        "in 4 months, 10 hours a week."
    ),
}

for col, (name, text) in zip(st.columns(3), EXAMPLES.items()):

    if col.button(name, width="stretch"):
        st.session_state.goal_box = text


goal = st.text_area(
    "Your goal",
    key="goal_box",
    placeholder=(
        "Become a data analyst in 3 months. "
        "I am a beginner with 8 hours a week."
    ),
    max_chars=500
)


if st.button("Read my goal", type="primary"):

    st.session_state.pop("result", None)
    st.session_state.pop("info", None)

    if not goal.strip():
        st.warning("Type your goal first.")

    else:
        try:
            with st.spinner("Reading your goal..."):

                st.session_state.info = ask_json(
                    client,
                    "extract.txt",
                    {
                        "message": goal,
                        "AVAILABLE_SKILLS": planner.all_skills(df)
                    }
                )

            st.session_state.goal = goal
            st.session_state.run = st.session_state.get("run", 0) + 1

        except Exception as e:
            st.error(
                "Could not read the goal. Please try again. "
                f"({type(e).__name__}: {e})"
            )


# --------------------------------------------------
# STEP 2: CHECK YOUR DETAILS
# --------------------------------------------------

info = st.session_state.get("info")

if not info:
    st.stop()

st.subheader("2. Check your details")

with st.expander("Extracted JSON"):
    st.json(info)


if (
    info.get("weekly_hours") is None
    or info.get("duration_weeks") is None
):
    st.info(
        "You did not give both weekly hours and duration. "
        "Check the defaults below."
    )


run = st.session_state.run

skills_list = planner.all_skills(df)

level = info.get("current_level")

a, b, c = st.columns(3)

level = a.selectbox(
    "Current level",
    planner.LEVELS,
    planner.LEVELS.index(level)
    if level in planner.LEVELS else 0,
    key=f"l{run}"
)

weekly = b.number_input(
    "Hours per week",
    1.0,
    80.0,
    number(info.get("weekly_hours"), 5, 1, 80),
    key=f"w{run}"
)

weeks = c.number_input(
    "Weeks",
    1.0,
    104.0,
    number(info.get("duration_weeks"), 12, 1, 104),
    key=f"d{run}"
)


found = (
    info.get("skills")
    if isinstance(info.get("skills"), list)
    else []
)

skills = st.multiselect(
    "Target skills",
    skills_list,
    [s for s in skills_list if s in found],
    key=f"s{run}"
)

done = st.multiselect(
    "Courses already completed (optional)",
    df.course_id,
    format_func=dict(
        zip(
            df.course_id,
            df.course_id + " - " + df.title
        )
    ).get
)


budget = weekly * weeks

settings = (
    st.session_state.goal,
    level,
    weekly,
    weeks,
    tuple(skills),
    tuple(done),
    source_id
)

st.caption(f"Time available: {budget:g} hours")


# --------------------------------------------------
# BUILD LEARNING PATH
# --------------------------------------------------

if st.button("Build my path", type="primary"):

    st.session_state.pop("result", None)

    if not skills:
        st.warning(
            "No matching skills. Pick at least one target skill "
            "from the catalogue."
        )
        st.stop()

    cands, relevant = planner.find_candidates(
        df,
        skills,
        level,
        set(done),
        budget
    )

    if relevant.empty:
        st.warning(
            "No usable courses match these skills and level."
        )
        st.stop()

    if cands.empty:
        st.error(
            f"No course fits in {budget:g} hours with its prerequisites. "
            "Add more hours or weeks."
        )
        st.stop()

    payload = {
        "goal": st.session_state.goal,
        "BUDGET_HOURS": budget,
        "COMPLETED": done,
        "CANDIDATES": cands[
            [
                "course_id",
                "title",
                "level",
                "hours",
                "skills_taught",
                "prerequisite_id"
            ]
        ].to_dict("records"),
    }

    errors = []

    try:
        with st.spinner("Building and checking your path..."):

            for attempt in range(1, 4):

                try:
                    path = ask_json(
                        client,
                        "path.txt",
                        payload
                    ).get("path")

                    errors = planner.validate_path(
                        path,
                        cands,
                        set(done),
                        budget
                    )

                except ValueError as e:
                    errors = [f"Invalid JSON: {e}"]

                if not errors:
                    st.session_state.result = (
                        settings,
                        path,
                        attempt,
                        float(relevant.hours.sum())
                    )
                    break

                payload["FIX_THESE_ERRORS_FROM_LAST_TRY"] = errors

        if errors:
            st.error(
                "The AI could not produce a valid path in 3 tries:\n- "
                + "\n- ".join(errors)
            )

    except Exception as e:
        st.error(
            "Groq API error. Please try again. "
            f"({type(e).__name__}: {e})"
        )


# --------------------------------------------------
# STEP 3: YOUR LEARNING PATH
# --------------------------------------------------

result = st.session_state.get("result")

if not result or result[0] != settings:
    st.stop()


_, path, attempt, relevant_hours = result

path_df = (
    df.set_index("course_id")
    .loc[[p["course_id"] for p in path]]
    .reset_index()
)

total = path_df.hours.sum()


st.subheader("3. Your learning path")

x, y, z = st.columns(3)

x.metric("Path hours", f"{total:g}", border=True)
y.metric("Available hours", f"{budget:g}", border=True)
z.metric("Spare hours", f"{budget - total:g}", border=True)


st.progress(
    min(float(total / budget), 1.0),
    text=f"{total / budget:.0%} of your time used"
)

st.success(
    f"Passed prerequisite order and time checks (attempt {attempt})."
)


if relevant_hours > budget:

    st.warning(
        f"All related courses need {relevant_hours:g} hours, "
        f"but you have {budget:g}. "
        "This path covers only part of them."
    )


taught = set(";".join(path_df.skills_taught).split(";"))

gaps = [s for s in skills if s not in taught]

if gaps:
    st.warning(
        f"Not covered by this path: {', '.join(gaps)}"
    )


# --------------------------------------------------
# WEEKLY SCHEDULE AND TIMELINE
# --------------------------------------------------

schedule = planner.weekly_schedule(path_df, weekly)

labelled = planner.weekly_schedule(
    path_df.assign(
        title=[
            f"{i}. {t}"
            for i, t in enumerate(path_df.title, 1)
        ]
    ),
    weekly
)

spans = (
    labelled.groupby("Course", sort=False)
    .Week.agg(["min", "max"])
    .reset_index()
)

spans["start"] = spans["min"] - 1
spans["end"] = spans["max"]


path_tab, time_tab, week_tab = st.tabs(
    ["Courses", "Timeline", "Weekly schedule"]
)


# --------------------------------------------------
# COURSES TAB
# --------------------------------------------------

with path_tab:

    for step, (item, row) in enumerate(
        zip(path, path_df.itertuples()),
        1
    ):

        with st.container(border=True):

            st.markdown(
                f"**Step {step}: {row.title}**"
            )

            st.caption(
                f"{row.course_id} | {row.provider} | "
                f"{row.level} | {row.hours:g} hours"
            )

            st.text(item["reason"])


# --------------------------------------------------
# TIMELINE TAB
# --------------------------------------------------

with time_tab:

    st.vega_lite_chart(
        spans,
        {
            "mark": {
                "type": "bar",
                "cornerRadius": 4
            },
            "encoding": {
                "y": {
                    "field": "Course",
                    "type": "nominal",
                    "sort": None,
                    "title": None,
                    "axis": {
                        "labelLimit": 260
                    }
                },
                "x": {
                    "field": "start",
                    "type": "quantitative",
                    "title": "Weeks from start"
                },
                "x2": {
                    "field": "end"
                },
            },
        }
    )

    st.caption(
        "Courses that share a week are studied one after the other."
    )


# --------------------------------------------------
# WEEKLY SCHEDULE TAB
# --------------------------------------------------

with week_tab:

    st.dataframe(
        schedule,
        hide_index=True
    )

    st.download_button(
        "Download schedule",
        schedule.to_csv(index=False),
        "schedule.csv",
        "text/csv"
    )
