#!/usr/bin/env python3
"""
generate_hiring_files.py - SUPER REALISTIC version
Generates realistic synthetic hiring data with actual hiring patterns:
- 10% top performers (hire langsung)
- 30% good candidates  
- 40% average candidates
- 20% weak candidates
Author: Realistic HR Data Generator
"""
import random
import hashlib
from datetime import datetime, timedelta
from faker import Faker
import pandas as pd
import numpy as np
import textwrap

# -------- Configuration --------
N = 1000  # number of candidates
OUTPUT_PREFIX = "hiring"
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
fake = Faker()
Faker.seed(RANDOM_SEED)

# -------- Candidate Quality Tiers --------
TIERS = {
    "TOP": 0.10,      # 10% - exceptional candidates
    "GOOD": 0.30,     # 30% - strong candidates  
    "AVERAGE": 0.40,  # 40% - average candidates
    "WEAK": 0.20      # 20% - weak candidates
}

# -------- Realistic Skill & Experience Levels --------
SKILLS_ADVANCED = ["Deep Learning", "TensorFlow", "PyTorch", "MLOps", "Spark", "Kubernetes", "Airflow"]
SKILLS_INTERMEDIATE = ["Python", "SQL", "Pandas", "Scikit-Learn", "XGBoost", "AWS", "Docker"]
SKILLS_BASIC = ["Excel", "Tableau", "Statistics", "Power BI", "Jupyter"]

CERTIFICATIONS = [
    "AWS Certified Machine Learning", "Google Professional ML Engineer",
    "TensorFlow Developer Certificate", "Azure Data Scientist Associate"
]

UNIVERSITIES_TOP = ["Stanford", "MIT", "UC Berkeley", "Carnegie Mellon", "Harvard"]
UNIVERSITIES_GOOD = ["University of Michigan", "UT Austin", "UW Seattle", "Georgia Tech", "UIUC"]  
UNIVERSITIES_AVERAGE = ["State University", "Local College", "Online University"]

COMPANIES_FAANG = ["Google", "Meta", "Amazon", "Microsoft", "Apple", "Netflix"]
COMPANIES_TECH = ["Uber", "Airbnb", "Stripe", "Databricks", "Snowflake"]
COMPANIES_REGULAR = ["Bank of America", "Walmart", "Ford", "General Electric", "Local Startup"]

# -------- Helper Functions --------
def assign_tier(i):
    """Assign candidate to quality tier"""
    rand = random.random()
    if rand < TIERS["TOP"]:
        return "TOP"
    elif rand < TIERS["TOP"] + TIERS["GOOD"]:
        return "GOOD" 
    elif rand < TIERS["TOP"] + TIERS["GOOD"] + TIERS["AVERAGE"]:
        return "AVERAGE"
    else:
        return "WEAK"

def generate_skills(tier):
    """Generate skills based on tier"""
    if tier == "TOP":
        skills = random.sample(SKILLS_ADVANCED, 4) + random.sample(SKILLS_INTERMEDIATE, 5)
        certs = random.sample(CERTIFICATIONS, 2)
    elif tier == "GOOD":
        skills = random.sample(SKILLS_ADVANCED, 2) + random.sample(SKILLS_INTERMEDIATE, 6) 
        certs = random.sample(CERTIFICATIONS, 1)
    elif tier == "AVERAGE":
        skills = random.sample(SKILLS_INTERMEDIATE, 5) + random.sample(SKILLS_BASIC, 3)
        certs = random.sample(CERTIFICATIONS, 1) if random.random() < 0.3 else []
    else:  # WEAK
        skills = random.sample(SKILLS_INTERMEDIATE, 3) + random.sample(SKILLS_BASIC, 4)
        certs = []
    
    return "; ".join(skills), "; ".join(certs)

def generate_experience(tier, age):
    """Generate realistic experience based on tier and age"""
    base_exp = age - 22  # graduate at 22
    
    if tier == "TOP":
        years_exp = base_exp + random.randint(0, 2)  # accelerated career
        companies = random.sample(COMPANIES_FAANG, 1) + random.sample(COMPANIES_TECH, 1)
        num_companies = min(3, years_exp // 2)
    elif tier == "GOOD":
        years_exp = base_exp
        companies = random.sample(COMPANIES_TECH, 1) + random.sample(COMPANIES_REGULAR, 1)  
        num_companies = min(3, years_exp // 3)
    elif tier == "AVERAGE":
        years_exp = max(1, base_exp - 1)
        companies = random.sample(COMPANIES_REGULAR, 2)
        num_companies = min(2, years_exp // 4)
    else:  # WEAK
        years_exp = max(1, base_exp - 2)
        companies = random.sample(COMPANIES_REGULAR, 1)
        num_companies = 1
    
    return years_exp, "; ".join(companies[:num_companies]), num_companies

def generate_salary(tier, years_exp, current_company_quality):
    """Generate realistic salaries"""
    base_salary = 60000
    
    if tier == "TOP":
        multiplier = 2.5 + years_exp * 0.15
    elif tier == "GOOD":
        multiplier = 2.0 + years_exp * 0.12  
    elif tier == "AVERAGE":
        multiplier = 1.5 + years_exp * 0.10
    else:  # WEAK
        multiplier = 1.2 + years_exp * 0.08
    
    # Company quality adjustment
    if any(company in current_company_quality for company in COMPANIES_FAANG):
        multiplier *= 1.3
    elif any(company in current_company_quality for company in COMPANIES_TECH):
        multiplier *= 1.15
    
    current_salary = int(base_salary * multiplier + random.randint(-5000, 10000))
    expected_salary = int(current_salary * (1.15 + random.random() * 0.10))  # 15-25% increase
    
    return current_salary, expected_salary

def generate_university(tier):
    """Generate university based on tier"""
    if tier == "TOP":
        return random.choice(UNIVERSITIES_TOP)
    elif tier == "GOOD":
        return random.choice(UNIVERSITIES_GOOD)
    else:
        return random.choice(UNIVERSITIES_AVERAGE)

def generate_interview_scores(tier):
    """Generate realistic interview scores that correlate with tier"""
    if tier == "TOP":
        tech_score = random.randint(85, 98)
        behavioral_score = random.randint(88, 95)
        cultural_fit = random.randint(9, 10)
        hire_recommendation = random.choices([1, 0], weights=[0.95, 0.05])[0]
    elif tier == "GOOD":
        tech_score = random.randint(75, 89)
        behavioral_score = random.randint(78, 88)  
        cultural_fit = random.randint(7, 9)
        hire_recommendation = random.choices([1, 0], weights=[0.70, 0.30])[0]
    elif tier == "AVERAGE":
        tech_score = random.randint(65, 79)
        behavioral_score = random.randint(65, 77)
        cultural_fit = random.randint(5, 7)
        hire_recommendation = random.choices([1, 0], weights=[0.30, 0.70])[0]
    else:  # WEAK
        tech_score = random.randint(45, 69)
        behavioral_score = random.randint(50, 68)
        cultural_fit = random.randint(3, 6)
        hire_recommendation = 0
    
    return tech_score, behavioral_score, cultural_fit, hire_recommendation

def generate_practical_scores(tier):
    """Generate practical test scores"""
    if tier == "TOP":
        correctness = random.randint(88, 97)
        performance = random.randint(90, 98)
        final_score = random.randint(88, 96)
        result = random.choices(["PASS", "FAIL"], weights=[0.95, 0.05])[0]
    elif tier == "GOOD":
        correctness = random.randint(75, 87)
        performance = random.randint(78, 89)
        final_score = random.randint(76, 86)
        result = random.choices(["PASS", "FAIL"], weights=[0.75, 0.25])[0]
    elif tier == "AVERAGE":
        correctness = random.randint(60, 74)
        performance = random.randint(62, 75)
        final_score = random.randint(61, 73)
        result = random.choices(["PASS", "FAIL"], weights=[0.40, 0.60])[0]
    else:  # WEAK
        correctness = random.randint(40, 59)
        performance = random.randint(42, 58)
        final_score = random.randint(41, 57)
        result = "FAIL"
    
    return correctness, performance, final_score, result

def generate_cv_data(i, tier, age):
    """Generate CV data"""
    candidate_id = f"C{100000 + i}"
    
    # Experience and skills
    years_exp, companies, num_companies = generate_experience(tier, age)
    skills, certs = generate_skills(tier)
    current_salary, expected_salary = generate_salary(tier, years_exp, companies)
    
    # Position based on experience and tier
    if years_exp > 8 and tier in ["TOP", "GOOD"]:
        position = "Senior Data Scientist"
    elif years_exp > 4:
        position = "Data Scientist" 
    else:
        position = "Junior Data Scientist"
    
    return {
        'candidate_id': candidate_id,
        'headline': position,
        'degree': random.choice(["Bachelor", "Master", "PhD"]),
        'major': "Computer Science" if random.random() > 0.3 else "Statistics",
        'university': generate_university(tier),
        'graduation_year': 2023 - years_exp,
        'years_experience': years_exp,
        'skills': skills,
        'certifications': certs,
        'previous_companies': companies,
        'num_previous_companies': num_companies,
        'current_salary_usd': current_salary,
        'expected_salary_usd': expected_salary,
        'profile_summary': f"Experienced {position} with {years_exp} years in ML and data analytics",
        'resume_url': f"https://resume-bucket.com/{candidate_id}.pdf",
        'availability_days': random.randint(15, 60),
        'notice_period_days': random.choice([30, 60, 90])
    }

def generate_interview_data(candidate_id, tier, cv_row):
    """Generate interview data"""
    tech_score, behavioral_score, cultural_fit, hire_rec = generate_interview_scores(tier)
    
    # Interview questions and answers
    questions = []
    answers = []
    
    for _ in range(3):  # 3 questions per interview
        question = random.choice([
            "Explain your experience with machine learning models",
            "How do you handle data quality issues?",
            "Describe a challenging project and how you overcame obstacles"
        ])
        
        if tier == "TOP":
            answer = "Comprehensive answer demonstrating deep expertise and real-world experience with specific metrics and outcomes."
        elif tier == "GOOD":
            answer = "Good answer showing solid understanding with some practical examples."
        elif tier == "AVERAGE":
            answer = "Basic answer covering fundamentals but lacking depth and specific examples."
        else:
            answer = "Vague answer showing limited understanding of concepts."
        
        questions.append(question)
        answers.append(answer)
    
    return {
        'candidate_id': candidate_id,
        'round_number': 1,
        'round_type': 'Technical',
        'interviewer_name': fake.name(),
        'interview_date': fake.date_between(start_date='-30d', end_date='today'),
        'questions': ' | '.join(questions),
        'answers': ' | '.join(answers),
        'transcript': ' | '.join([f"Q: {q} A: {a}" for q, a in zip(questions, answers)]),
        'transcript_summary': f"Interview covered technical skills and project experience",
        'sentiment_score': round(random.uniform(0.6, 0.95), 2),
        'strengths': 'Technical knowledge, Communication' if tier in ["TOP", "GOOD"] else 'Basic understanding',
        'weaknesses': 'None noted' if tier == "TOP" else 'Limited depth in advanced topics',
        'ai_notes': f"Candidate showed {'strong' if tier in ['TOP','GOOD'] else 'basic'} technical competency",
        'tech_test_score': tech_score,
        'behavioral_score': behavioral_score,
        'interview_score': (tech_score + behavioral_score) // 2,
        'cultural_fit_1_10': cultural_fit,
        'hire_recommendation': hire_rec,
        'interview_duration_min': random.randint(45, 90)
    }

def generate_personal_data(i, tier):
    """Generate personal data"""
    age = random.randint(23, 45)
    candidate_id = f"C{100000 + i}"
    
    return {
        'candidate_id': candidate_id,
        'name': fake.name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'date_of_birth': fake.date_of_birth(minimum_age=23, maximum_age=45),
        'age': age,
        'gender': random.choice(['Male', 'Female']),
        'city': fake.city(),
        'country': fake.country(),
        'nationality': fake.country(),
        'marital_status': random.choice(['Single', 'Married']),
        'languages': '; '.join(random.sample(['English', 'Spanish', 'French', 'German'], random.randint(1, 3))),
        'linkedin_url': f"https://linkedin.com/in/{candidate_id}",
        'portfolio_url': f"https://github.com/{candidate_id}",
        'created_at': fake.date_time_this_year()
    }

def generate_practical_test_data(candidate_id, tier):
    """Generate practical test data"""
    correctness, performance, final_score, result = generate_practical_scores(tier)
    
    tasks = [
        "Build a classification model with 80%+ accuracy",
        "Create data pipeline for real-time analytics",
        "Optimize ML model for production deployment"
    ]
    
    return {
        'candidate_id': candidate_id,
        'task_description': random.choice(tasks),
        'expected_keywords': 'machine learning; data preprocessing; model evaluation',
        'candidate_answer_text': 'Solution implemented with proper methodology' if tier in ["TOP", "GOOD"] else 'Basic attempt with several gaps',
        'correctness_pct': correctness,
        'performance_score': performance,
        'final_practical_score': final_score,
        'result': result,
        'rationale': f"Candidate demonstrated {'excellent' if tier=='TOP' else 'good' if tier=='GOOD' else 'basic'} understanding of practical data science concepts"
    }

def generate_hiring_decisions(candidate_id, tier, cv_data, interview_data, practical_data):
    """Generate final hiring decisions"""
    # Realistic hiring logic
    interview_pass = interview_data['hire_recommendation'] == 1
    practical_pass = practical_data['result'] == "PASS"
    
    if tier == "TOP" and interview_pass and practical_pass:
        decision = "HIRE"
        rationale = "Exceptional candidate with strong technical skills and cultural fit"
    elif tier == "GOOD" and interview_pass and practical_pass:
        decision = "HIRE" if random.random() > 0.3 else "MAYBE"  # 70% hire rate for good candidates
        rationale = "Strong candidate with good potential"
    elif tier == "AVERAGE" and interview_pass and practical_pass:
        decision = "MAYBE" if random.random() > 0.6 else "REJECT"  # 40% maybe rate
        rationale = "Average candidate, consider if no better options"
    else:
        decision = "REJECT"
        rationale = "Does not meet minimum requirements"
    
    # Salary offer based on tier and performance
    if decision == "HIRE":
        base_salary = cv_data['current_salary_usd']
        offer_salary = int(base_salary * (1.10 + random.random() * 0.10))  # 10-20% increase
    else:
        offer_salary = None
    
    return {
        'candidate_id': candidate_id,
        'tier': tier,
        'final_decision': decision,
        'offer_salary_usd': offer_salary,
        'decision_rationale': rationale,
        'interview_score': interview_data['interview_score'],
        'practical_score': practical_data['final_practical_score'],
        'overall_score': (interview_data['interview_score'] + practical_data['final_practical_score']) // 2,
        'decision_date': fake.date_between(start_date='-7d', end_date='today'),
        'hiring_manager': fake.name()
    }

# -------- Main Generation --------
print("Generating realistic hiring data...")

cv_data = []
personal_data = []
interview_data = []
practical_data = []
hiring_decisions = []

for i in range(N):
    tier = assign_tier(i)
    
    # Generate personal data first to get age
    personal_row = generate_personal_data(i, tier)
    personal_data.append(personal_row)
    
    # Generate other data
    cv_row = generate_cv_data(i, tier, personal_row['age'])
    cv_data.append(cv_row)
    
    interview_row = generate_interview_data(cv_row['candidate_id'], tier, cv_row)
    interview_data.append(interview_row)
    
    practical_row = generate_practical_test_data(cv_row['candidate_id'], tier)
    practical_data.append(practical_row)
    
    decision_row = generate_hiring_decisions(
        cv_row['candidate_id'], tier, cv_row, interview_row, practical_row
    )
    hiring_decisions.append(decision_row)
    
    if (i + 1) % 100 == 0:
        print(f"Generated {i + 1} candidates...")

# -------- Create DataFrames --------
df_cv = pd.DataFrame(cv_data)
df_personal = pd.DataFrame(personal_data)
df_interview = pd.DataFrame(interview_data)
df_practical = pd.DataFrame(practical_data)
df_decisions = pd.DataFrame(hiring_decisions)

# -------- Save to Excel --------
print("Saving to Excel files...")

with pd.ExcelWriter(f'{OUTPUT_PREFIX}_data_package.xlsx') as writer:
    df_personal.to_excel(writer, sheet_name='personal_data', index=False)
    df_cv.to_excel(writer, sheet_name='cv_data', index=False)
    df_interview.to_excel(writer, sheet_name='interview_data', index=False)
    df_practical.to_excel(writer, sheet_name='practical_test_data', index=False)
    df_decisions.to_excel(writer, sheet_name='hiring_decisions', index=False)

# Also save individual files
df_personal.to_excel(f'{OUTPUT_PREFIX}_personal_data.xlsx', index=False)
df_cv.to_excel(f'{OUTPUT_PREFIX}_cv_data.xlsx', index=False)
df_interview.to_excel(f'{OUTPUT_PREFIX}_interview_data.xlsx', index=False)
df_practical.to_excel(f'{OUTPUT_PREFIX}_practical_test_data.xlsx', index=False)
df_decisions.to_excel(f'{OUTPUT_PREFIX}_hiring_decisions.xlsx', index=False)

# -------- Analysis --------
print("\n=== DATA QUALITY REPORT ===")
print(f"Total candidates: {N}")
print(f"Tier distribution:")
for tier in TIERS:
    count = len([d for d in hiring_decisions if d['tier'] == tier])
    print(f"  {tier}: {count} candidates ({count/N*100:.1f}%)")

hire_stats = pd.Series([d['final_decision'] for d in hiring_decisions]).value_counts()
print(f"\nHiring decisions:")
for decision, count in hire_stats.items():
    print(f"  {decision}: {count} candidates ({count/N*100:.1f}%)")

# Tier vs Hiring rate
print(f"\nHire rates by tier:")
for tier in TIERS:
    tier_decisions = [d for d in hiring_decisions if d['tier'] == tier]
    hire_count = len([d for d in tier_decisions if d['final_decision'] == 'HIRE'])
    print(f"  {tier}: {hire_count}/{len(tier_decisions)} ({hire_count/len(tier_decisions)*100:.1f}%)")

print(f"\nFiles generated:")
print(f"- {OUTPUT_PREFIX}_personal_data.xlsx")
print(f"- {OUTPUT_PREFIX}_cv_data.xlsx") 
print(f"- {OUTPUT_PREFIX}_interview_data.xlsx")
print(f"- {OUTPUT_PREFIX}_practical_test_data.xlsx")
print(f"- {OUTPUT_PREFIX}_hiring_decisions.xlsx")
print(f"- {OUTPUT_PREFIX}_data_package.xlsx (all sheets)")

print("\n✅ Data generation complete! Realistic hiring patterns included.")