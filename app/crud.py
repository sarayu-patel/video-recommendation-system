from sqlalchemy.orm import Session
from typing import List, Dict, Any

from . import models, schemas

# --- User Functions ---

def get_user(db: Session, user_id: int):
    """Gets a single user by their internal database ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    """Gets a single user by their username."""
    return db.query(models.User).filter(models.User.username == username).first()

def get_all_users(db: Session):
    """Gets all users from the database."""
    return db.query(models.User).all()

def bulk_create_users(db: Session, users_data: List[Dict[str, Any]]):
    """Creates multiple users from a list of dictionaries, avoiding duplicates."""
    existing_usernames = {u.username for u in get_all_users(db)}
    new_users = []
    for user_data in users_data:
        username = user_data.get("username")
        if username and username not in existing_usernames:
            new_users.append(
                models.User(
                    external_id=user_data.get("id"),
                    username=username
                )
            )
            existing_usernames.add(username)
    if new_users:
        db.bulk_save_objects(new_users)
        db.commit()

# --- Post Functions ---

def get_any_post(db: Session) -> models.Post | None:
    """Checks if at least one post exists in the database."""
    return db.query(models.Post).first()

def get_post(db: Session, post_id: int):
    """Gets a single post by its internal database ID."""
    return db.query(models.Post).filter(models.Post.id == post_id).first()

def get_all_posts(db: Session):
    """Gets all posts from the database."""
    return db.query(models.Post).all()
    
def get_all_posts_with_embeddings(db: Session):
    """Gets all posts that have a non-null embedding vector."""
    return db.query(models.Post).filter(models.Post.embedding.isnot(None)).all()

def bulk_create_posts(db: Session, posts_data: List[Dict[str, Any]]):
    """Creates multiple posts from a list of dictionaries, avoiding duplicates."""
    existing_external_ids = {p.external_id for p in get_all_posts(db)}
    new_posts = []
    for post_data in posts_data:
        external_id = post_data.get("id")
        if external_id and external_id not in existing_external_ids:
            new_posts.append(
                models.Post(
                    external_id=external_id,
                    title=post_data.get("title"),
                    description=post_data.get("description"),
                    project_code=post_data.get("project_code")
                )
            )
            existing_external_ids.add(external_id)
    if new_posts:
        db.bulk_save_objects(new_posts)
        db.commit()

def update_post_embedding(db: Session, post_id: int, embedding: List[float]):
    """Updates a post with its calculated text embedding."""
    db.query(models.Post).filter(models.Post.id == post_id).update({"embedding": embedding})

def get_popular_posts(db: Session, limit: int = 20, project_code: str = None):
    """Gets a list of the most popular posts as a fallback."""
    query = db.query(models.Post)
    if project_code:
        query = query.filter(models.Post.project_code == project_code)
    return query.limit(limit).all()

# --- Interaction Functions ---

def bulk_create_interactions(db: Session, interactions_data: List[Dict[str, Any]]):
    """Creates multiple interactions from a list of dictionaries."""
    user_map = {u.external_id: u.id for u in get_all_users(db)}
    post_map = {p.external_id: p.id for p in get_all_posts(db)}

    new_interactions = []
    for interaction_data in interactions_data:
        user_external_id = interaction_data.get("user_id")
        post_external_id = interaction_data.get("post_id")

        if user_external_id in user_map and post_external_id in post_map:
            new_interactions.append(
                models.Interaction(
                    user_id=user_map[user_external_id],
                    post_id=post_map[post_external_id],
                    interaction_type=interaction_data.get("interaction_type"),
                    rating=interaction_data.get("rating")
                )
            )
    
    if new_interactions:
        db.bulk_save_objects(new_interactions)
        db.commit()

