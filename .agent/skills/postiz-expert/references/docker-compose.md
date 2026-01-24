# Docker Compose Reference

## Complete docker-compose.yml

```yaml
services:
  postiz:
    image: ghcr.io/gitroomhq/postiz-app:latest
    container_name: postiz
    restart: always
    environment:
      # === Required Settings
      MAIN_URL: "https://postiz.your-server.com"
      FRONTEND_URL: "https://postiz.your-server.com"
      NEXT_PUBLIC_BACKEND_URL: "https://postiz.your-server.com/api"
      JWT_SECRET: "random-unique-string-minimum-32-characters"
      DATABASE_URL: "postgresql://postiz-user:postiz-password@postiz-postgres:5432/postiz-db-local"
      REDIS_URL: "redis://postiz-redis:6379"
      BACKEND_INTERNAL_URL: "http://localhost:3000"
      IS_GENERAL: "true"
      DISABLE_REGISTRATION: "false"

      # === Storage Settings
      STORAGE_PROVIDER: "local"
      UPLOAD_DIRECTORY: "/uploads"
      NEXT_PUBLIC_UPLOAD_DIRECTORY: "/uploads"

      # === Cloudflare R2 (if not using local)
      # CLOUDFLARE_ACCOUNT_ID: "your-account-id"
      # CLOUDFLARE_ACCESS_KEY: "your-access-key"
      # CLOUDFLARE_SECRET_ACCESS_KEY: "your-secret-access-key"
      # CLOUDFLARE_BUCKETNAME: "your-bucket-name"
      # CLOUDFLARE_BUCKET_URL: "https://your-bucket-url.r2.cloudflarestorage.com/"
      # CLOUDFLARE_REGION: "auto"

      # === Social Media API Keys
      X_API_KEY: ""
      X_API_SECRET: ""
      LINKEDIN_CLIENT_ID: ""
      LINKEDIN_CLIENT_SECRET: ""
      REDDIT_CLIENT_ID: ""
      REDDIT_CLIENT_SECRET: ""
      GITHUB_CLIENT_ID: ""
      GITHUB_CLIENT_SECRET: ""
      THREADS_APP_ID: ""
      THREADS_APP_SECRET: ""
      FACEBOOK_APP_ID: ""
      FACEBOOK_APP_SECRET: ""
      YOUTUBE_CLIENT_ID: ""
      YOUTUBE_CLIENT_SECRET: ""
      TIKTOK_CLIENT_ID: ""
      TIKTOK_CLIENT_SECRET: ""
      PINTEREST_CLIENT_ID: ""
      PINTEREST_CLIENT_SECRET: ""
      DRIBBBLE_CLIENT_ID: ""
      DRIBBBLE_CLIENT_SECRET: ""
      DISCORD_CLIENT_ID: ""
      DISCORD_CLIENT_SECRET: ""
      DISCORD_BOT_TOKEN_ID: ""
      SLACK_ID: ""
      SLACK_SECRET: ""
      SLACK_SIGNING_SECRET: ""
      MASTODON_URL: "https://mastodon.social"
      MASTODON_CLIENT_ID: ""
      MASTODON_CLIENT_SECRET: ""
      INSTAGRAM_APP_ID: ""
      INSTAGRAM_APP_SECRET: ""

      # === Generic OAuth (Authentik, etc.)
      POSTIZ_GENERIC_OAUTH: "false"
      # POSTIZ_OAUTH_URL: "https://auth.example.com"
      # POSTIZ_OAUTH_AUTH_URL: "https://auth.example.com/application/o/authorize"
      # POSTIZ_OAUTH_TOKEN_URL: "https://auth.example.com/application/o/token"
      # POSTIZ_OAUTH_USERINFO_URL: "https://auth.example.com/application/o/userinfo"
      # POSTIZ_OAUTH_CLIENT_ID: ""
      # POSTIZ_OAUTH_CLIENT_SECRET: ""

      # === AI
      OPENAI_API_KEY: ""

      # === Misc
      API_LIMIT: 30

      # === Stripe (optional)
      # FEE_AMOUNT: 0.05
      # STRIPE_PUBLISHABLE_KEY: ""
      # STRIPE_SECRET_KEY: ""
      # STRIPE_SIGNING_KEY: ""

      # === Short Links (optional)
      # DUB_TOKEN: ""
      # SHORT_IO_SECRET_KEY: ""
      # KUTT_API_KEY: ""

      NX_ADD_PLUGINS: false

    volumes:
      - postiz-config:/config/
      - postiz-uploads:/uploads/
    ports:
      - 5000:5000
    networks:
      - postiz-network
    depends_on:
      postiz-postgres:
        condition: service_healthy
      postiz-redis:
        condition: service_healthy

  postiz-postgres:
    image: postgres:17-alpine
    container_name: postiz-postgres
    restart: always
    environment:
      POSTGRES_PASSWORD: postiz-password
      POSTGRES_USER: postiz-user
      POSTGRES_DB: postiz-db-local
    volumes:
      - postgres-volume:/var/lib/postgresql/data
    networks:
      - postiz-network
    healthcheck:
      test: pg_isready -U postiz-user -d postiz-db-local
      interval: 10s
      timeout: 3s
      retries: 3

  postiz-redis:
    image: redis:7.2
    container_name: postiz-redis
    restart: always
    healthcheck:
      test: redis-cli ping
      interval: 10s
      timeout: 3s
      retries: 3
    volumes:
      - postiz-redis-data:/data
    networks:
      - postiz-network

volumes:
  postgres-volume:
  postiz-redis-data:
  postiz-config:
  postiz-uploads:

networks:
  postiz-network:
```

## Usage

```bash
# Start services
docker compose up -d

# View logs
docker compose logs -f postiz

# Stop services
docker compose down

# Restart after config changes
docker compose down && docker compose up -d

# Update to latest version
docker compose pull && docker compose up -d
```

## Internal Services and PM2

Postiz runs multiple services inside a single container using PM2:

| Service | Internal Port | Description |
|---------|--------------|-------------|
| frontend | 4200 | Next.js web UI |
| backend | 3000 | NestJS API |
| workers | - | Job processors |
| cron | - | Scheduled tasks |

### PM2 Management Commands

```bash
# Check PM2 status
docker exec postiz pm2 status

# Restart specific service
docker exec postiz pm2 restart backend
docker exec postiz pm2 restart frontend
docker exec postiz pm2 restart workers
docker exec postiz pm2 restart cron

# Restart all services
docker exec postiz pm2 restart all

# View logs for specific service
docker exec postiz pm2 logs backend --lines 50
docker exec postiz pm2 logs frontend --lines 50

# View all logs
docker exec postiz pm2 logs --lines 100
```

## Troubleshooting

### 502 Bad Gateway

**Cause**: Backend service not running inside container

**Solution**:
```bash
# Check PM2 status
docker exec postiz pm2 status

# Restart backend
docker exec postiz pm2 restart backend

# Verify backend is listening
docker exec postiz ss -tlnp | grep 3000
```

### Container Healthy but Not Responding

**Cause**: Internal services crashed after startup

**Solution**:
```bash
# Full service restart
docker exec postiz pm2 restart all

# Or restart container
docker restart postiz
```

### Database Connection Issues

**Cause**: PostgreSQL not ready or credentials wrong

**Solution**:
```bash
# Check PostgreSQL
docker exec postiz-postgres pg_isready -U postiz-user

# View PostgreSQL logs
docker logs postiz-postgres

# Test connection from Postiz container
docker exec postiz psql postgresql://postiz-user:postiz-password@postiz-postgres:5432/postiz-db-local -c "SELECT 1"
```

### Redis Connection Issues

```bash
# Check Redis
docker exec postiz-redis redis-cli ping

# View Redis logs
docker logs postiz-redis
```

### OAuth Redirect Issues

After changing `MAIN_URL` or `FRONTEND_URL`:

1. Update all redirect URIs in social provider developer portals
2. Restart Postiz: `docker compose down && docker compose up -d`
3. Reconnect social accounts

## Environment Variable Options

### Configuration Methods

1. **Inline in docker-compose.yml** (shown above)
2. **postiz.env file** mounted at `/config/postiz.env`
3. **.env file** next to docker-compose.yml

### Required Variables

| Variable | Description |
|----------|-------------|
| `MAIN_URL` | Public URL of your Postiz instance |
| `FRONTEND_URL` | Same as MAIN_URL |
| `NEXT_PUBLIC_BACKEND_URL` | MAIN_URL + `/api` |
| `JWT_SECRET` | Random string (32+ chars) for JWT signing |
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `BACKEND_INTERNAL_URL` | Internal backend URL (usually `http://localhost:3000`) |
| `IS_GENERAL` | Set to `"true"` |

### Storage Variables

| Variable | Description |
|----------|-------------|
| `STORAGE_PROVIDER` | `local` or `cloudflare` |
| `UPLOAD_DIRECTORY` | Local path for uploads (when using local) |
| `CLOUDFLARE_*` | R2 credentials (when using cloudflare) |

### Optional Features

| Variable | Description |
|----------|-------------|
| `DISABLE_REGISTRATION` | `"true"` for single-user mode |
| `DISABLE_IMAGE_COMPRESSION` | `"true"` to disable compression |
| `OPENAI_API_KEY` | Enable AI content generation |
| `API_LIMIT` | Rate limit for API calls (default: 30) |

## With Reverse Proxy (Nginx)

For production with Nginx reverse proxy:

```yaml
services:
  postiz:
    # ... same as above ...
    ports:
      - 127.0.0.1:5000:5000  # Only listen on localhost
```

Then configure Nginx to proxy to localhost:5000.
