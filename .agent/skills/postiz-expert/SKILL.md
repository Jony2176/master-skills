---
name: postiz-expert
description: Expert knowledge for installing, configuring, and using Postiz - an open-source social media management platform. Use when users ask about Postiz installation (Docker/self-hosted), configuration (environment variables, storage, email), connecting social media providers (X, LinkedIn, Instagram, Facebook, YouTube, TikTok, etc.), using the Postiz API for automation, scheduling posts, n8n workflow integration, or troubleshooting Postiz issues. Covers all 27 supported platforms, AI content generation, reverse proxy setup (Nginx/Caddy), n8n automation workflows, and best practices.
---

# Postiz Expert Skill

Postiz is an open-source social media management platform for scheduling posts, generating AI content, and managing multiple social accounts.

## Architecture Overview

Postiz runs 4 services in a single Docker container managed by PM2:
- **Frontend**: Web UI (Next.js) - port 4200 internally
- **Backend**: API & coordination (NestJS) - port 3000 internally
- **Workers**: Process scheduled posts
- **Cron**: Token refresh & scheduled tasks

External dependencies: PostgreSQL, Redis, Storage (local or Cloudflare R2)

**Container port**: 5000 (internal), typically exposed via reverse proxy on 443/8443

## Quick Installation (Docker Compose)

**Requirements**: Ubuntu 24.04+, 2GB RAM, 2 vCPUs, Docker installed.

```bash
mkdir -p /opt/postiz && cd /opt/postiz
# Create docker-compose.yml (see references/docker-compose.md)
docker compose up -d
```

**Critical environment variables**:
```env
MAIN_URL="https://postiz.yourdomain.com"
FRONTEND_URL="https://postiz.yourdomain.com"
NEXT_PUBLIC_BACKEND_URL="https://postiz.yourdomain.com/api"
JWT_SECRET="random-unique-string-minimum-32-chars"
DATABASE_URL="postgresql://user:pass@postiz-postgres:5432/postiz"
REDIS_URL="redis://postiz-redis:6379"
BACKEND_INTERNAL_URL="http://localhost:3000"
IS_GENERAL="true"
STORAGE_PROVIDER="local"
UPLOAD_DIRECTORY="/uploads"
NEXT_PUBLIC_UPLOAD_DIRECTORY="/uploads"
```

After changing variables: `docker compose down && docker compose up -d`

## Configuration Reference

### Storage Options

**Local storage** (default):
```env
STORAGE_PROVIDER="local"
UPLOAD_DIRECTORY="/uploads"
NEXT_PUBLIC_UPLOAD_DIRECTORY="/uploads"
```

**Cloudflare R2**:
```env
STORAGE_PROVIDER="cloudflare"
CLOUDFLARE_ACCOUNT_ID="your-id"
CLOUDFLARE_ACCESS_KEY="your-key"
CLOUDFLARE_SECRET_ACCESS_KEY="your-secret"
CLOUDFLARE_BUCKETNAME="postiz"
CLOUDFLARE_BUCKET_URL="https://id.r2.cloudflarestorage.com/"
```

### Email Configuration

**Resend**:
```env
EMAIL_PROVIDER="resend"
RESEND_API_KEY="re_xxxxx"
EMAIL_FROM_NAME="Postiz"
EMAIL_FROM_ADDRESS="postiz@yourdomain.com"
```

**SMTP (NodeMailer)**:
```env
EMAIL_PROVIDER="nodemailer"
EMAIL_HOST="smtp.gmail.com"
EMAIL_PORT="465"
EMAIL_SECURE="true"
EMAIL_USER="user"
EMAIL_PASS="pass"
```

### Security Settings

```env
DISABLE_REGISTRATION="true"  # Single user mode
DISABLE_IMAGE_COMPRESSION="false"
```

## Supported Platforms (27 total)

| Category | Platforms |
|----------|-----------|
| Social | X, LinkedIn, LinkedIn Page, Facebook, Instagram, Threads, Bluesky, Mastodon, Warpcast, Nostr, VK |
| Video | YouTube, TikTok |
| Community | Reddit, Lemmy, Discord, Slack, Telegram |
| Design | Pinterest, Dribbble |
| Blogging | Medium, Dev.to, Hashnode, WordPress |
| Business | Google My Business, Listmonk |

## Provider Setup - CRITICAL REDIRECT URI INFORMATION

**IMPORTANT**: Postiz uses TWO different redirect URI patterns depending on the integration type:

### Pattern 1: Social Integrations (OAuth flow from Channels page)
```
https://postiz.yourdomain.com/integrations/social/{provider}
```

Used for: LinkedIn, LinkedIn Page, Instagram, Facebook, X, YouTube, TikTok, etc.

### Pattern 2: Auth OAuth (legacy pattern)
```
https://postiz.yourdomain.com/api/auth/oauth2/{provider}
```

Used for: Generic OAuth SSO providers (Authentik, Keycloak)

**ALWAYS verify the actual redirect URI by initiating the OAuth flow and checking the browser URL.**

For detailed provider setup, see `references/providers-setup.md`.

## API Usage

**Base URL**: `https://postiz.yourdomain.com/api/public/v1`

**Self-hosted internal URL**: `http://localhost:5000/api/public/v1` or `http://postiz:5000/api/public/v1`

**Authentication**: `Authorization: <api-key>` header (no Bearer prefix)

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/is-connected` | GET | Verify API key |
| `/integrations` | GET | List connected channels |
| `/posts` | GET | List posts (with date filters) |
| `/posts` | POST | Create/schedule post |
| `/posts/{id}` | DELETE | Delete post |
| `/find-slot/{id}` | GET | Get next available slot |
| `/upload` | POST | Upload media file |
| `/upload-from-url` | POST | Upload from URL |

### Create Post Example

```json
{
  "type": "now",
  "shortLink": false,
  "tags": [],
  "posts": [
    {
      "integration": { "id": "integration-id-here" },
      "value": [
        {
          "content": "Hello from API! 🚀",
          "image": []
        }
      ],
      "settings": {
        "__type": "linkedin",
        "post_as_images_carousel": false
      }
    }
  ]
}
```

Post type options: `"now"` (immediate), `"schedule"` (scheduled), `"draft"` (save as draft)

### Platform-Specific Settings

Each platform requires `__type` in settings. See `references/api-reference.md` for complete schemas.

**Simple platforms** (only need `__type`): threads, mastodon, bluesky, telegram, nostr, vk

**Key platforms**:

```json
// LinkedIn (personal profile)
{"__type": "linkedin", "post_as_images_carousel": false}

// LinkedIn Page (company page)
{"__type": "linkedin-page", "post_as_images_carousel": false}

// X (Twitter)
{"__type": "x", "who_can_reply_post": "everyone"}

// Instagram
{"__type": "instagram", "post_type": "post"}

// YouTube
{"__type": "youtube", "title": "Video Title", "type": "public", "selfDeclaredMadeForKids": "no"}

// TikTok
{"__type": "tiktok", "privacy_level": "PUBLIC_TO_EVERYONE", "duet": true, "stitch": true, "comment": true}
```

## Reverse Proxy Setup

**Caddy** (simplest):
```caddy
postiz.yourdomain.com {
    reverse_proxy localhost:5000
}
```

**Nginx with self-signed SSL**: See `references/reverse-proxy.md` for complete configuration.

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| 502 Bad Gateway | Backend not started. Run: `docker exec postiz pm2 restart backend` |
| OAuth redirect error | Check redirect URI matches EXACTLY (see Provider Setup section) |
| Posts not publishing | Check worker logs: `docker compose logs postiz` |
| Media upload fails | Verify storage config and permissions |
| Token refresh fails | Reconnect the integration |
| API returns "Integration not found" | Verify API Key belongs to user with connected integrations |
| n8n SSL certificate error | Use internal HTTP URL: `http://IP:5000/api` |

### Backend Issues

If backend is not responding (502 errors):

```bash
# Check PM2 process status
docker exec postiz pm2 status

# Restart backend specifically
docker exec postiz pm2 restart backend

# View backend logs
docker exec postiz pm2 logs backend --lines 50

# Verify port is listening
docker exec postiz ss -tlnp | grep 3000
```

### OAuth Debugging

To find the correct redirect URI:

1. Go to Postiz → Channels → Add Channel
2. Select the provider (e.g., LinkedIn)
3. When LinkedIn authorization page appears, check the URL
4. The `redirect_uri` parameter shows the exact URI to configure

Example OAuth URL:
```
https://www.linkedin.com/oauth/v2/authorization?redirect_uri=https://postiz.yourdomain.com/integrations/social/linkedin&...
```

### API Key Issues

The API Key must belong to the user who has the integrations connected:

1. Login to Postiz web interface
2. Go to Settings → API Keys
3. Generate a new API Key
4. Use this key for API calls

Test the key:
```bash
curl -s -H "Authorization: YOUR_API_KEY" \
  https://postiz.yourdomain.com/api/public/v1/integrations
```

## Development Setup

```bash
git clone https://github.com/gitroomhq/postiz-app.git
cd postiz-app
cp .env.example .env  # Edit with your values
docker compose -f docker-compose.dev.yaml up -d  # Postgres + Redis
pnpm install
pnpm run prisma-db-push
pnpm run dev
```

Access at http://localhost:4200

## AI Features

Enable AI content generation:
```env
OPENAI_API_KEY="sk-xxxxx"
```

## n8n Integration

Postiz integrates with n8n for workflow automation using either:
1. **Community node**: `n8n-nodes-postiz` (recommended)
2. **HTTP Request nodes**: Direct API calls

### n8n Community Node Setup

Install the community node:
```bash
# Inside n8n container
npm install n8n-nodes-postiz
# Then restart n8n
```

Configure credentials in n8n:

| Field | Value |
|-------|-------|
| **Host** | `http://POSTIZ_IP:5000/api` (internal) or `https://postiz.yourdomain.com/api` |
| **API Key** | Your Postiz API key |

**IMPORTANT for self-hosted**: Use HTTP (not HTTPS) for internal communication to avoid SSL certificate issues with self-signed certificates.

### n8n Node Configuration for LinkedIn

Working configuration:
```json
{
  "integrationId": "your-integration-id",
  "settings": {
    "setting": [
      {
        "key": "__type",
        "stringValue": "post"
      }
    ]
  },
  "value": {
    "contentItem": [
      {
        "content": "Your post content here! 🚀"
      }
    ]
  }
}
```

### HTTP Request Node (Tested & Working)

For complete control, use HTTP Request nodes. This is the **production-tested configuration**:

**Node JSON (copy-paste ready):**
```json
{
  "parameters": {
    "method": "POST",
    "url": "http://YOUR_SERVER_IP:5000/api/public/v1/posts",
    "authentication": "genericCredentialType",
    "genericAuthType": "httpHeaderAuth",
    "sendBody": true,
    "specifyBody": "json",
    "jsonBody": "={{ $json.postBody }}",
    "options": {
      "allowUnauthorizedCerts": false
    }
  },
  "name": "📮 Postiz: Programar",
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.2,
  "credentials": {
    "httpHeaderAuth": {
      "id": "YOUR_CREDENTIAL_ID",
      "name": "Postiz API Key"
    }
  }
}
```

**Credential Configuration (Header Auth):**

| Field | Value |
|-------|-------|
| **Name** | `Authorization` |
| **Value** | `your-postiz-api-key` (sin "Bearer") |

**CRITICAL NOTES:**
- Use `http://` (NOT https) for internal/same-server communication
- Use IP:5000 format, not localhost if n8n is in Docker
- `jsonBody` must be `={{ $json.postBody }}` (NOT `JSON.stringify`)
- n8n auto-serializes when `specifyBody` is `json`

**Code Node to Build Post Body:**
```javascript
// Preparar body para Postiz API
const data = $('Previous_Node_Name').first().json;

const platformSettings = {
  'linkedin': { '__type': 'linkedin', 'post_as_images_carousel': false },
  'linkedin-page': { '__type': 'linkedin-page', 'post_as_images_carousel': false },
  'facebook': { '__type': 'facebook' },
  'instagram': { '__type': 'instagram', 'post_type': 'post' },
  'tiktok': { 
    '__type': 'tiktok',
    'privacy_level': 'PUBLIC_TO_EVERYONE',
    'duet': true,
    'stitch': true,
    'comment': true
  },
  'youtube': {
    '__type': 'youtube',
    'title': (data.content || '').substring(0, 100),
    'type': 'public',
    'selfDeclaredMadeForKids': 'no'
  },
  'x': { '__type': 'x', 'who_can_reply_post': 'everyone' }
};

const channelKey = data.selected_channel || 'linkedin';
const settings = platformSettings[channelKey] || { '__type': channelKey };

const postBody = {
  type: 'schedule',  // or 'now' for immediate
  date: data.scheduled_at,  // ISO format: 2025-12-15T09:00:00-03:00
  shortLink: false,
  tags: [],
  posts: [{
    integration: {
      id: data.integration_id
    },
    value: [{
      content: data.content || '',
      image: []  // Must be array, even if empty
    }],
    settings: settings
  }]
};

return { json: { postBody } };
```

**Common Errors & Solutions:**

| Error | Cause | Solution |
|-------|-------|----------|
| `image must be an array` | Wrong image format | Ensure `image: []` not `image: null` |
| `No API Key found` | Missing/wrong auth | Check credential has correct API key |
| `plain HTTP sent to HTTPS` | Protocol mismatch | Use `http://` for internal calls |
| `400 Bad Request` | Wrong body format | Use `={{ $json.postBody }}` not `JSON.stringify` |

For complete n8n workflow examples, see `references/n8n-integration.md`.

## LinkedIn-Specific Setup

### LinkedIn Personal Profile

**Required LinkedIn Products**:
- Share on LinkedIn (default tier)
- Sign In with LinkedIn using OpenID Connect

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/linkedin
```

**Environment Variables**:
```env
LINKEDIN_CLIENT_ID="your-client-id"
LINKEDIN_CLIENT_SECRET="your-client-secret"
```

### LinkedIn Company Page

**Required LinkedIn Products**:
- Share on LinkedIn
- Sign In with LinkedIn using OpenID Connect  
- **Community Management API** (requires LinkedIn approval - can take days/weeks)

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/linkedin-page
```

**Required Scopes** (granted by Community Management API):
- `r_organization_social`
- `w_organization_social`
- `rw_organization_admin`

**Note**: Without Community Management API approval, LinkedIn Page connections will fail with 403 errors.

## Additional Resources

- **Complete docker-compose.yml**: `references/docker-compose.md`
- **Full API reference**: `references/api-reference.md`
- **Provider setup guides**: `references/providers-setup.md`
- **Reverse proxy configs**: `references/reverse-proxy.md`
- **n8n workflow examples**: `references/n8n-integration.md`
- **Official docs**: https://docs.postiz.com
- **YouTube tutorials**: https://youtube.com/@postizofficial
- **Community node**: https://www.npmjs.com/package/n8n-nodes-postiz
