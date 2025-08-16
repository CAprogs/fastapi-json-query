from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi_pagination import Page, add_pagination
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from faker import Faker
from contextlib import asynccontextmanager
from models import User, UserOut, JSONPathResult, get_db
from typing import Any, AsyncGenerator
import json
import random


fake_fr = Faker("fr_FR")
themes = ["dark", "light", "auto", "blue", "green"]
languages = ["fr", "en", "es", "de", "it"]
hero_names = [
    "Iron Man",
    "Captain America",
    "Thor",
    "Hulk",
    "Black Widow",
    "Hawkeye",
    "Spider-Man",
    "Doctor Strange",
]
powers = [
    "Super strength",
    "Flight",
    "Invisibility",
    "Telepathy",
    "Speed",
    "Intelligence",
    "Magic",
    "Technology",
]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    db = next(get_db())

    # Vérifier si des données existent déjà
    existing_count = db.query(User).count()

    if existing_count == 0:
        for _ in range(201):  # Création de 201 utilisateurs
            num_heroes = random.randint(1, 4)
            user_preferences = {
                "theme": random.choice(themes),
                "language": random.choice(languages),
                "heros": [
                    {"name": random.choice(hero_names), "power": random.choice(powers)}
                    for _ in range(num_heroes)
                ],
            }

            user = User(
                name=fake_fr.first_name(),
                surname=fake_fr.last_name(),
                preferences=json.dumps(user_preferences).encode("utf-8"),
            )
            db.add(user)
        db.commit()
        print(f"✅ {201} utilisateurs créés avec succès")

    yield


app = FastAPI(lifespan=lifespan)


# Route pour récupérer les utilisateurs paginés
@app.get("/users")
async def get_users(
    db: Session = Depends(get_db), name: str | None = None
) -> Page[UserOut]:
    query = select(User).order_by(User.id)
    if name:
        query = query.where(User.name.like(f"%{name}%"))
    return paginate(db, query)


@app.get("/users/json-field")
async def get_json_field(
    json_path: str = Query(
        ...,
        example="$.theme",
        description="Chemin JSON (ex: $.theme, $.heros[0].name, $.language)",
    ),
    db: Session = Depends(get_db),
) -> list[JSONPathResult]:
    """
    Récupère une valeur spécifique d'un champ JSON en utilisant l'opérateur ->>

    Exemples de json_path :
    - $.theme : Récupère le thème
    - $.language : Récupère la langue
    - $.heros[0].name : Nom du premier héros
    - $.heros[*].power : Tous les pouvoirs des héros
    """
    try:
        # Utilisation de l'opérateur ->> pour récupérer la valeur comme texte
        query = text("""
            SELECT
                id,
                name,
                :json_path as json_path,
                preferences ->> :json_path as value
            FROM users
            WHERE preferences ->> :json_path IS NOT NULL
            ORDER BY id
        """)

        result = db.execute(query, {"json_path": json_path}).fetchall()

        return [
            JSONPathResult(
                user_id=row[0],
                user_name=row[1],
                value=row[3] if row[3] else None,
            )
            for row in result
        ]
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Erreur dans le chemin JSON: {str(e)}"
        )


@app.get("/users/json-object")
async def get_json_object(
    json_path: str = Query(
        ...,
        example="$.heros[0]",
        description="Chemin JSON pour récupérer un objet complet",
    ),
    db: Session = Depends(get_db),
) -> Page[JSONPathResult]:
    """
    Récupère un objet JSON complet en utilisant l'opérateur ->

    Exemples :
    - $.heros[0] : Premier héros complet
    - $.heros : Tous les héros
    - $ : Toutes les préférences
    """
    try:
        # Échappement du json_path pour éviter les injections
        safe_json_path = json_path.replace("'", "''")
        # Utilisation de l'opérateur -> pour récupérer l'objet JSON
        query = text(f"""
            SELECT
                id as user_id,
                name as user_name,
                preferences -> '{safe_json_path}' as value
            FROM users
            WHERE preferences -> '{safe_json_path}' IS NOT NULL
            ORDER BY id
        """)

        return paginate(
            db,
            query,
            transformer=lambda items: [
                JSONPathResult(
                    user_id=row[0],
                    user_name=row[1],
                    value=json.loads(row[2]) if row[2] else None,
                )
                for row in items
            ],
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Erreur dans le chemin JSON: {str(e)}"
        )


# Ajout de la pagination à l'application
add_pagination(app)
