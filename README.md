# CourseBloom: Online Course Recommender (AI-54)

## Problem
A learner types a goal and gets an ordered course path that fits their time.

## Dataset
`data/course_catalogue.csv`: 120 synthetic courses made by `make_data.py`. Providers are fictional.
`data/circular_test.csv` contains a deliberate circular prerequisite.

## AI workflow
1. Groq extracts goal, level, weekly hours, duration and skills as JSON (`prompts/extract.txt`).
2. The learner checks these values.
3. pandas filters courses by skills and level, and adds prerequisites.
4. Groq orders the courses and explains each (`prompts/path.txt`).
5. Python checks IDs, order and total hours. On failure it re-prompts (3 tries in total).

Model: `openai/gpt-oss-120b` (change with `GROQ_MODEL`).

## Run
    pip install -r requirements.txt
    cp .env.example .env      # put your key in .env
    python test_planner.py
    streamlit run app.py

## Deploy
Push to GitHub, create an app at share.streamlit.io with main file `app.py`,
and add `GROQ_API_KEY = "your_key"` under the app's Secrets.

## Test results
See `test-log.md` (to be filled in).

## Improvement and re-test
See `test-log.md` (to be filled in).

## Responsible AI
Only catalogue courses are accepted. No job or certificate is promised. Only the needed rows are sent to the model.
Do not enter personal or confidential data.

## Live app
(add link)
