import streamlit as st
import pandas as pd
import ollama
import webbrowser
import tempfile
import os
import time

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

# =========================
# إعداد الصفحة
# =========================
st.set_page_config(page_title="Smart AI Job Agent", layout="wide")

st.title("🤖 Smart AI Job Agent (High Acceptance Mode 🔥)")

# =========================
# تحميل CV
# =========================
@st.cache_data
def load_cv():
    with open("cv.txt", "r", encoding="utf-8") as f:
        return f.read()

cv = load_cv()

# =========================
# AI
# =========================
def ask_llm(prompt):
    response = ollama.chat(
        model='phi3',
        messages=[{"role": "user", "content": prompt}]
    )
    return response['message']['content']

def analyze_job(desc):
    return ask_llm(f"Summarize this job:\n{desc}")

def tailor_cv(cv, desc):
    return ask_llm(f"Customize this CV for job:\n{desc}\nCV:\n{cv}")

def generate_cover(desc):
    return ask_llm(f"Write a professional cover letter for:\n{desc}")

# =========================
# Smart Match Score
# =========================
def match_score(job_desc, cv):
    prompt = f"""
    Give a match score from 0 to 100.

    CV:
    {cv}

    Job:
    {job_desc}

    Only return a number.
    """
    score = ask_llm(prompt)

    try:
        return int(''.join(filter(str.isdigit, score)))
    except:
        return 0

MIN_SCORE = 70

# =========================
# PDF
# =========================
def create_pdf(text):
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    doc = SimpleDocTemplate(temp_file.name, pagesize=letter)
    styles = getSampleStyleSheet()

    content = []
    for line in text.split("\n"):
        content.append(Paragraph(line, styles["Normal"]))

    doc.build(content)
    return temp_file.name

# =========================
# Auto Apply Smart
# =========================
def auto_apply_smart(jobs):

    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")

    if not email or not password:
        st.error("❌ Missing LinkedIn credentials")
        return

    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=chrome_options)

    applied = []
    skipped = []

    try:
        # Login
        driver.get("https://www.linkedin.com/login")
        time.sleep(3)

        driver.find_element(By.ID, "username").send_keys(email)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.XPATH, "//button").click()

        time.sleep(5)

        for job in jobs:

            title = job.get("title", "")
            desc = job.get("description", "")
            link = job.get("link", "")

            st.write(f"🔍 Checking: {title}")

            # Smart score
            score = match_score(desc, cv)
            st.write(f"📊 Match Score: {score}")

            if score < MIN_SCORE:
                st.warning(f"⛔ Skipped (Low Match): {title}")
                skipped.append(title)
                continue

            driver.get(link)
            time.sleep(5)

            try:
                easy_apply = driver.find_element(
                    By.XPATH, "//button[contains(., 'Easy Apply')]"
                )
                easy_apply.click()
                time.sleep(3)

                buttons = driver.find_elements(By.XPATH, "//button")

                for btn in buttons:
                    if any(word in btn.text for word in ["Submit", "Apply", "Review"]):
                        btn.click()
                        time.sleep(2)

                        applied.append(title)
                        st.success(f"✅ Applied: {title}")
                        break

            except:
                st.warning(f"❌ No Easy Apply: {title}")
                skipped.append(title)

        driver.quit()

    except Exception as e:
        driver.quit()
        st.error(str(e))

    # =========================
    # Results
    # =========================
    st.subheader("🎯 Smart Results")

    if applied:
        st.success("تم التقديم على:")
        for j in applied:
            st.write("✅", j)

    if skipped:
        st.warning("تم تجاهل:")
        for j in skipped:
            st.write("❌", j)

# =========================
# تحميل الوظائف
# =========================
df = pd.read_csv("jobs.csv", encoding="utf-8", sep=';')
df.columns = df.columns.str.strip().str.lower()

jobs = df.to_dict(orient="records")

job_titles = [job.get("title", "No Title") for job in jobs]
selected_job = st.selectbox("📌 Choose Job", job_titles)

# =========================
# Generate
# =========================
if st.button("🚀 Generate"):

    job = next(j for j in jobs if j.get("title") == selected_job)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Analysis")
        st.write(analyze_job(job.get("description", "")))

    with col2:
        st.subheader("📄 CV")
        tailored_cv = tailor_cv(cv, job.get("description", ""))
        st.write(tailored_cv)

        pdf_file = create_pdf(tailored_cv)
        with open(pdf_file, "rb") as f:
            st.download_button("📥 Download CV", f, "CV.pdf")

    st.subheader("✉️ Cover Letter")
    cover = generate_cover(job.get("description", ""))
    st.code(cover)

    if st.button("🌐 Open Job"):
        webbrowser.open(job.get("link", ""))

# =========================
# Smart Apply
# =========================
if st.button("🔥 Smart Auto Apply (High Acceptance)"):
    auto_apply_smart(jobs)