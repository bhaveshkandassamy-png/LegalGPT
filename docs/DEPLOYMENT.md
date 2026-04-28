# Deployment Guide

This guide explains how to deploy LegalGPT to production environments.

## Deployment Options

1. **Local/Development** - Single machine, for testing
2. **VPS/Cloud Server** - Linux server (AWS EC2, DigitalOcean, etc.)
3. **Docker** - Containerized deployment
4. **Kubernetes** - Orchestrated containers

## Option 1: Simple VPS Deployment (Linux/Ubuntu)

### 1. Server Setup

```bash
# SSH into server
ssh user@your-server.com

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3-pip python3-venv curl git
```

### 2. Install Ollama

```bash
# Download and install Ollama
curl https://ollama.ai/install.sh | sh

# Start Ollama service
sudo systemctl start ollama
sudo systemctl enable ollama

# Pull model
ollama pull llama3.2
```

### 3. Deploy LegalGPT

```bash
# Clone repository
git clone https://github.com/yourusername/LegalGPT.git
cd LegalGPT

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python app.py  # Then Ctrl+C
```

### 4. Run with Production Server (Gunicorn)

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn (4 workers)
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 5. Setup Reverse Proxy (Nginx)

```bash
# Install Nginx
sudo apt install -y nginx

# Create config file
sudo nano /etc/nginx/sites-available/legalgpt
```

**Add this configuration:**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/LegalGPT/static;
        expires 30d;
    }
}
```

**Enable and restart Nginx:**

```bash
sudo ln -s /etc/nginx/sites-available/legalgpt /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 6. SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is setup automatically
```

### 7. Systemd Service (Auto-restart)

Create `/etc/systemd/system/legalgpt.service`:

```ini
[Unit]
Description=LegalGPT Flask Application
After=network.target

[Service]
User=legalgpt_user
WorkingDirectory=/home/legalgpt_user/LegalGPT
Environment="PATH=/home/legalgpt_user/LegalGPT/venv/bin"
ExecStart=/home/legalgpt_user/LegalGPT/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable service:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable legalgpt
sudo systemctl start legalgpt
```

---

## Option 2: Docker Deployment

### 1. Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy application
COPY . .

# Create directories
RUN mkdir -p uploads generated_docs

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### 2. Create Docker Compose

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: legalgpt_ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_DEBUG=false
    restart: always

  legalgpt:
    build: .
    container_name: legalgpt_web
    ports:
      - "5000:5000"
    volumes:
      - ./uploads:/app/uploads
      - ./generated_docs:/app/generated_docs
      - ./chroma_db:/app/chroma_db
      - ./legalgpt.db:/app/legalgpt.db
    environment:
      - FLASK_ENV=production
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      - ollama
    restart: always

  nginx:
    image: nginx:alpine
    container_name: legalgpt_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - legalgpt
    restart: always

volumes:
  ollama_data:
```

### 3. Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## Option 3: Kubernetes Deployment

### 1. Create Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: legalgpt-deployment
  labels:
    app: legalgpt
spec:
  replicas: 3
  selector:
    matchLabels:
      app: legalgpt
  template:
    metadata:
      labels:
        app: legalgpt
    spec:
      containers:
      - name: legalgpt
        image: your-registry/legalgpt:latest
        ports:
        - containerPort: 5000
        env:
        - name: FLASK_ENV
          value: "production"
        - name: OLLAMA_HOST
          value: "http://ollama-service:11434"
        volumeMounts:
        - name: uploads
          mountPath: /app/uploads
        - name: generated
          mountPath: /app/generated_docs
        - name: chroma
          mountPath: /app/chroma_db
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
      volumes:
      - name: uploads
        persistentVolumeClaim:
          claimName: legalgpt-uploads-pvc
      - name: generated
        persistentVolumeClaim:
          claimName: legalgpt-generated-pvc
      - name: chroma
        persistentVolumeClaim:
          claimName: legalgpt-chroma-pvc

---
apiVersion: v1
kind: Service
metadata:
  name: legalgpt-service
spec:
  selector:
    app: legalgpt
  ports:
  - protocol: TCP
    port: 80
    targetPort: 5000
  type: LoadBalancer
```

### 2. Deploy

```bash
# Create persistent volumes
kubectl apply -f pvc.yaml

# Deploy to cluster
kubectl apply -f deployment.yaml

# Check deployment
kubectl get deployments
kubectl get pods
```

---

## Production Configuration

### Environment Variables (.env)

```env
FLASK_ENV=production
FLASK_DEBUG=False
SQLALCHEMY_DATABASE_URI=postgresql://user:password@db:5432/legalgpt
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=llama3.2
UPLOAD_MAX_SIZE=16777216
SECRET_KEY=your-secure-random-key-here
```

### Database: PostgreSQL

For production, migrate from SQLite to PostgreSQL:

```bash
# Install PostgreSQL driver
pip install psycopg2-binary

# Update connection string
SQLALCHEMY_DATABASE_URI=postgresql://user:password@localhost/legalgpt
```

### Caching: Redis

Add Redis for session caching:

```bash
pip install redis flask-session
```

### Monitoring

#### Prometheus Metrics

```bash
pip install prometheus-client
```

#### Logging

```python
import logging
logging.basicConfig(
    filename='legalgpt.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

## Security Checklist

- [ ] HTTPS enabled (SSL certificate)
- [ ] Firewall configured (port 80, 443 only)
- [ ] Environment variables protected (.env not in git)
- [ ] Database credentials secured
- [ ] Regular backups configured
- [ ] Security updates applied
- [ ] Rate limiting configured
- [ ] CORS restricted to known domains
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS protection (Jinja2 escaping)
- [ ] CSRF tokens enabled
- [ ] Password hashing (werkzeug)

---

## Scaling Strategy

### Horizontal Scaling (Multiple Servers)

```
Load Balancer
    ├─ Server 1: LegalGPT + Ollama
    ├─ Server 2: LegalGPT + Ollama
    └─ Server 3: LegalGPT + Ollama
         ↓
    PostgreSQL (Centralized)
    Redis (Shared)
    S3 Storage (Shared)
```

### Vertical Scaling (Bigger Server)

- Increase RAM for ChromaDB
- More CPU cores for LLM inference
- SSD storage for faster I/O

### Database Optimization

```sql
-- Create indexes
CREATE INDEX idx_user_email ON user(email);
CREATE INDEX idx_document_user_id ON document(user_id);
CREATE INDEX idx_chat_user_id ON chat_history(user_id);
```

---

## Backup & Recovery

### Daily Database Backup

```bash
# Create backup script
#!/bin/bash
pg_dump legalgpt > /backups/legalgpt-$(date +%Y%m%d).sql

# Add to cron
0 2 * * * /scripts/backup.sh
```

### Restore from Backup

```bash
psql legalgpt < /backups/legalgpt-20260428.sql
```

---

## Monitoring & Alerting

### Key Metrics

- Application uptime
- Request latency (p50, p95, p99)
- Error rate
- Database connection pool
- Ollama availability
- Storage usage

### Alerting

- Uptime drops below 99.9%
- Error rate exceeds 1%
- Response time > 10 seconds
- Disk usage > 80%
- Ollama unavailable

---

## Troubleshooting

### Common Issues

**Port already in use:**
```bash
lsof -i :5000
kill -9 <PID>
```

**Database connection pooling:**
```python
SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_size": 10,
    "pool_recycle": 3600,
}
```

**Ollama model not found:**
```bash
ollama pull llama3.2
```

---

## Rollback Strategy

1. Keep previous version tagged in git
2. Docker image versioning: `legalgpt:v1.0.0`
3. Database migrations are reversible
4. Keep 2-week backup history

```bash
# Rollback Docker
docker pull your-registry/legalgpt:v0.9.9
docker-compose down
docker-compose up -d
```

---

Last Updated: April 2026
