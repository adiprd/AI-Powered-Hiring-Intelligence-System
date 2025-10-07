#!/usr/bin/env python3
"""
generate_hiring_files.py

Generates 4 realistic synthetic hiring files for N candidates:
 - personal_data.xlsx
 - cv_data.xlsx
 - interview_data.xlsx
 - practical_test_data.xlsx

Author: Professional synthetic data generator (script)
"""

import random
import hashlib
from datetime import datetime, timedelta
from faker import Faker
import pandas as pd
import numpy as np
import textwrap

# -------- Configuration --------
N = 1000  # number of candidates to synthesize; change as needed
OUTPUT_PREFIX = "hiring"  # files will be hiring_personal_data.xlsx etc.
RANDOM_SEED = 42

# set seeds for reproducibility
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
fake = Faker()
Faker.seed(RANDOM_SEED)

# -------- Helper pools & templates --------
POSITIONS = [
    "Data Scientist", "Machine Learning Engineer", "Software Engineer",
    "Backend Developer", "Frontend Developer", "DevOps Engineer",
    "Data Engineer", "Product Manager", "Business Analyst", "QA Engineer"
]

SKILLS = [
    "Python", "SQL", "Pandas", "NumPy", "TensorFlow", "PyTorch",
    "Scikit-Learn", "Docker", "Kubernetes", "AWS", "GCP", "Spark",
    "REST APIs", "Microservices", "React", "Node.js", "Linux", "Git"
]

CERTIFICATIONS = [
    "AWS Certified Solutions Architect", "GCP Professional Data Engineer",
    "Certified Kubernetes Administrator", "Scrum Master", "Oracle DBA"
]

UNIVERSITIES = [
    "State University", "National Institute of Technology", "City College",
    "Metropolitan University", "Technical University", "International University"
]

LANGUAGES = ["English", "Spanish", "Mandarin", "Hindi", "French", "German", "Japanese", "Indonesian"]

QUESTION_POOL = [
    "Please introduce yourself and describe a recent project end-to-end.",
    "Tell me about a challenging bug or production incident you resolved.",
    "How would you design a scalable API for high read and write throughput?",
    "Describe a machine learning pipeline you've built, from data ingestion to deployment.",
    "Explain a non-trivial optimization you implemented that improved performance.",
    "How do you validate and monitor your models in production?",
    "What trade-offs do you consider when choosing a database for a given workload?",
    "Tell me about a time you had disagreement in a team and how you resolved it.",
    "How do you ensure code quality in a fast-moving project?",
    "What steps would you take to migrate a monolith to microservices?"
]

PRACTICAL_TASK_TEMPLATES = [
    {
        "task": "Given a CSV of transactions, implement a function that computes daily active users (DAU) and returns the top 7 days by DAU.",
        "expected_keywords": ["groupby", "date", "unique", "pivot", "aggregation", "pandas"]
    },
    {
        "task": "Write a function to detect duplicate images using perceptual hashing and return duplicates groups.",
        "expected_keywords": ["hash", "phash", "perceptual", "image", "pillow", "numpy"]
    },
    {
        "task": "Design an API endpoint that ingests events and guarantees at-least-once delivery while preventing duplicates.",
        "expected_keywords": ["idempotent", "message", "queue", "ack", "retry", "at-least-once"]
    },
    {
        "task": "Implement a simple classification model training loop that logs metrics and saves the best model.",
        "expected_keywords": ["train", "validation", "epoch", "checkpoint", "accuracy", "pytorch", "tensorflow"]
    },
    {
        "task": "Given a large JSONL dataset, implement an efficient streaming parser that extracts and summarizes a text field per hour.",
        "expected_keywords": ["stream", "jsonl", "generator", "memory", "batch", "summary"]
    }
]

# -------- Utilities --------
def uid(i):
    return f"C{100000 + i}"

def unique_hash(s: str) -> str:
    return hashlib.sha256(s.encode("utf8")).hexdigest()

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

# Compose skill list into a semicolon-separated string
def sample_skills(min_k=4, max_k=8):
    k = random.randint(min_k, max_k)
    return "; ".join(random.sample(SKILLS, k))

# Create realistic salary given years_experience and job level
def salary_from_experience(years, role):
    base = 40000
    # role multiplier
    if "Senior" in role or years > 8:
        mult = 1.8
    elif years > 4:
        mult = 1.4
    else:
        mult = 1.0
    noise = np.random.normal(0, 7000)
    return int(max(20000, base * mult + years * 3000 + noise))

def expected_salary(current_salary, years_experience):
    # candidate expectation: current * 1.08 to 1.35 depending on experience
    factor = 1.08 + min(0.27, years_experience * 0.01)
    factor *= random.uniform(1.0, 1.2)
    return int(current_salary * factor)

# Generate a coherent project blurb referencing skills and metrics
def make_project_blurb(skills_text):
    # pick 1-2 skills to reference
    skills = [s.strip() for s in skills_text.split(";")]
    ref_skills = random.sample(skills, min(2, len(skills)))
    metric = random.choice(["reduced latency by 40%", "improved throughput by 3x", "increased accuracy from 72% to 89%", "reduced costs by 25%"])
    return f"Led development of a project using {', '.join(ref_skills)} and achieved {metric} by implementing robust engineering and monitoring."

# Interview answer generator: logical and contextual
def generate_answer(question, cv_row):
    # Use some candidate info to make answer realistic
    years = cv_row["years_experience"]
    skills = [s.strip() for s in cv_row["skills"].split(";")]
    skill = random.choice(skills)
    company = cv_row["previous_companies"].split(";")[0] if cv_row["previous_companies"] else fake.company()
    if "introduce" in question.lower():
        return f"I am {cv_row['name']}, with {years} years experience. Recently at {company} I worked on projects using {', '.join(skills[:3])}. {make_project_blurb(cv_row['skills'])}"
    if "bug" in question.lower() or "production" in question.lower():
        return f"In one incident at {company}, we traced a production issue to a database mis-shard. I rolled back the deploy, wrote a fix with additional tests, and improved monitoring to prevent recurrence. It took 4 hours and avoided customer impact."
    if "design a scalable api" in question.lower():
        return ("I would design a stateless API backed by autoscaling services, partition data by customer shard, use async workers for heavy processing, "
                "and add retries with idempotency keys. I would cache frequent reads (CDN/Redis) and monitor with low-latency metrics.")
    if "machine learning pipeline" in question.lower():
        return (f"I built a pipeline using {skill} and {random.choice(['Airflow', 'Kubeflow', 'Dagster'])} for orchestration, "
                "with feature stores, model validation, and a canary rollout to production.")
    if "optimiz" in question.lower():
        return f"I optimized a slow join by adding appropriate indices and pre-aggregating stats, improving response time from ~1.6s to ~0.4s."
    if "validate" in question.lower() or "monitor" in question.lower():
        return "I validate models with cross-validation, maintain a held-out test set, and monitor drift using data and prediction distribution metrics; alerts fire on performance regression."
    if "database" in question.lower():
        return "I pick columnar stores for analytics and transactional RDBMS for OLTP. For heavy writes I use partitioning and eventual consistency for scale."
    if "disagreement" in question.lower():
        return "I prefer structured discussion: I present data and trade-offs, listen, and try a small experiment. We often converge with measurable metrics."
    if "code quality" in question.lower():
        return "We enforce PR reviews, CI pipelines, test coverage thresholds, and static analysis. I also write integration tests for critical flows."
    if "migrate" in question.lower():
        return "I would identify bounded contexts, extract services incrementally, add feature toggles, set up robust tracing and rollbacks, and automate deployments."
    # fallback
    return f"I've handled similar topics at {company}, mostly using {skill}. I emphasize tests, monitoring, and incremental improvements."

# Build transcript for candidate: sequence of Q/A, unique per candidate by embedding candidate-specific tokens and timestamps
def build_transcript(cv_row, num_q=6, interviewer=None):
    interviewer = interviewer or fake.name()
    questions = random.sample(QUESTION_POOL, k=num_q)
    qa_pairs = []
    for q in questions:
        a = generate_answer(q, cv_row)
        # augment answers with small variability: metrics, time, or resource mentions
        if random.random() < 0.3:
            a += f" (I estimated ~{random.randint(1,8)} engineer-weeks)"
        qa_pairs.append((q, a))
    # create transcript text as turn-based conversation with a small randomized timestamp sequence
    turns = []
    t0 = datetime.now() - timedelta(days=random.randint(1, 600))
    for q, a in qa_pairs:
        t0 += timedelta(seconds=random.randint(30,300))
        turns.append(f"{interviewer} [{t0.strftime('%Y-%m-%d %H:%M:%S')}]: {q}")
        t0 += timedelta(seconds=random.randint(60,800))
        turns.append(f"{cv_row['name']} [{t0.strftime('%Y-%m-%d %H:%M:%S')}]: {a}")
    transcript_text = "\n".join(turns)
    return questions, [a for _, a in qa_pairs], transcript_text

# Transcript analysis heuristics: short summary, sentiment-like score, strengths/weaknesses extraction, ai_notes
POSITIVE_WORDS = {"improved", "reduced", "increased", "optimized", "deployed", "validated", "tested", "monitor"}
NEGATIVE_WORDS = {"limited", "lack", "challenge", "issue", "bug", "slow", "problem"}

def analyze_transcript(transcript):
    lower = transcript.lower()
    # simplistic sentiment: pos - neg presence normalized
    pos = sum(lower.count(w) for w in POSITIVE_WORDS)
    neg = sum(lower.count(w) for w in NEGATIVE_WORDS)
    sentiment = 0.0
    if pos + neg > 0:
        sentiment = (pos - neg) / (pos + neg)
    sentiment = clamp(sentiment, -1.0, 1.0)
    # strengths: presence of skill keywords
    strengths = "; ".join(sorted({k for k in SKILLS if k.lower() in lower}))
    # weaknesses: generic mentions
    weaknesses = []
    for w in ["kubernetes", "gcp", "testing", "system design", "leadership", "scalability"]:
        if w in lower and ("limited" in lower or "learning" in lower or "not much" in lower):
            weaknesses.append(w)
    weaknesses = "; ".join(sorted(set(weaknesses)))
    # summary: pick top 2 sentences with keywords
    sentences = [s.strip() for s in transcript.split("\n") if s.strip()]
    summary_sentences = sentences[:4]
    summary = " ".join(summary_sentences)
    # ai_notes: combine
    ai_notes = []
    if strengths:
        ai_notes.append(f"Strengths: {strengths}")
    if weaknesses:
        ai_notes.append(f"Weaknesses: {weaknesses}")
    ai_notes.append(f"Tone score: {sentiment:.2f}")
    ai_notes = " | ".join(ai_notes)
    return {"transcript_summary": summary, "sentiment_score": round(sentiment, 3), "strengths": strengths, "weaknesses": weaknesses, "ai_notes": ai_notes}

# Practical test answer synthesizer (short pseudo-code + explanation)
def synthesize_practical_answer(task_template, cv_row):
    # produce a plausible answer referencing candidate skills
    skills = [s.strip() for s in cv_row["skills"].split(";")]
    primary = skills[0] if skills else "Python"
    explanation = f"I would implement this using {primary} and batch streaming, focusing on memory-friendly iterators and vectorized ops."
    # small pseudo-code snippet depending on expected keywords
    snippet = ""
    if "pandas" in " ".join(task_template["expected_keywords"]):
        snippet = textwrap.dedent("""\
            import pandas as pd
            def compute_dau(df):
                df['date'] = pd.to_datetime(df['ts']).dt.date
                return df.groupby('date')['user_id'].nunique().nlargest(7)
        """)
    elif "hash" in " ".join(task_template["expected_keywords"]):
        snippet = textwrap.dedent("""\
            from PIL import Image
            def phash(image):
                # load, resize, convert to grayscale and compute simple perceptual hash
                im = Image.open(image).convert('L').resize((32,32))
                arr = np.array(im)
                return hash(arr.tobytes())
        """)
    else:
        snippet = "# pseudo-code: use streaming parser, yield summaries per hour"
    # candidate answer text
    answer_text = explanation + "\n\n" + snippet
    return answer_text

# Scoring logic for practical task: check expected keywords presence
def score_practical_answer(task_template, answer_text, cv_row):
    # basic keyword matching (case-insensitive)
    lower = answer_text.lower()
    expected = task_template["expected_keywords"]
    found = sum(1 for kw in expected if kw.lower() in lower)
    coverage = found / max(1, len(expected))
    # base correctness
    correctness = round(coverage * 100, 1)
    # runtime / performance score influenced by years_experience
    years = cv_row["years_experience"]
    perf = clamp(60 + years * 3 + np.random.normal(0, 8), 0, 100)
    # final score weighted
    final = round(0.6 * correctness + 0.4 * perf, 1)
    pass_fail = "Pass" if final >= 60 else "Fail"
    rationale = f"Keywords found {found}/{len(expected)}; coverage {coverage:.2f}; perf {perf:.1f}"
    return {"correctness": correctness, "performance_score": round(perf,1), "final_score": final, "result": pass_fail, "rationale": rationale}

# -------- Generation loops --------
personal_rows = []
cv_rows = []
interview_rows = []
practical_rows = []

# Keep a set to ensure transcripts are unique; if collision, regenerate
transcript_hashes = set()

for i in range(1, N + 1):
    cid = uid(i)
    # ---- Personal data ----
    name = fake.name()
    gender = random.choice(["Male", "Female", "Other"])
    # realistic DOB between 22 and 55 years old
    age = random.randint(22, 45)
    birth_year = datetime.now().year - age
    dob = fake.date_of_birth(minimum_age=age, maximum_age=age).isoformat()
    email = fake.free_email()
    phone = fake.phone_number()
    city = fake.city()
    country = fake.country()
    linkedin = f"https://linkedin.com/in/{name.lower().replace(' ', '-')}-{1000+i}"
    portfolio = random.choice([f"https://{name.lower().replace(' ', '')}.dev", ""])
    nationality = random.choice(["American", "Indian", "Indonesian", "German", "Singaporean", "Canadian", "Japanese"])
    marital_status = random.choice(["Single", "Married", "Divorced"])
    languages = "; ".join(random.sample(LANGUAGES, random.randint(1,3)))
    created_at = datetime.now().isoformat()

    personal_rows.append({
        "candidate_id": cid,
        "name": name,
        "email": email,
        "phone": phone,
        "date_of_birth": dob,
        "age": age,
        "gender": gender,
        "city": city,
        "country": country,
        "nationality": nationality,
        "marital_status": marital_status,
        "languages": languages,
        "linkedin_url": linkedin,
        "portfolio_url": portfolio,
        "created_at": created_at
    })

    # ---- CV data ----
    headline = random.choice(POSITIONS)
    degree = random.choice(["BSc", "MSc", "PhD", "Diploma"])
    major = random.choice(["Computer Science", "Data Science", "Software Engineering", "Information Systems", "Electrical Engineering"])
    university = random.choice(UNIVERSITIES)
    grad_year = random.randint(birth_year + 21, birth_year + 28) if birth_year + 21 < datetime.now().year else datetime.now().year - 1
    years_experience = round(max(0.0, np.random.normal(4.5, 3.2)), 1)
    skills = sample_skills()
    certifications = "; ".join(random.sample(CERTIFICATIONS, random.randint(0,2)))
    previous_companies = "; ".join([fake.company() for _ in range(random.randint(0,3))])
    num_prev = len(previous_companies.split(";")) if previous_companies else 0
    current_salary = salary_from_experience(years_experience, headline)
    expected_sal = expected_salary(current_salary, years_experience)
    summary = fake.paragraph(nb_sentences=3)
    availability_days = random.choice([0,7,14,30,60])
    notice_period = availability_days if availability_days>0 else random.choice([0,7])
    resume_url = f"https://example.com/resume/{cid}.pdf"

    cv_rows.append({
        "candidate_id": cid,
        "headline": headline,
        "degree": degree,
        "major": major,
        "university": university,
        "graduation_year": grad_year,
        "years_experience": years_experience,
        "skills": skills,
        "certifications": certifications,
        "previous_companies": previous_companies,
        "num_previous_companies": num_prev,
        "current_salary_usd": current_salary,
        "expected_salary_usd": expected_sal,
        "profile_summary": summary,
        "resume_url": resume_url,
        "availability_days": availability_days,
        "notice_period_days": notice_period
    })

    # ---- Interview data ----
    # number of interviews (1-3) with varied rounds
    rounds = random.choices([1,2,3], weights=[0.6,0.3,0.1])[0]
    latest_interview_info = None
    for r in range(1, rounds + 1):
        round_types = ["Phone Screen", "Technical", "HR", "Final"]
        round_type = round_types[min(r, len(round_types))-1]
        interviewer = fake.name()
        interview_date = (datetime.now() - timedelta(days=random.randint(1, 600))).date().isoformat()
        # build transcript and ensure uniqueness
        tries = 0
        while True:
            questions, answers, transcript = build_transcript({
                "name": name,
                "skills": skills,
                "years_experience": years_experience,
                "previous_companies": previous_companies
            }, num_q=random.randint(4,7), interviewer=interviewer)
            th = unique_hash(transcript)
            tries += 1
            if th not in transcript_hashes:
                transcript_hashes.add(th)
                break
            if tries > 5:
                # perturb slightly and accept
                transcript += f"\n{interviewer}: extra clarification."
                transcript_hashes.add(unique_hash(transcript))
                break

        analysis = analyze_transcript(transcript)
        tech_score = round(clamp(np.random.normal(70 + 2*years_experience, 12), 0, 100), 1)
        behavioral_score = round(clamp(np.random.normal(72, 10), 0, 100), 1)
        interview_score = round(0.6 * tech_score + 0.4 * behavioral_score + np.random.normal(0,3), 1)
        cultural_fit = round(clamp(np.random.normal(7, 1.5), 1, 10), 1)
        hire_recommendation = random.choices(["Hire", "Consider", "Reject"], weights=[0.15, 0.35, 0.5])[0]
        interview_duration_min = random.randint(20, 90)

        interview_rows.append({
            "candidate_id": cid,
            "round_number": r,
            "round_type": round_type,
            "interviewer_name": interviewer,
            "interview_date": interview_date,
            "questions": " ||| ".join(questions),
            "answers": " ||| ".join(answers),
            "transcript": transcript,
            "transcript_summary": analysis["transcript_summary"],
            "sentiment_score": analysis["sentiment_score"],
            "strengths": analysis["strengths"],
            "weaknesses": analysis["weaknesses"],
            "ai_notes": analysis["ai_notes"],
            "tech_test_score": tech_score,
            "behavioral_score": behavioral_score,
            "interview_score": interview_score,
            "cultural_fit_1_10": cultural_fit,
            "hire_recommendation": hire_recommendation,
            "interview_duration_min": interview_duration_min
        })
        latest_interview_info = {
            "round_type": round_type,
            "interview_date": interview_date,
            "hire_recommendation": hire_recommendation
        }

    # ---- Practical skill test data ----
    # each candidate gets 1 practical task selected deterministically-ish (rotate)
    task_template = PRACTICAL_TASK_TEMPLATES[(i - 1) % len(PRACTICAL_TASK_TEMPLATES)]
    answer_text = synthesize_practical_answer(task_template, cv_rows[-1])
    scoring = score_practical_answer(task_template, answer_text, cv_rows[-1])
    # small "code snippet" excerpt included in answer_text already
    practical_rows.append({
        "candidate_id": cid,
        "task_description": task_template["task"],
        "expected_keywords": "; ".join(task_template["expected_keywords"]),
        "candidate_answer_text": answer_text,
        "correctness_pct": scoring["correctness"],
        "performance_score": scoring["performance_score"],
        "final_practical_score": scoring["final_score"],
        "result": scoring["result"],
        "rationale": scoring["rationale"]
    })

    if i % 100 == 0:
        print(f"Generated {i}/{N} candidates...")

# -------- Export to Excel files --------
df_personal = pd.DataFrame(personal_rows)
df_cv = pd.DataFrame(cv_rows)
df_interview = pd.DataFrame(interview_rows)
df_practical = pd.DataFrame(practical_rows)

# Save four separate Excel files
fn_personal = f"{OUTPUT_PREFIX}_personal_data.xlsx"
fn_cv = f"{OUTPUT_PREFIX}_cv_data.xlsx"
fn_interview = f"{OUTPUT_PREFIX}_interview_data.xlsx"
fn_practical = f"{OUTPUT_PREFIX}_practical_test_data.xlsx"

df_personal.to_excel(fn_personal, index=False)
df_cv.to_excel(fn_cv, index=False)
df_interview.to_excel(fn_interview, index=False)
df_practical.to_excel(fn_practical, index=False)

print("\n✅ Generation complete.")
print(f"- Personal data: {fn_personal} ({len(df_personal)} rows)")
print(f"- CV data: {fn_cv} ({len(df_cv)} rows)")
print(f"- Interview data: {fn_interview} ({len(df_interview)} rows, multiple rows per candidate possible)")
print(f"- Practical test data: {fn_practical} ({len(df_practical)} rows)")
