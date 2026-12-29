import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.main import app
from app.db.session import get_db
from app.db.base import Base
from app.models import Profile, User
from app.core.security import get_password_hash

TEST_ADMIN_EMAIL = "admin@test.com"
TEST_ADMIN_PASSWORD = "strongpassword123"

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    TEST_DATABASE_URL, 
    echo=False
)
TestingSessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False, 
    class_=AsyncSession
)


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with engine.begin() as conn:
        # Crée les tables si elles n'existent pas
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()

    async with engine.begin() as conn:
        # Nettoie les tables après chaque test
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_user(
    db_session: AsyncSession
) -> User:
    user = User(
        username="admin",
        email=TEST_ADMIN_EMAIL,
        hashed_password=get_password_hash(TEST_ADMIN_PASSWORD),
        is_active=True,
    )

    db_session.add(user)
    await db_session.flush()

    profile = Profile(
        user_id=user.id,
        first_name="Glan",
        last_name="Dev",
        title="Backend Developer",
        contact_email="contact@test.com",
    )

    db_session.add(profile)
    await db_session.commit()
    await db_session.refresh(user)
    return user

@pytest_asyncio.fixture
async def auth_headers(
    client: AsyncClient, 
    admin_user: User
) -> dict:
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": TEST_ADMIN_EMAIL, "password": TEST_ADMIN_PASSWORD},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}