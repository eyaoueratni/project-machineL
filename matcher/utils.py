import os
import re
import nltk
import numpy as np
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from joblib import Parallel, delayed
from .models import Resume, JobDescription, MatchingResult

# Download NLTK resources
nltk.download("stopwords")
nltk.download("wordnet")

# Preprocessing helper
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Preprocessing
def preprocess_text(text):
    """
    Preprocess text: lowercasing, remove punctuation, lemmatize, remove stopwords.
    """
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)  # Remove multiple spaces
    text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
    stop_words = set(stopwords.words('english'))
    lemmatizer = WordNetLemmatizer()
    tokens = text.split()
    processed_tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
    return " ".join(processed_tokens)

# PDF Text Extraction
def extract_text_from_pdf(file_path):
    """
    Extract text from PDF using pdfplumber with fallback.
    """
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            return "".join(page.extract_text() or "" for page in pdf.pages)
    except Exception as e:
        print(f"Error extracting text from {file_path}: {e}")
        return ""

# Generate embeddings
def get_embeddings(text, model_name="all-MiniLM-L6-v2"):
    """
    Generate sentence embeddings using SentenceTransformers.
    """
    model = SentenceTransformer(model_name)
    return model.encode(text)

# Similarity calculation
def calculate_similarity(job_embedding, resume_embedding, metric="cosine"):
    """
    Calculate similarity score using cosine similarity.
    """
    if metric == "cosine":
        return cosine_similarity([job_embedding], [resume_embedding])[0][0]
    # Additional metrics can be added here if needed
    return 0

# Process job-resume matching
def process_job(job, resumes, model):
    """
    Match a job with all resumes and store results.
    """
    job_embedding = get_embeddings(preprocess_text(job.description), model)
    for resume in resumes:
        resume_text = extract_text_from_pdf(resume.pdf_file.path)
        resume_embedding = get_embeddings(preprocess_text(resume_text), model)
        similarity = calculate_similarity(job_embedding, resume_embedding)
        MatchingResult.objects.create(job=job, resume=resume, similarity_score=similarity)

# Match resumes with jobs
def match_resumes_with_jobs():
    """
    Main function to match resumes with jobs.
    """
    resumes = list(Resume.objects.all())
    jobs = list(JobDescription.objects.all())
    model_name = "all-MiniLM-L6-v2"

    Parallel(n_jobs=-1)(delayed(process_job)(job, resumes, model_name) for job in jobs)

