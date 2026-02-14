# Deployment Guide

## Production Deployment

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Nginx (optional, for reverse proxy)

### Backend Deployment

1. **Setup PostgreSQL**
```bash
createdb brd_platform
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with production values:
# - DATABASE_URL=postgresql://user:pass@localhost/brd_platform
# - SECRET_KEY=<generate-secure-key>
# - API credentials for Gmail, Slack, etc.
```

3. **Install Dependencies**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

4. **Run Migrations**
```bash
# Database tables are auto-created on first run
# For production, consider using Alembic for migrations
```

5. **Start Server**
```bash
# Using Gunicorn for production
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Frontend Deployment

1. **Build Frontend**
```bash
cd frontend
npm install
npm run build
```

2. **Serve Static Files**
```bash
# Option 1: Using Nginx
# Copy dist/ folder to /var/www/brd-platform
# Configure Nginx to serve static files and proxy API requests

# Option 2: Using Node.js
npm install -g serve
serve -s dist -l 3000
```

### Nginx Configuration Example

```nginx
server {
    listen 80;
    server_name brd-platform.example.com;

    # Frontend
    location / {
        root /var/www/brd-platform;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
RUN python -m spacy download en_core_web_sm
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# Frontend Dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

### Docker Compose

```yaml
version: '3.8'
services:
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: brd_platform
      POSTGRES_USER: brd_user
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://brd_user:secure_password@db/brd_platform
    depends_on:
      - db

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  postgres_data:
```

## Security Checklist

- [ ] Change SECRET_KEY to a secure random value
- [ ] Use HTTPS in production
- [ ] Enable CORS only for trusted domains
- [ ] Implement rate limiting
- [ ] Set up database backups
- [ ] Enable logging and monitoring
- [ ] Secure API credentials in environment variables
- [ ] Implement user authentication
- [ ] Regular security updates

## Monitoring

- Use application monitoring (e.g., Sentry, DataDog)
- Set up log aggregation (e.g., ELK stack)
- Monitor API response times
- Track database performance
- Set up alerts for errors and downtime

## Scaling

- Use load balancer for multiple backend instances
- Implement Redis for caching
- Use CDN for frontend assets
- Consider message queue for async processing
- Database read replicas for heavy read loads
