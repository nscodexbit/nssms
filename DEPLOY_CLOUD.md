# Cloud Platform Deployment

## Option 1: Render.com

### Quick Deploy

1. Push code to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com)
3. Create new Web Service
4. Connect your GitHub repository

### Configuration

```yaml
# render.yaml (optional)
services:
  - type: web
    name: studenthub
    env: python
    buildCommand: pip install -r backend/requirements.txt
    startCommand: gunicorn backend.app:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
```

### Database

- Use Render's managed PostgreSQL for production
- Or use the included SQLite for development

## Option 2: Railway.app

### Deploy with CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Deploy
railway up
```

### Configuration

```json
// railway.json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS_PYTHON"
  },
  "deploy": {
    "numReplicas": 1,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

## Option 3: Fly.io

### Deploy

```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Create app
fly launch

# Set secrets
fly secrets set SECRET_KEY=your-secret-key

# Deploy
fly deploy
```

### fly.toml Example

```toml
app = "studenthub"

[build]
  builder = "paketobuildpacks/builder:base"

[[services]]
  http_port = 8080
  processes = ["app"]

[[services.ports]]
  port = 80

[[services.ports]]
  port = 443
```

## Option 4: Heroku

### Deploy with Git

```bash
# Install Heroku CLI
# Create Heroku app
heroku create studenthub-app

# Add buildpack
heroku buildpacks:set heroku/python

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main
```

### Procfile

```
web: gunicorn backend.app:app
```

## Option 5: Railway + PostgreSQL

For production with PostgreSQL:

1. Create Railway project
2. Add PostgreSQL plugin
3. Get connection string
4. Set `DATABASE_URL` environment variable

```bash
railway variables set DATABASE_URL=postgres://...
```

## Common Cloud Settings

### Environment Variables

```
FLASK_ENV=production
SECRET_KEY=<generate-secure-random-key>
DATABASE_URL=<your-database-url>
```

### Security

- Always use HTTPS in production
- Set secure session cookies
- Enable rate limiting

## Scaling

- Add more replicas for traffic
- Use CDN for static files
- Enable caching
