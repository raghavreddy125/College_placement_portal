from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def compute_job_fit(resume_text, job_description):
    """
    Calculate similarity score between a resume and job description using TF-IDF.
    Returns a score between 0 and 100.
    """
    try:
        documents = [resume_text, job_description]
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(documents)
        score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(score * 100, 2)  # Scale to 0–100
    except Exception as e:
        print(f"Error computing job fit: {e}")
        return 0.0
