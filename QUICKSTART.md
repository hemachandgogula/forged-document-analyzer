# Quick Start Guide

Get the Forged Document Analyzer up and running in 5 minutes.

## Prerequisites

- Python 3.11 or higher
- PostgreSQL 15 or higher (or use Docker)
- Docker and Docker Compose (optional, for containerized setup)

## Option 1: Docker (Recommended)

1. **Clone and start:**
```bash
git clone https://github.com/hemachandgogula/forged-document-analyzer.git
cd forged-document-analyzer
docker-compose up -d
```

2. **Access the API:**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test with curl:**
```bash
# Health check
curl http://localhost:8000/health
```

## Option 2: Manual Setup

1. **Run setup script:**
```bash
chmod +x setup.sh
./setup.sh
```

2. **Activate virtual environment:**
```bash
source venv/bin/activate
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

4. **Set up database:**
```bash
# Create PostgreSQL database
createdb forged_doc_analyzer

# Run migrations
alembic upgrade head
```

5. **Start the server:**
```bash
uvicorn app.main:app --reload
```

## First Steps

### 1. Create a Tenant (Admin)

```bash
curl -X POST http://localhost:8000/api/v1/tenants/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Organization",
    "slug": "my-org",
    "contact_email": "admin@example.com",
    "max_users": 10,
    "max_documents": 1000
  }'
```

### 2. Create an Admin User

First, you'll need to create a user manually in the database or use the API with admin credentials. Here's how to create a user with Python:

```python
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_maker
from app.models.user import User

async def create_admin():
    async with async_session_maker() as session:
        admin = User(
            username="admin",
            email="admin@example.com",
            full_name="Administrator",
            role="admin",
            tenant_id="<your-tenant-id>",
            status="active",
            is_active=True,
        )
        admin.set_password("SecurePass123")
        session.add(admin)
        await session.commit()
        print(f"Admin user created with ID: {admin.id}")

asyncio.run(create_admin())
```

### 3. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "SecurePass123"
  }'
```

Save the `access_token` from the response.

### 4. Upload a Document

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer <your-access-token>" \
  -F "file=@/path/to/your/document.jpg"
```

### 5. Check Analysis Results

```bash
curl -X GET http://localhost:8000/api/v1/documents/<document-id> \
  -H "Authorization: Bearer <your-access-token>"
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs - Interactive API explorer
- **ReDoc**: http://localhost:8000/redoc - Alternative documentation
- **OpenAPI JSON**: http://localhost:8000/openapi.json - Raw API spec

## Common Issues

### Database Connection Error

Make sure PostgreSQL is running:
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql
```

### Module Not Found Error

Make sure you're in the virtual environment:
```bash
source venv/bin/activate
```

### Permission Denied on Uploads

Create uploads directory with proper permissions:
```bash
mkdir -p uploads
chmod 755 uploads
```

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

## Next Steps

- Read [README.md](README.md) for comprehensive documentation
- Check [API.md](API.md) for detailed endpoint documentation
- Review [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Explore [IMPLEMENTATION.md](IMPLEMENTATION.md) to understand the architecture

## Support

For issues:
1. Check the logs: `logs/` directory
2. Review the documentation files
3. Open an issue on GitHub

## Example Use Cases

### Check if an ID card is forged

```bash
# Upload ID card
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@id_card.jpg"

# Get risk score
curl -X GET http://localhost:8000/api/v1/documents/<id> \
  -H "Authorization: Bearer <token>"
```

### View audit logs

```bash
# Get all audit logs
curl -X GET "http://localhost:8000/api/v1/audit/?limit=50" \
  -H "Authorization: Bearer <token>"

# Get logs for specific document
curl -X GET "http://localhost:8000/api/v1/audit/document/<doc-id>" \
  -H "Authorization: Bearer <token>"
```

### Create analyst users

```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer <admin-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "analyst1",
    "email": "analyst1@example.com",
    "password": "AnalystPass123",
    "full_name": "Analyst One",
    "role": "analyst",
    "tenant_id": "<tenant-id>"
  }'
```

Enjoy using the Forged Document Analyzer! 🚀
