# Deploying with Docker

## Prerequisites

- Docker
- Docker Compose

## Quick Start

```bash
# Build and start containers
docker-compose up -d

# View logs
docker-compose logs -f

# Stop containers
docker-compose down
```

## Access

- Application: http://localhost:5000
- (With nginx) http://localhost:80

## Production Deployment

### 1. Update Configuration

Edit `docker/docker-compose.yml`:

```yaml
environment:
  - FLASK_ENV=production
  - SECRET_KEY=your-secure-random-key
```

### 2. Build Production Image

```bash
docker build -t studenthub:latest .
```

### 3. Run with Production Settings

```bash
docker run -d \
  --name studenthub \
  -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/qr_codes:/app/qr_codes \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-secure-key \
  studenthub:latest
```

## Data Persistence

Mount volumes for:
- `/app/uploads` - Student photos
- `/app/qr_codes` - Generated QR codes
- Database file

## SSL/HTTPS

For production with HTTPS, use nginx with SSL certificates:

```bash
# Generate SSL certificates (Let's Encrypt)
certbot --nginx -d yourdomain.com
```

## Troubleshooting

```bash
# View container logs
docker logs studenthub

# Enter container shell
docker exec -it studenthub sh

# Check container status
docker ps
```
