from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from . import crud, models, schemas, recommendations, data_collector
from .database import SessionLocal, engine

# This creates the database tables if they don't exist.
# Alembic is the preferred way, but this is a fallback.
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Code to run on application startup ---
    print("INFO:app.main:Application startup...")

    # 1. Load the AI model into memory.
    print("INFO:app.main:Initializing recommendation model...")
    recommendations.load_model()
    print("INFO:app.main:Recommendation model loaded.")
    
    # 2. Connect to the database and check if it's empty.
    with SessionLocal() as db:
        # If there are no posts, run the data collection script.
        if not crud.get_any_post(db):
            print("INFO:app.main:Database is empty. Starting initial data collection...")
            data_collector.run_collection(db)
        else:
            print("INFO:app.main:Data already exists in the database.")
            
        # 3. Load embeddings from DB into memory for fast recommendation lookups.
        recommendations.load_data_into_memory(db)
        
    print("INFO:app.main:Application startup complete.")
    
    yield
    
    # --- Code to run on application shutdown ---
    print("INFO:app.main:Application shutdown...")


app = FastAPI(
    title="Empowerverse Video Recommendation API",
    description="A sophisticated recommendation system using deep neural networks.",
    version="1.0.0",
    lifespan=lifespan
)

# --- Add CORS Middleware ---
# This is the new section that fixes the "Failed to fetch" error.
# It allows web browsers (like the API docs) to make requests to your API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)


# Dependency to get a DB session for each request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/feed", response_model=schemas.FeedResponse, tags=["Recommendations"])
def get_personalized_feed(username: str, project_code: str = None, db: Session = Depends(get_db)):
    """
    Returns personalized or category-specific video recommendations for a user.

    - **username**: The username of the user to get recommendations for.
    - **project_code** (optional): The category to filter recommendations by.
    """
    user = crud.get_user_by_username(db, username=username)
    if user is None:
        raise HTTPException(status_code=404, detail=f"User '{username}' not found.")
    
    recommended_posts = recommendations.get_recommendations(
        db, username=username, project_code=project_code, n=20
    )

    if not recommended_posts:
        # Fallback if no specific recommendations could be generated
        print(f"WARN:app.main:No personalized recommendations for '{username}', falling back to popular posts.")
        recommended_posts = crud.get_popular_posts(db, limit=20, project_code=project_code)
        
    return {"username": username, "recommendations": recommended_posts}

