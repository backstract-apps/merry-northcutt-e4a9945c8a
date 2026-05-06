

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-e78283c9ddd54c138356da0f0869a09f-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzgwNTI5NDIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRmYzM2LWFhMDEtN2NiNS1iYzRhLWJlMWU1Mjk4NTJmYiJdfSwicnciOnsibnMiOlsiMDE5ZGZjMzYtYWEwMS03Y2I1LWJjNGEtYmUxZTUyOTg1MmZiIl19fSwicmlkIjoiNmFlZDQwM2ItYmY0Ni00MWU2LWJjZWMtYzk1OTM2Zjk2ZjI1In0.VTINGu5erDzuvvJsw6CuRVBz9YXZ015Aw146xZUlvi6MhOcE9pNfVxCGxgGn_cLPr-8L26xAcIcRbrybiFbxCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

