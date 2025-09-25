import logging
import numpy as np
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer, util

from . import crud, models

# --- Configuration ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("recommendations")

# --- Globals ---
# This will hold the loaded model and data in memory
model: SentenceTransformer | None = None
post_embeddings: dict[int, list[float]] = {}
post_id_to_post: dict[int, models.Post] = {}

# --- Core Functions ---
def load_model():
    """Downloads or loads the SentenceTransformer model from cache."""
    global model
    if model is None:
        logger.info("Downloading/loading sentence-transformer model...")
        model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
        logger.info(f"Using device: {model.device}")
        logger.info("Model loaded successfully.")

def load_data_into_memory(db: Session):
    """Loads post embeddings from the DB into a fast in-memory dictionary."""
    global post_embeddings, post_id_to_post
    logger.info("Loading post embeddings from database into memory...")
    posts = crud.get_all_posts_with_embeddings(db)
    if not posts:
        logger.warning("No posts with embeddings found in the database.")
        return
        
    for post in posts:
        post_embeddings[post.id] = post.embedding
        post_id_to_post[post.id] = post
    logger.info(f"Loaded {len(post_embeddings)} post embeddings into memory.")

def get_recommendations(db: Session, username: str, project_code: str | None = None, n: int = 10) -> list[models.Post]:
    """
    Generates personalized recommendations for a user.
    If no personalized recommendations are found, it falls back to popular posts.
    """
    user = crud.get_user_by_username(db, username=username)
    if not user or not model or not post_embeddings:
        return []

    # Get IDs of posts the user has already interacted with
    interacted_post_ids = {interaction.post_id for interaction in user.interactions}

    # --- 1. Try to get personalized recommendations ---
    user_interaction_embeddings = [post_embeddings[post_id] for post_id in interacted_post_ids if post_id in post_embeddings]

    recommended_posts = []
    if user_interaction_embeddings:
        # ** THE FIX IS HERE: Ensure the user vector has the same data type (float32) as the model's embeddings **
        user_profile_vector = np.mean(user_interaction_embeddings, axis=0).astype(np.float32)
        
        # Calculate cosine similarity between user profile and all post embeddings
        candidate_ids = list(post_embeddings.keys())
        # Also ensure candidate vectors are the correct type for safety
        candidate_vectors = np.array([post_embeddings[cid] for cid in candidate_ids], dtype=np.float32)
        
        similarities = util.cos_sim(user_profile_vector, candidate_vectors)[0]
        similar_posts = sorted(zip(candidate_ids, similarities), key=lambda x: x[1], reverse=True)
        
        # Filter out posts the user has already seen and sort by score
        for post_id, score in similar_posts:
            if post_id in post_id_to_post:
                post = post_id_to_post[post_id]
                if post.id not in interacted_post_ids:
                    recommended_posts.append(post)

    # Optional: Filter by project_code if provided
    if project_code:
        recommended_posts = [p for p in recommended_posts if p.project_code == project_code]

    # --- 2. Fallback to popular posts if no personalized recommendations were found ---
    if not recommended_posts:
        logger.info(f"No personalized recommendations for '{username}'. Falling back to popular posts.")
        popular_posts = crud.get_popular_posts(db, limit=n, project_code=project_code)
        # Ensure we don't recommend things the user has already seen in the popular list either
        recommended_posts = [p for p in popular_posts if p.id not in interacted_post_ids]

    return recommended_posts[:n]

