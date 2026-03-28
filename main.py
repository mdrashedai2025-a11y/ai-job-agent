import ollama
import pandas as pd

def ask_llm(prompt):
    response = ollama.chat(
        model='llama3',
        messages=[{"role": "user", "content": prompt}]
    )
    return response['message']['content']

def load_cv():
    with open("cv.txt", "r", encoding="utf-8") as f:
        return f.read()

def analyze_job(job_desc):
    return ask_llm(f"Summarize this job:\n{job_desc}")

def tailor_cv(cv, job_desc):
    return ask_llm(f"Match this CV to job:\n{job_desc}\nCV:\n{cv}")

def generate_cover(job_desc):
    return ask_llm(f"Write cover letter for:\n{job_desc}")

# 🔥 الحل هنا
df = pd.read_csv("jobs.csv", encoding="utf-8", sep=';')
# تنظيف أسماء الأعمدة
df.columns = df.columns.str.strip().str.lower()

# طباعة الأعمدة للتأكد (اختياري)
print("Columns:", df.columns.tolist())

# تحويلها لشكل موحد
jobs = []
for _, row in df.iterrows():
    jobs.append({
        "title": str(row.get("title", "")).strip(),
        "description": str(row.get("description", "")).strip(),
        "link": str(row.get("link", "")).strip()
    })

cv = load_cv()

for job in jobs:
    print(f"\n🔥 {job['title']}")
    
    print("\n📊 Analysis:")
    print(analyze_job(job["description"]))
    
    print("\n📄 CV:")
    print(tailor_cv(cv, job["description"]))
    
    print("\n✉️ Cover Letter:")
    print(generate_cover(job["description"]))
    
    print("="*50)