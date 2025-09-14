# dashboard.py

import streamlit as st
import pandas as pd
import altair as alt
import docx
import fitz  # PyMuPDF
import spacy
import re
from collections import Counter

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Recruitment Dashboard",
    page_icon="🤖",
    layout="wide"
)

# --- Custom CSS for a modern look ---
st.markdown("""
<style>
    .stApp {
        background-color: #F5F5F7;
        color: #000000;
    }

    /* Sidebar styling */
    div[data-testid="stSidebar"] {
        background-color: #FFFFFF; /* Make sidebar pure white to stand out */
    }
    
    /* General text  */
    body, p, div[data-testid="stText"] {
        color: #FFFFFF; /* A darker gray for all main text */
    }
    
    /* Card-like containers for metrics and other elements */
    div[data-testid="stMetric"],
    div[data-testid="stExpander"] {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
        background-color: #FFFFFF; /* White cards on the off-white background */
        box-shadow: 0 4px 8px rgba(0,0,0,0.05);
        transition: all 0.3s ease-in-out;
    }

    div[data-testid="stMetric"]:hover,
    div[data-testid="stExpander"]:hover {
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        border: 1px solid #cccccc;
    }

    /* Style for the primary button */
    div[data-testid="stButton"] > button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
    }
    div[data-testid="stButton"] > button:hover {
        background-color: #45a049;
    }

    /* Header styling for better visibility */
    h1, h2, h3 {
        color: #000000; /* Changed to pure black for maximum visibility */
        font-weight: 600; /* Make headers bolder */
    }

    /* Make expander header text bold and dark */
    .st-emotion-cache-1h9usn1 span {
        font-weight: 600;
        color: #000000; /* Matched to the new header color */
    }

</style>
""", unsafe_allow_html=True)


# --- Core Logic and Helper Functions (Unchanged) ---
@st.cache_resource
def load_spacy_model():
    return spacy.load("en_core_web_sm")

nlp = load_spacy_model()

def extract_text_from_docx(docx_file):
    try:
        doc = docx.Document(docx_file)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception: return ""

def extract_text_from_pdf(pdf_file):
    try:
        pdf_bytes = pdf_file.getvalue()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc: text += page.get_text()
        return text
    except Exception: return ""

def extract_skills(text):
    SKILLS_DB = ['python', 'java', 'c++', 'javascript', 'sql', 'django', 'react', 'machine learning', 'nlp', 'data analysis', 'docker', 'aws', 'git', 'fastapi', 'spring', 'node.js', 'scikit-learn', 'tensorflow', 'pytorch']
    doc = nlp(text.lower())
    found_skills = set()
    for skill in SKILLS_DB:
        if skill in text.lower(): found_skills.add(skill.capitalize())
    return list(found_skills)

def extract_experience(text):
    pattern = r"(\d+)\+?\s*years?"
    matches = re.findall(pattern, text, re.IGNORECASE)
    if matches: return f"{max([int(m) for m in matches])} years"
    return "Not found"

# --- Sidebar for Inputs ---
with st.sidebar:
    st.image('assets/logo.svg', width=150) 
    st.title("Recruitment AI")
    st.header("1. Job Details")
    job_description = st.text_area("Proivde Job Description", height=150, placeholder="Seeking a Python developer...")
    
    st.header("2. Candidate Resumes")
    uploaded_resumes = st.file_uploader("Upload Resumes", type=["pdf", "docx"], accept_multiple_files=True)
    
    analyze_button = st.button("✨ Analyze Resumes", type="primary", use_container_width=True)

# --- Main Dashboard Area ---
st.title("Recruitment Dashboard")

if not analyze_button:
    st.info("Please fill in the job details and upload resumes in the sidebar to begin analysis.")

if analyze_button and (not job_description or not uploaded_resumes):
    st.error("Please provide both a job description and at least one resume.")

if analyze_button and job_description and uploaded_resumes:
    with st.spinner("🤖 Analyzing resumes... Please wait."):
        jd_skills = set(extract_skills(job_description))
        results = []
        all_resume_skills = []
        for resume_file in uploaded_resumes:
            text = ""
            if resume_file.name.endswith('.pdf'): text = extract_text_from_pdf(resume_file)
            elif resume_file.name.endswith('.docx'): text = extract_text_from_docx(resume_file)
            if not text: continue
            
            resume_skills = set(extract_skills(text))
            all_resume_skills.extend(list(resume_skills))
            experience = extract_experience(text)
            matching_skills = jd_skills.intersection(resume_skills)
            score = round((len(matching_skills) / len(jd_skills)) * 100) if jd_skills else 0
            
            results.append({
                "Filename": resume_file.name,
                "Score": score,
                "Experience": experience,
                "Matching Skills": sorted(list(matching_skills)),
                "Other Skills": sorted(list(resume_skills - jd_skills))
            })
    
    st.success("Analysis Complete!")
    
    if results:
        df = pd.DataFrame(results).sort_values(by="Score", ascending=False).reset_index(drop=True)

        st.header("📈 High-Level Metrics")
        col1, col2, col3 = st.columns(3)
        col1.metric("👥 Total Candidates", len(df))
        col2.metric("🎯 Average Score", f"{df['Score'].mean():.2f}%")
        top_candidate = df.iloc[0]
        col3.metric("🏆 Top Candidate", f"{top_candidate['Filename']}", f"{top_candidate['Score']}% Match")

        st.header("📋 Candidate Ranking & Details")
        st.markdown("Click on any candidate to see a detailed skill breakdown.")

        for index, row in df.iterrows():
            with st.expander(f"**#{index + 1}: {row['Filename']}** |  Score: **{row['Score']}%** |  Experience: **{row['Experience']}**"):
                st.subheader("Matched Skills")
                if row['Matching Skills']:
                    st.write(", ".join(row['Matching Skills']))
                else:
                    st.write("None")

                st.subheader("Other Skills")
                if row['Other Skills']:
                    st.write(", ".join(row['Other Skills']))
                else:
                    st.write("None")
        
        st.header("Visual Analysis")
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Top Skills in Talent Pool")
            skill_counts = Counter(all_resume_skills)
            skills_df = pd.DataFrame(skill_counts.items(), columns=['Skill', 'Count']).sort_values(by="Count", ascending=False)
            skill_chart = alt.Chart(skills_df.head(10)).mark_bar(color='#4CAF50').encode(
                x=alt.X('Count', title='Number of Candidates'),
                y=alt.Y('Skill', sort='-x', title='Skill'),
                tooltip=['Skill', 'Count']
            ).properties(title="Most Common Skills")
            st.altair_chart(skill_chart, use_container_width=True)
        with c2:
            st.subheader("Score Distribution")
            score_chart = alt.Chart(df).mark_bar().encode(
                x=alt.X('Filename', sort='-y', title='Candidate'),
                y=alt.Y('Score', title='Match Score (%)'),
                color=alt.Color('Score', scale=alt.Scale(scheme='greens')),
                tooltip=['Filename', 'Score', 'Experience']
            ).properties(title='Candidate Match Scores')
            st.altair_chart(score_chart, use_container_width=True)
    else:
        st.warning("Could not process any of the uploaded resumes.")

