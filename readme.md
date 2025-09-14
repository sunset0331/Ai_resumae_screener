AI-Powered Resume Screening Tool
An intelligent web application designed to help recruiters automate and streamline the initial resume screening process. This tool uses Natural Language Processing (NLP) to parse resumes, score candidates against a job description, and provides an interactive dashboard for visualizing the results.

Features
Resume Parsing: Extracts text directly from .pdf and .docx file uploads.

AI-Powered Scoring: Utilizes a Sentence-Transformer model to understand the semantic similarity between a resume and a job description, providing a more nuanced score than simple keyword matching.

Interactive Dashboard: A user-friendly interface built with Streamlit to visualize candidate rankings, skill distributions, and individual performance.

Candidate Ranking: Automatically ranks all applicants based on their calculated match score.

Skill Analysis: Provides a high-level overview of the most common skills found across the entire applicant pool.

Individual Deep Dive: Allows recruiters to inspect the specific skills of each candidate.

Project Architecture
This project is built with a decoupled architecture, separating the AI backend from the user-facing frontend.

Django Backend API:

A robust API built with Django and Django REST Framework.

Handles file parsing, text extraction, and the core AI/ML model inference.

Exposes a single endpoint (/api/screen/) that accepts a job description and resume files, and returns a JSON response with the analysis.

Streamlit Frontend Dashboard:

A standalone data application that serves as the user interface.

Provides widgets for file uploads and text input.

Calls the Django API in the background to get the analysis results.

Presents the results in a visually appealing and interactive format with charts, metrics, and tables.

Technology Stack
Backend: Django, Django REST Framework

Frontend: Streamlit

Machine Learning: Scikit-learn, Sentence-Transformers (Hugging Face)

Data Handling: Pandas

File Parsing: PyMuPDF (for PDFs), python-docx (for DOCX)

Core Language: Python 3.12+

📂 Project File Structure
├── ai-resume-screener/
│
├── resume_screener/        # Django project configuration
│   ├── settings.py
│   └── urls.py
│
├── screening/              # Django app for the screening logic
│   ├── views.py            # Contains the API logic and ML model integration
│   └── urls.py
│
├── dashboard.py            # The Streamlit frontend application script
├── train_model.py          
├── regression_model_bert.pkl  
├── manage.py               
└── README.md              

💡 Future Improvements
Train on Real-World Data: Replace the synthetic data generation with a pipeline to train the model on actual historical hiring data for superior performance.

Advanced Model Architectures: Fine-tune a larger Transformer model (like BERT or RoBERTa) on the specific task for even better contextual understanding.

Containerization: Use Docker to containerize the Django and Streamlit applications for easier deployment.

📄 License
Distributed under the MIT License.