# Deployment Guide

This guide covers deploying the Forged Document Analyzer API to production.

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis (optional, for caching)
- 4GB+ RAM recommended
- Sufficient disk space for document uploads

## Production Checklist

- [ ] Set strong SECRET_KEY in environment
- [ ] Configure secure database connection with SSL
- [ ] Enable HTTPS/TLS
- [ ] Set appropriate CORS settings
- [ ] Configure file storage limits
- [ ] Set up backup strategy
- [ ] Enable audit logging
- [ ] Configure monitoring and alerting
- [ ] Set up log aggregation
- [ ] Configure rate limiting
- [ ] Review and update allowed file types

## Environment Variables for Production

```bash
# Application
APP_ENV=production
DEBUG=False

# Database (use SSL connection strings)
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname?sslmode=require

# Security
SECRET_KEY=<generate-strong-random-key>
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Storage
MAX_FILE_SIZE=52428800
UPLOAD_DIR=/var/uploads/forged-doc-analyzer

# Risk Thresholds
RISK_SCORE_HIGH_THRESHOLD=80
RISK_SCORE_MEDIUM_THRESHOLD=50

# Audit Logging
AUDIT_LOG_ENABLED=True
AUDIT_LOG_RETENTION_DAYS=90
```

## Deployment Options

### Option 1: Docker Compose

1. Create production `.env` file:
```bash
cp .env.example .env.prod
# Edit .env.prod with production values
```

2. Run with production configuration:
```bash
docker-compose -f docker-compose.yml --env-file .env.prod up -d
```

3. Scale as needed:
```bash
docker-compose up -d --scale api=4
```

### Option 2: Kubernetes

Create `k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forged-doc-analyzer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: forged-doc-analyzer
  template:
    metadata:
      labels:
        app: forged-doc-analyzer
    spec:
      containers:
      - name: api
        image: forged-doc-analyzer:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: app-secret
              key: key
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
```

### Option 3: Traditional Server

1. Set up Python environment:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run migrations:
```bash
alembic upgrade head
```

3. Start with gunicorn:
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

4. Set up nginx reverse proxy:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Increase timeout for large uploads
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
    }
}
```

## Database Setup

1. Create production database:
```sql
CREATE DATABASE forged_doc_analyzer;
CREATE USER forged_doc_analyzer WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE forged_doc_analyzer TO forged_doc_analyzer;
```

2. Run migrations:
```bash
alembic upgrade head
```

3. Create initial tenant and admin user:
```python
# Use a script or the API
POST /api/v1/tenants/
{
    "name": "Organization",
    "slug": "org-slug",
    "contact_email": "admin@org.com"
}

POST /api/v1/users/
{
    "username": "admin",
    "email": "admin@org.com",
    "password": "strong_password",
    "role": "admin",
    "tenant_id": "<tenant-id>"
}
```

## Monitoring

### Health Checks

- Health endpoint: `GET /health`
- Should return: `{"status": "healthy"}`

### Metrics to Monitor

- Request/response times
- Document processing queue length
- Database connection pool usage
- Disk space (uploads directory)
- Error rates
- Authentication failures

### Logging

Configure structured logging:
```python
# In production settings
import structlog

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)
```

## Backup Strategy

1. Database backups:
```bash
# Daily backup
pg_dump -U postgres forged_doc_analyzer | gzip > backup_$(date +%Y%m%d).sql.gz

# Restore
gunzip < backup_YYYYMMDD.sql.gz | psql -U postgres forged_doc_analyzer
```

2. Document backups:
```bash
# Sync uploads to backup location
rsync -avz /var/uploads/forged-doc-analyzer/ backup-server:/backup/uploads/
```

## Scaling

### Horizontal Scaling

- Run multiple API instances behind load balancer
- Use Redis for session sharing if needed
- Consider CDN for static files

### Database Scaling

- Use connection pooling (already configured)
- Consider read replicas for heavy read workloads
- Index optimization for frequent queries

### File Storage

- Use object storage (S3, GCS, Azure Blob) for production
- Implement CDN for faster downloads
- Set up lifecycle policies for old files

## Security

### SSL/TLS

Use Let's Encrypt for free SSL:
```bash
sudo certbot --nginx -d your-domain.com
```

### Firewall Rules

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow PostgreSQL (restrict IP)
sudo ufw allow from <your-ip> to any port 5432

# Enable firewall
sudo ufw enable
```

### Rate Limiting

Consider using nginx rate limiting or Redis-based rate limiting:

```nginx
# In nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

location /api/ {
    limit_req zone=api_limit burst=20;
    proxy_pass http://127.0.0.1:8000;
}
```

## Troubleshooting

### Database Connection Issues

Check connection pool settings:
```python
# In settings
database_pool_size = 20
database_max_overflow = 10
```

### Memory Issues

- Monitor processing queue length
- Implement file size limits
- Add swap space if needed

### Slow Performance

- Index frequently queried fields
- Use database query optimization
- Consider caching with Redis
- Monitor slow queries

## Update Procedure

1. Backup database and files
2. Pull new code:
```bash
git pull origin main
```

3. Update dependencies:
```bash
pip install -r requirements.txt --upgrade
```

4. Run migrations:
```bash
alembic upgrade head
```

5. Restart application:
```bash
# If using docker-compose
docker-compose restart api

# If using systemd
sudo systemctl restart forged-doc-analyzer
```

## Maintenance

### Regular Tasks

- Review and clean up old logs
- Archive old documents
- Update dependencies
- Review audit logs
- Check disk space
- Test backup/restore procedures

### Performance Tuning

- Monitor database query performance
- Optimize slow queries
- Review and adjust worker count
- Tune connection pool settings
- Monitor memory usage

## Support

For issues or questions:
1. Check logs: `/var/log/forged-doc-analyzer/`
2. Review documentation: `/docs`
3. Open GitHub issue with details
