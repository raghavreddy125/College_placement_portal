import os
import re
import spacy
from PyPDF2 import PdfReader
from docx import Document

# Load spaCy NLP model
nlp = spacy.load("en_core_web_sm")

def extract_text(file_path):
    """Extract raw text from PDF or DOCX."""
    text = ""
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        for page in reader.pages:
            text += page.extract_text() or ""
    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    return text.strip()


def clean_text(text):
    """Basic cleanup — remove special characters and extra spaces."""
    text = re.sub(r"[^a-zA-Z0-9\s.,]", " ", text)
    return " ".join(text.split())


def extract_skills(text):
    """Extract simple skill keywords using spaCy's NER and pattern matching."""
    doc = nlp(text)
    tokens = [token.text.lower() for token in doc if not token.is_stop and token.is_alpha]
    
    # Simple skill set (can be expanded)
    predefined_skills = [
        "python", "java", "c++", "machine learning", "data science",
        "deep learning", "sql", "excel", "flask", "django", "html",
        "css", "javascript", "pandas", "numpy", "matplotlib", "ai"
    ]
    
    found = [skill for skill in predefined_skills if skill in " ".join(tokens)]
    return list(set(found))


def parse_resume(file_path):
    """Full pipeline: extract text → clean → extract skills."""
    text = extract_text(file_path)
    cleaned = clean_text(text)
    skills = extract_skills(cleaned)
    return {"skills": skills, "text": cleaned}
