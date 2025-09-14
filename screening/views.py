# -- resume_screener/screening/views.py --

from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser

import docx
import fitz  # PyMuPDF
import spacy
import re
import pickle
import numpy as np
import os
from sentence_transformers import SentenceTransformer

# --- Load Models ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGRESSION_MODEL_PATH = os.path.join(BASE_DIR, 'regression_model_bert.pkl')

try:
    # Load the small regression model we trained.
    with open(REGRESSION_MODEL_PATH, 'rb') as f:
        regression_model = pickle.load(f)
    # Load the powerful Sentence Transformer model. It's cached by the library.
    transformer_model = SentenceTransformer('all-MiniLM-L6-v2')
    print("Transformer and Regression models loaded successfully.")
except FileNotFoundError:
    print("Error: Model not found. Please run train_model.py first.")
    regression_model = None
    transformer_model = None

# Load spaCy for simple keyword extraction for display purposes only.
nlp = spacy.load("en_core_web_sm")

# --- Helper Functions ---
def extract_text_from_docx(docx_file):
    try:
        doc = docx.Document(docx_file)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception: return ""

def extract_text_from_pdf(pdf_file):
    try:
        pdf_file.seek(0)
        pdf_bytes = pdf_file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc: text += page.get_text()
        return text
    except Exception: return ""

# --- Functions for display purposes only ---
def extract_skills_for_display(text):
    SKILLS_DB = ['python', 'java', 'sql', 'react', 'django', 'aws', 'docker', 'machine learning', 'data analysis', 'git']
    found_skills = set()
    text_lower = text.lower()
    for skill in SKILLS_DB:
        if skill in text_lower: found_skills.add(skill)
    return sorted(list(found_skills))

def extract_experience_for_display(text):
    pattern = r"(\d+)\+?\s*years?"
    matches = re.findall(pattern, text, re.IGNORECASE)
    if matches: return f"{max([int(m) for m in matches])} years"
    return "Not found"

@api_view(['POST'])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
def screen_resumes(request):
    if not regression_model or not transformer_model:
        return Response({"error": "Models not loaded. Check server logs."}, status=500)

    job_description = request.data.get('job_description')
    resumes = request.FILES.getlist('resumes')

    if not job_description or not resumes:
        return Response({"error": "Job description and resumes required."}, status=400)

    results = []
    resume_texts = []
    filenames = []
    
    for resume_file in resumes:
        text = ""
        if resume_file.name.endswith('.pdf'): text = extract_text_from_pdf(resume_file)
        elif resume_file.name.endswith('.docx'): text = extract_text_from_docx(resume_file)
        
        if text:
            resume_texts.append(text)
            filenames.append(resume_file.name)

    if not resume_texts:
        return Response({"error": "Could not read any of the uploaded resumes."}, status=400)

    # --- Use Transformer Model for Scoring (in a batch for efficiency) ---
    combined_texts = [text + " [SEP] " + job_description for text in resume_texts]
    
    # Get embeddings for all resumes at once
    embeddings = transformer_model.encode(combined_texts, show_progress_bar=False)
    
    # Predict scores for all embeddings at once
    predicted_scores = regression_model.predict(embeddings)
    
    for i, text in enumerate(resume_texts):
        score = int(np.clip(predicted_scores[i], 0, 100))
        results.append({
            "filename": filenames[i],
            "score": score,
            "skills": extract_skills_for_display(text),
            "experience": extract_experience_for_display(text)
        })

    return Response({"results": results}, status=200)
