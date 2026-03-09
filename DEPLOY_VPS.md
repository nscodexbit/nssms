# VPS Deployment Guide

## Prerequisites

- Ubuntu 20.04+ VPS
- Root/sudo access
- Domain name (optional)

## Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.11 python3-pip python3-venv git nginx

# Install production server
sudo pip3 install gunicorn
```

## Step 2: Deploy Application

```bash
# Create application directory
sudo mkdir -p /var/www/studenthub
cd /var/www/studenthub

# Clone or upload your code
sudo git clone <your-repo> .

# Create virtual environment
sudo python3 -m venv venv
sudo source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Create necessary directories
mkdir -p uploads qr_codes

# Set permissions
sudo chmod 755 uploads qr_codes
sudo chown -R www-data:www-data /var/www/studenthub
```

## Step 3: Configure Gunicorn

Create `/var/www/studenthub/gunicorn.service`:

```ini
[Unit]
Description=Gunicorn instance for StudentHub
After=network.target

[Service]
Type=notify
WorkingDirectory=/var/www/studenthub
Environment="PATH=/var/www/studenthub/venv/bin"
ExecStart=/var/www/studenthub/venv/bin/gunicorn --workers 3 --bind unix:studenthub.sock -m 007 backend.app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo cp gunicorn.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
```

## Step 4: Configure Nginx

Create `/etc/nginx/sites-available/studenthub`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://unix:/var/www/studenthub/studenthub.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /uploads {
        alias /var/www/studenthub/uploads;
        expires 30d;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/studenthub /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 5: Set Environment Variables

```bash
# Edit environment file
sudo nano /var/www/studenthub/.env

# Add:
FLASK_ENV=production
SECRET_KEY=your-secure-random-key
```

## Step 6: SSL (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Maintenance

```bash
# View logs
sudo journalctl -u gunicorn -f

# Restart application
sudo systemctl restart gunicorn

# Update application
cd /var/www/studenthub
sudo git pull
sudo systemctl restart gunicorn
```
