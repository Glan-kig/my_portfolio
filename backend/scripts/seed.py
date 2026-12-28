import os
import sys
import asyncio

from dotenv import load_dotenv
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.user import User
from app.models.profile import Profile

from app.core.security import get_password_hash


load_dotenv()


async def seed_admin() -> None:
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if not all([admin_username, admin_email, admin_password]):
        print(
            "Erreur : définis ADMIN_USERNAME, ADMIN_EMAIL et ADMIN_PASSWORD dans ton .env.",
            file=sys.stderr,
        )
        sys.exit(1)

    async with AsyncSessionLocal() as db:
        try:
            # 1. Vérifie si l'admin existe déjà
            result = await db.execute(
                select(User).where(User.email == admin_email)
            )

            existing_user = result.scalar_one_or_none()

            if existing_user:
                user = existing_user
                print(f"Utilisateur admin déjà existant : {user.email}")
            else:
                user = User(
                    username=admin_username,
                    email=admin_email,
                    hashed_password=get_password_hash(admin_password),
                    is_active=True,
                )
                db.add(user)
                await db.flush()  # Récupère user.id sans encore committer
                print(f"Utilisateur admin créé : {user.email}")

            # 2. Crée le profil public s'il n'existe pas encore
            result = await db.execute(
                select(Profile).where(Profile.user_id == user.id)
            )
            existing_profile = result.scalar_one_or_none()

            if existing_profile:
                print(f"Profil public déjà existant (id={existing_profile.id}).")
            else:
                profile = Profile(
                    user_id=user.id,
                    first_name="Prénom",
                    last_name="Nom",
                    title="Développeur Backend (Python / FastAPI)",
                    bio="À compléter depuis l'interface d'administration.",
                    contact_email=admin_email,
                )
                db.add(profile)
                print("Profil public initial créé.")

            await db.commit()
            print("Seed terminé avec succès.")

        except Exception as exc:
            await db.rollback()
            print(f"Erreur pendant le seed : {exc}", file=sys.stderr)
            raise


if __name__ == "__main__":
    asyncio.run(seed_admin())