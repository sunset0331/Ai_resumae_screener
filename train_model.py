# train_model.py

import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from sentence_transformers import SentenceTransformer

def generate_training_data():
    """Generates synthetic training data. (Unchanged from Word2Vec version)"""
    print("Generating synthetic training data...")
    data = []
    all_skills = ['python', 'java', 'sql', 'react', 'django', 'aws', 'docker', 'machine learning', 'data analysis', 'git', 'javascript', 'api', 'cloud', 'security', 'kubernetes', 'terraform']
    ideal_jd = "Seeking an experienced senior python developer with a strong background in django, react, aws cloud services, and sql databases. Experience with docker and api design is crucial."
    ideal_skills_set = {'python', 'django', 'react', 'aws', 'sql', 'docker', 'api'}

    for _ in range(2000):
        num_skills = np.random.randint(3, 10)
        resume_skills = np.random.choice(all_skills, num_skills, replace=False)
        resume_text = "Experienced professional with skills in " + " ".join(resume_skills) + ". Proven track record of delivering high-quality software solutions."
        
        matching_skills = ideal_skills_set.intersection(set(resume_skills))
        score = (len(matching_skills) / len(ideal_skills_set)) * 100
        score += np.random.normal(0, 5) # Add some noise
        score = np.clip(score, 0, 100)

        data.append({'resume_text': resume_text, 'job_description': ideal_jd, 'hiring_score': score})

    return pd.DataFrame(data)

def train_and_save_model():
    """
    Trains a regression model on top of Sentence Transformer embeddings and saves it.
    """
    df = generate_training_data()

    # --- Load a Pre-trained Sentence Transformer Model ---
    print("Loading Sentence Transformer model (will download if necessary)...")
    # This model is excellent for semantic similarity tasks.
    transformer_model = SentenceTransformer('all-MiniLM-L6-v2')
    print("Model loaded.")

    # --- Create Feature Embeddings ---
    print("Creating document embeddings...")
    # The model is smart enough to handle raw text directly. No manual preprocessing needed.
    # We'll encode the resume and job description together to capture their interaction.
    combined_texts = (df['resume_text'] + " [SEP] " + df['job_description']).tolist()
    
    # The .encode() method turns our text into numerical vectors.
    X = transformer_model.encode(combined_texts, show_progress_bar=True)
    y = df['hiring_score']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # --- Train Regression Model ---
    print("Training Linear Regression model on embeddings...")
    regression_model = LinearRegression()
    regression_model.fit(X_train, y_train)
    
    y_pred = regression_model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    print(f"Model evaluation complete. Mean Squared Error: {mse:.2f}")

    # --- Save the Trained Regression Model ---
    # The transformer model is automatically cached by the library, so we only need to save our small regression model.
    print("Saving regression model to disk...")
    with open('regression_model_bert.pkl', 'wb') as f:
        pickle.dump(regression_model, f)
        
    print("Training complete. Artifact 'regression_model_bert.pkl' is saved.")

if __name__ == '__main__':
    train_and_save_model()
