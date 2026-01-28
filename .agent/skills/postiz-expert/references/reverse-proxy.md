# Reverse Proxy Configuration

## Caddy (Recommended - Simplest)

```caddy
postiz.yourdomain.com {
    reverse_proxy localhost:5000
}
```

For internal TLS (self-signed):
```caddy
postiz.yourdomain.com {
    reverse_proxy localhost:5000
    tls internal
}
```

## Nginx

### Installation (Ubuntu/Debian)

```bash
sudo apt update && sudo apt install nginx -y
sudo systemctl start nginx && sudo systemctl enable nginx
sudo apt install python3-certbot-nginx -y
```

### SSL Certificate Setup

**Option 1: Let's Encrypt (Production)**

```bash
# Create webroot directory
sudo mkdir -p /var/www/certbot/.well-known/acme-challenge
sudo chown -R www-data:www-data /var/www/certbot

# Get certificate
sudo certbot certonly --webroot -w /var/www/certbot \
  -d postiz.yourdomain.com \
  --email your@email.com --agree-tos --no-eff-email
```

**Option 2: Self-Signed (Development/Testing)**

```bash
# Create directory
sudo mkdir -p /etc/nginx/ssl

# Generate self-signed certificate
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/nginx/ssl/postiz.key \
  -out /etc/nginx/ssl/postiz.crt \
  -subj "/C=AR/ST=BuenosAires/L=CABA/O=NEXUM/CN=postiz.yourdomain.com"
```

### Complete Secure Configuration (Let's Encrypt)

Create `/etc/nginx/sites-available/postiz.yourdomain.com`:

```nginx
# HTTP -> HTTPS Redirect
server {
    listen 80;
    listen [::]:80;
    server_name postiz.yourdomain.com;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://$host$request_uri;
    }

    server_tokens off;
}

# HTTPS Configuration
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name postiz.yourdomain.com;

    server_tokens off;

    # SSL Certificates
    ssl_certificate /etc/letsencrypt/live/postiz.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/postiz.yourdomain.com/privkey.pem;
    ssl_trusted_certificate /etc/letsencrypt/live/postiz.yourdomain.com/chain.pem;

    # SSL Security
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
    ssl_session_tickets off;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;

    # OCSP Stapling
    ssl_stapling on;
    ssl_stapling_verify on;
    resolver 1.1.1.1 1.0.0.1 valid=300s;
    resolver_timeout 5s;

    # Security Headers
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer" always;

    # Reverse Proxy
    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket Support
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # File upload limit (100MB)
    client_max_body_size 100M;

    # Gzip compression
    gzip on;
    gzip_comp_level 6;
    gzip_min_length 1100;
    gzip_buffers 4 32k;
    gzip_proxied any;
    gzip_types text/plain text/css text/javascript application/json application/xml image/svg+xml;

    autoindex off;
}
```

### Self-Signed SSL Configuration (Development)

For IP-based access with self-signed certificate:

```nginx
server {
    listen 8443 ssl;
    server_name 168.231.98.115;

    ssl_certificate /etc/nginx/ssl/postiz.crt;
    ssl_certificate_key /etc/nginx/ssl/postiz.key;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    client_max_body_size 100M;
}
```

**IMPORTANT**: When using self-signed certificates:
- Browsers will show security warnings (click "Advanced" → "Proceed")
- For n8n integration, use internal HTTP URL to avoid SSL errors
- OAuth providers may reject self-signed certificates (use proper SSL for production)

### Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/postiz.yourdomain.com /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Simple Configuration (Without SSL Hardening)

```nginx
server {
    listen 80;
    server_name postiz.yourdomain.com;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

server {
    listen 443 ssl;
    server_name postiz.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/postiz.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/postiz.yourdomain.com/privkey.pem;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    client_max_body_size 100M;
}
```

## Traefik

```yaml
# docker-compose.yml addition
services:
  traefik:
    image: traefik:v3.0
    command:
      - "--api.insecure=true"
      - "--providers.docker=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.letsencrypt.acme.httpchallenge=true"
      - "--certificatesresolvers.letsencrypt.acme.httpchallenge.entrypoint=web"
      - "--certificatesresolvers.letsencrypt.acme.email=your@email.com"
      - "--certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - letsencrypt:/letsencrypt

  postiz:
    # ... existing postiz config ...
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.postiz.rule=Host(`postiz.yourdomain.com`)"
      - "traefik.http.routers.postiz.entrypoints=websecure"
      - "traefik.http.routers.postiz.tls.certresolver=letsencrypt"
      - "traefik.http.services.postiz.loadbalancer.server.port=5000"

volumes:
  letsencrypt:
```

## Postiz Environment Variables

After setting up reverse proxy, update Postiz config:

```env
MAIN_URL="https://postiz.yourdomain.com"
FRONTEND_URL="https://postiz.yourdomain.com"
NEXT_PUBLIC_BACKEND_URL="https://postiz.yourdomain.com/api"
```

For self-signed on custom port:
```env
MAIN_URL="https://168.231.98.115:8443"
FRONTEND_URL="https://168.231.98.115:8443"
NEXT_PUBLIC_BACKEND_URL="https://168.231.98.115:8443/api"
```

## n8n Integration with Self-Signed SSL

When n8n and Postiz are on the same server with self-signed SSL:

**Problem**: n8n cannot verify self-signed certificate

**Solutions**:

1. **Use internal HTTP URL** (recommended):
   ```
   Host: http://localhost:5000/api
   ```

2. **Disable SSL verification** (not recommended for production):
   Add to n8n environment:
   ```env
   NODE_TLS_REJECT_UNAUTHORIZED=0
   ```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 502 Bad Gateway | Ensure Postiz container is running on port 5000 |
| SSL handshake failed | Check certificate paths and permissions |
| WebSocket errors | Verify Upgrade and Connection headers |
| Large file upload fails | Increase `client_max_body_size` |
| OAuth callback fails | Ensure URLs match exactly in provider settings |
| n8n SSL error | Use internal HTTP URL instead of HTTPS |
| Browser security warning | Expected with self-signed; use proper SSL for production |
