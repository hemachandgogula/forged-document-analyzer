"""Pytest configuration and fixtures."""

import io
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.main import app
from app.core.config import settings
from app.core.database import Base, get_db
from app.models.user import User
from app.models.tenant import Tenant
from app.models.document import Document
from app.services.auth_service import AuthService


# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
)

test_session_maker = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    import asyncio

    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session():
    """Create test database session."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with test_session_maker() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession):
    """Create test client."""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def test_tenant(db_session: AsyncSession):
    """Create test tenant."""
    tenant = Tenant(
        name="Test Tenant",
        slug="test-tenant",
        status="active",
        max_users=10,
        max_documents=100,
    )
    db_session.add(tenant)
    await db_session.commit()
    await db_session.refresh(tenant)
    return tenant


@pytest.fixture(scope="function")
async def test_user(db_session: AsyncSession, test_tenant: Tenant):
    """Create test user."""
    user = User(
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        role="analyst",
        tenant_id=str(test_tenant.id),
        status="active",
        is_active=True,
    )
    user.set_password("testpassword")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
async def authenticated_client(client: AsyncClient, test_user: User):
    """Create authenticated test client."""
    response = await client.post(
        "/api/v1/auth/login",
        json={"username": test_user.username, "password": "testpassword"},
    )
    token = response.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers=headers,
    ) as ac:
        yield ac


@pytest.fixture(scope="function")
def temp_image_file():
    """Create temporary image file for testing."""
    from PIL import Image

    image = Image.new("RGB", (100, 100), color="red")
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format="JPEG")
    img_byte_arr.seek(0)
    return img_byte_arr


@pytest.fixture(scope="function")
async def test_document(db_session: AsyncSession, test_user: User, test_tenant: Tenant):
    """Create test document."""
    document = Document(
        filename="test.jpg",
        original_filename="test.jpg",
        file_path="/fake/path/test.jpg",
        file_size=1024,
        file_type="jpg",
        mime_type="image/jpeg",
        status="uploaded",
        risk_score=0,
        risk_level="low",
        confidence=0.0,
        tenant_id=str(test_tenant.id),
        uploaded_by=str(test_user.id),
    )
    db_session.add(document)
    await db_session.commit()
    await db_session.refresh(document)
    return document
