from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.dialects.sqlite import BLOB
from typing import Any, Generator
from sqlalchemy.orm.session import Session


# Configuration de la base de données SQLite
DATABASE_URL = "sqlite:///./test.db"

# Création du moteur SQLAlchemy avec un argument spécifique à SQLite
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Création de la session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Création de la base
Base = declarative_base()  # type: ignore


# Modèle SQLAlchemy (inchangé)
class User(Base):  # type: ignore
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String)
    surname = Column(String)
    preferences = Column(BLOB, index=True)


# Création de la table dans la base de données
Base.metadata.create_all(bind=engine)


class Hero(BaseModel):
    name: str = Field(..., examples=["Iron Man"])
    power: str = Field(..., examples=["Genius-level intellect"])


class Preference(BaseModel):
    theme: str = Field(..., examples=["dark"])
    language: str = Field(..., examples=["fr"])
    heros: list[Hero] = Field(
        ...,
        examples=[
            {"name": "Iron Man", "power": "Genius-level intellect"},
            {"name": "Captain America", "power": "Super soldier serum"},
        ],
    )


# Modèle de base pour les utilisateurs
class UserOut(BaseModel):
    name: str = Field(..., examples=["Steve"])
    surname: str = Field(..., examples=["Rogers"])
    preferences: Preference = Field(
        ...,
        examples=[
            {
                "theme": "dark",
                "language": "fr",
                "heros": [
                    {"name": "Iron Man", "power": "Genius-level intellect"},
                    {"name": "Captain America", "power": "Super soldier serum"},
                ],
            }
        ],
    )


# Modèle pour les résultats de requêtes JSON Path
class JSONPathResult(BaseModel):
    """Résultat d'une requête JSON Path"""

    user_id: int
    user_name: str
    value: Any


# Dépendance pour obtenir la session de base de données
def get_db() -> Generator[Session, Any, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
