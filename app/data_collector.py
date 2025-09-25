import logging
from sqlalchemy.orm import Session
from tqdm import tqdm

from . import crud, recommendations

# --- Configuration ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DataCollector")

# --- MOCK DATA GENERATION ---
# Instead of calling the broken API, we generate realistic fake data.
def generate_mock_data():
    """Creates a set of fake users, posts, and interactions."""
    users = [
        {"id": "user_001", "username": "alpha"},
        {"id": "user_002", "username": "beta"},
        {"id": "user_003", "username": "gamma"},
    ]
    posts = [
        # Motivational Videos
        {"id": "post_101", "title": "Unlock Your Potential", "description": "A powerful video about achieving your dreams.", "project_code": "motivation"},
        {"id": "post_102", "title": "The Power of Positive Thinking", "description": "Change your mindset, change your life.", "project_code": "motivation"},
        {"id": "post_103", "title": "How to Overcome Procrastination", "description": "Practical tips to stop delaying and start doing.", "project_code": "motivation"},
        # Mindfulness Videos
        {"id": "post_201", "title": "Guided Meditation for Beginners", "description": "Find calm and peace in just 10 minutes.", "project_code": "mindfulness"},
        {"id": "post_202", "title": "Living in the Present Moment", "description": "A talk on the importance of mindfulness.", "project_code": "mindfulness"},
        # Leadership Videos
        {"id": "post_301", "title": "What Makes a Great Leader?", "description": "Explore the key qualities of effective leadership.", "project_code": "leadership"},
    ]
    # User 'alpha' likes motivation, 'beta' likes mindfulness
    interactions = [
        {"user_id": "user_001", "post_id": "post_101", "interaction_type": "like"},
        {"user_id": "user_001", "post_id": "post_102", "interaction_type": "view"},
        {"user_id": "user_002", "post_id": "post_201", "interaction_type": "like"},
        {"user_id": "user_002", "post_id": "post_202", "interaction_type": "view"},
        {"user_id": "user_003", "post_id": "post_301", "interaction_type": "like"},
    ]
    return users, posts, interactions

# --- Main Collection and Processing Logic ---
def run_collection(db: Session):
    """The main function to orchestrate the entire data collection and processing pipeline."""
    logger.info("--- Starting Data Collection and Processing (Using Mock Data) ---")

    users_data, posts_data, interactions_data = generate_mock_data()

    # 1. Create Users and Posts
    crud.bulk_create_users(db, users_data)
    crud.bulk_create_posts(db, posts_data)
    logger.info("Mock users and posts stored in the database.")

    # 2. Create Interactions
    crud.bulk_create_interactions(db, interactions_data)
    logger.info("Mock interactions stored in the database.")

    # 3. Generate and Store Embeddings
    logger.info("Generating text embeddings for all mock posts...")
    posts_to_embed = crud.get_all_posts(db)
    for post in tqdm(posts_to_embed, desc="Generating Embeddings"):
        text_to_embed = f"{post.title or ''} {post.description or ''}".strip()
        if text_to_embed:
            embedding = recommendations.model.encode(text_to_embed, convert_to_tensor=False).tolist()
            crud.update_post_embedding(db, post.id, embedding)
    db.commit()
    logger.info("Embeddings generated and stored for mock data.")
    logger.info("--- Mock Data Collection and Processing Complete ---")