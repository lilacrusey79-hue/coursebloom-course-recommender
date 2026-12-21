"""Creates the synthetic sample data. Run: python make_data.py"""
import pandas as pd

TRACKS = {
    "Data Analysis": ["Excel", "SQL", "Python", "Statistics", "Data Visualization"],
    "Web Development": ["HTML", "CSS", "JavaScript", "React", "Node.js"],
    "Machine Learning": ["Python for ML", "Linear Algebra", "Scikit-learn", "Deep Learning", "MLOps"],
    "Cloud": ["Linux", "Networking", "AWS", "Docker", "Kubernetes"],
    "Cybersecurity": ["Security Basics", "Network Security", "Cryptography", "Ethical Hacking", "Incident Response"],
    "Mobile Development": ["Kotlin", "Swift", "Flutter", "Mobile UI", "Firebase"],
    "Design": ["Figma", "UX Research", "Wireframing", "Typography", "Prototyping"],
    "Business": ["Communication", "Project Management", "Agile", "Digital Marketing", "Finance Basics"],
}
LEVELS = {"Beginner": 8, "Intermediate": 12, "Advanced": 16}
PROVIDERS = ["SampleLearn", "DemoAcademy", "PracticeHub"]

rows = []
for track, topics in TRACKS.items():
    for i, topic in enumerate(topics):
        previous = ""
        for level, base in LEVELS.items():
            n = len(rows) + 1
            cid = f"C{n:03d}"
            rows.append([cid, f"{topic}: {level}", PROVIDERS[n % 3], level,
                         base + 2 * (i % 3), f"{topic};{track}", previous])
            previous = cid

cols = ["course_id", "title", "provider", "level", "hours", "skills_taught", "prerequisite_id"]
df = pd.DataFrame(rows, columns=cols)
df.to_csv("data/course_catalogue.csv", index=False)
bad = df.copy()
bad.loc[bad.course_id == "C001", "prerequisite_id"] = "C003"  # C001 -> C003 -> C002 -> C001
bad.to_csv("data/circular_test.csv", index=False)
print(len(df), "rows")
