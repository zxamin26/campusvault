from fastapi import FastAPI
from sqlalchemy import text
from .database import engine

app = FastAPI(title="CampusVault",version="0.1.0")

@app.get("/health")
def greet():
    return {'status': 'healthy'}

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.fetchone())