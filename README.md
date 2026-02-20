# Forged Document Analyzer

A comprehensive FastAPI backend for detecting document forgery using AI/ML techniques with multi-tenancy support, risk scoring, and audit logging.

## Features

- **Document Forgery Detection**: Advanced AI/ML algorithms for detecting document manipulation
  - Image forgery detection (compression artifacts, noise analysis, ELA, CFA pattern analysis)
  - PDF document analysis
  - Multiple analysis techniques with confidence scoring

- **Multi-Tenancy**: Complete tenant isolation with:
  - Tenant-specific data segregation
  - Resource limits per tenant
  - Tenant management APIs

- **Async Processing**: Background document analysis for better performance

- **Risk Scoring Engine**: Intelligent risk assessment with:
  - Configurable risk thresholds
  - Risk level classification (Low, Medium, High)
  - Detailed analysis results

- **Audit Logging**: Comprehensive tracking of all system actions:
  - User actions (login, logout, CRUD operations)
  - Document operations (upload, analyze, delete, view)
  - System events and errors
  - Configurable retention periods

- **Authentication & Authorization**:
  - JWT-based authentication
  - Role-based access control (Admin, Analyst, Viewer)
  - Secure password hashing with bcrypt

- **API Documentation**: Auto-generated OpenAPI/Swagger docs

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL with async SQLAlchemy
- **Authentication**: JWT tokens with python-jose
- **ML/AI**: OpenCV, scikit-learn, PyTorch
- **Testing**: pytest with async support
- **Code Quality**: black, isort, flake8, mypy

## Installation

1. Clone the repository:
```bash
git clone https://github.com/hemachandgogula/forged-document-analyzer.git
cd forged-document-analyzer
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Set up database:
```bash
# Create PostgreSQL database
createdb forged_doc_analyzer

# Run migrations
alembic upgrade head
```

## Configuration

Key environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | postgresql+asyncpg://... |
| `SECRET_KEY` | JWT secret key | (Change in production) |
| `MAX_FILE_SIZE` | Maximum upload size (bytes) | 52428800 (50MB) |
| `RISK_SCORE_HIGH_THRESHOLD` | High risk threshold | 80 |
| `RISK_SCORE_MEDIUM_THRESHOLD` | Medium risk threshold | 50 |
| `AUDIT_LOG_ENABLED` | Enable audit logging | True |

## Running the Application

Development:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Production:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Authenticate and get tokens
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/logout` - Logout

### Tenants
- `POST /api/v1/tenants/` - Create tenant (admin)
- `GET /api/v1/tenants/{tenant_id}` - Get tenant details
- `PUT /api/v1/tenants/{tenant_id}` - Update tenant (admin)

### Users
- `POST /api/v1/users/` - Create user (admin)
- `GET /api/v1/users/me` - Get current user
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user

### Documents
- `POST /api/v1/documents/upload` - Upload document (triggers async analysis)
- `GET /api/v1/documents/` - List documents (with pagination)
- `GET /api/v1/documents/{document_id}` - Get document details
- `POST /api/v1/documents/{document_id}/analyze` - Trigger analysis
- `DELETE /api/v1/documents/{document_id}` - Delete document

### Audit Logs
- `GET /api/v1/audit/` - List audit logs (with filters)
- `GET /api/v1/audit/document/{document_id}` - Get logs for document
- `GET /api/v1/audit/user/{user_id}` - Get logs for user
- `DELETE /api/v1/audit/cleanup` - Clean up old logs (admin)

## Project Structure

```
forged-document-analyzer/
├── app/
│   ├── api/               # API endpoints
│   │   ├── v1/           # API version 1
│   │   └── deps.py       # Dependencies & middleware
│   ├── core/             # Core functionality
│   │   ├── config.py     # Configuration
│   │   ├── database.py   # Database setup
│   │   └── security.py   # Security utilities
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   └── main.py          # FastAPI app
├── tests/                # Test suite
├── alembic/              # Database migrations
├── uploads/              # Uploaded files
├── requirements.txt
├── .env.example
└── README.md
```

## Testing

Run tests:
```bash
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test
pytest tests/test_auth.py::test_login_success
```

## Database Migrations

Create new migration:
```bash
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback migration:
```bash
alembic downgrade -1
```

## Architecture Highlights

### Forgery Detection Algorithms

The system uses multiple forgery detection techniques:

1. **Compression Artifacts Analysis**: Detects JPEG compression inconsistencies
2. **Noise Level Analysis**: Identifies regions with inconsistent noise patterns
3. **Error Level Analysis (ELA)**: Finds differences in compression levels
4. **CFA Pattern Analysis**: Checks Color Filter Array pattern consistency
5. **Edge Consistency**: Detects unnatural edge distributions

### Risk Scoring

Risk scores are calculated based on:
- Number and severity of detected anomalies
- Confidence levels from analysis checks
- Configurable threshold settings

### Tenant Isolation

- All queries are filtered by tenant_id
- Each tenant has configurable resource limits
- Tenant data is logically separated

### Audit Logging

All critical actions are logged with:
- Actor information (user, role)
- Resource details
- Timestamps and IP addresses
- Request/response data

## Development

### Code Style

```bash
# Format code
black app/ tests/

# Sort imports
isort app/ tests/

# Lint
flake8 app/ tests/

# Type check
mypy app/
```

## Security Considerations

- Always use HTTPS in production
- Change the default SECRET_KEY
- Implement rate limiting
- Use environment variables for sensitive data
- Regularly update dependencies
- Enable audit logging in production
- Configure appropriate CORS settings

## Performance

- Async database operations
- Background document processing
- Connection pooling
- Efficient database indexing
- Configurable worker processes

## License

MIT License - see LICENSE file for details

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## Support

For issues and questions, please open an issue on GitHub.
