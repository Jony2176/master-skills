# n8n Integration Reference

## Overview

Postiz integrates with n8n for workflow automation using two methods:

1. **Community Node** (`n8n-nodes-postiz`) - Recommended for simplicity
2. **HTTP Request Nodes** - For full control and advanced use cases

## Method 1: Community Node (Recommended)

### Installation

```bash
# Inside n8n container
cd /home/node/.n8n/nodes
npm install n8n-nodes-postiz

# Restart n8n
docker restart n8n
```

Or via n8n UI: Settings → Community Nodes → Install → `n8n-nodes-postiz`

### Credential Configuration

Create a new **Postiz account** credential in n8n:

| Field | Value | Notes |
|-------|-------|-------|
| **API Key** | `your-postiz-api-key` | From Postiz Settings |
| **Host** | `http://POSTIZ_IP:5000/api` | See important notes below |

**CRITICAL HOST CONFIGURATION**:

| Scenario | Host Value |
|----------|------------|
| Same server (internal) | `http://localhost:5000/api` |
| Same Docker network | `http://postiz:5000/api` |
| Different server | `https://postiz.yourdomain.com/api` |
| Self-signed SSL (AVOID) | Use HTTP internal URL instead |

**SSL Certificate Error Fix**: If you get "self-signed certificate" errors, use the internal HTTP URL instead of HTTPS. This is common with self-hosted setups.

### Node Configuration for LinkedIn

Working configuration that publishes to LinkedIn:

```json
{
  "parameters": {
    "date": "2025-12-09T10:00:00",
    "posts": {
      "post": [
        {
          "integrationId": "your-integration-id-here",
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
                "content": "🚀 Your post content here!"
              }
            ]
          }
        }
      ]
    }
  },
  "type": "n8n-nodes-postiz.postiz",
  "credentials": {
    "postizApi": {
      "id": "credential-id",
      "name": "Postiz account"
    }
  }
}
```

### Important: Finding the Integration ID

1. In Postiz UI, connect your social account
2. Get the integration ID via API:

```bash
curl -s -H "Authorization: YOUR_API_KEY" \
  http://localhost:5000/api/public/v1/integrations
```

Response:
```json
[{
  "id": "cmixw6xwz0001pb7wh3ejei2t",  // <-- Use this ID
  "name": "Jonatan Ertel",
  "identifier": "linkedin",
  "picture": "https://...",
  "disabled": false,
  "profile": "jonatan-ertel-123456"
}]
```

**IMPORTANT**: Verify the ID character-by-character. A single wrong character causes "Integration not found" errors.

---

## Method 2: HTTP Request Nodes

For full control or when the community node doesn't meet your needs.

### Authentication Setup

1. In n8n, create a **Header Auth** credential
2. Header Name: `Authorization`
3. Header Value: `your-postiz-api-key`

### Base URLs

| Environment | URL |
|-------------|-----|
| Self-hosted (internal) | `http://localhost:5000/api/public/v1` |
| Self-hosted (external) | `https://postiz.yourdomain.com/api/public/v1` |
| Postiz Cloud | `https://api.postiz.com/public/v1` |

### Get Integrations

```
Method: GET
URL: {{ $json.postiz_api }}/integrations
Authentication: Header Auth
```

### Create Post (Immediate)

```
Method: POST
URL: {{ $json.postiz_api }}/posts
Authentication: Header Auth
Content-Type: application/json
```

**Body for LinkedIn**:
```json
{
  "type": "now",
  "shortLink": false,
  "tags": [],
  "posts": [{
    "integration": {"id": "{{ $json.integration_id }}"},
    "value": [{
      "content": "{{ $json.content }}",
      "image": []
    }],
    "settings": {
      "__type": "linkedin",
      "post_as_images_carousel": false
    }
  }]
}
```

### Create Post (Scheduled)

```json
{
  "type": "schedule",
  "date": "{{ $now.plus(1, 'days').toISO() }}",
  "shortLink": false,
  "tags": [],
  "posts": [{
    "integration": {"id": "{{ $json.integration_id }}"},
    "value": [{
      "content": "{{ $json.content }}",
      "image": []
    }],
    "settings": {
      "__type": "linkedin"
    }
  }]
}
```

### Upload Media

```
Method: POST
URL: {{ $json.postiz_api }}/upload
Content-Type: multipart/form-data
Body: file (binary data)
```

### Upload from URL

```
Method: POST
URL: {{ $json.postiz_api }}/upload-from-url
Body: {"url": "https://example.com/image.jpg"}
```

---

## Platform-Specific Settings

### LinkedIn (Personal)

```json
{
  "settings": {
    "__type": "linkedin",
    "post_as_images_carousel": false
  }
}
```

### LinkedIn Page (Company)

```json
{
  "settings": {
    "__type": "linkedin-page",
    "post_as_images_carousel": false
  }
}
```

### X (Twitter)

```json
{
  "settings": {
    "__type": "x",
    "who_can_reply_post": "everyone"
  }
}
```

Options: `everyone`, `mentioned_users`, `following`, `subscribers`

### Instagram

```json
{
  "settings": {
    "__type": "instagram",
    "post_type": "post"
  }
}
```

Options for `post_type`: `post`, `story`

### YouTube

```json
{
  "settings": {
    "__type": "youtube",
    "title": "Video Title (2-100 chars)",
    "type": "public",
    "selfDeclaredMadeForKids": "no"
  }
}
```

Options for `type`: `public`, `unlisted`, `private`

### TikTok

```json
{
  "settings": {
    "__type": "tiktok",
    "title": "Caption (max 90 chars)",
    "privacy_level": "PUBLIC_TO_EVERYONE",
    "duet": true,
    "stitch": true,
    "comment": true,
    "autoAddMusic": "no",
    "content_posting_method": "DIRECT_POST"
  }
}
```

### Facebook

```json
{
  "settings": {
    "__type": "facebook",
    "url": ""
  }
}
```

### Threads

```json
{
  "settings": {
    "__type": "threads"
  }
}
```

### Bluesky

```json
{
  "settings": {
    "__type": "bluesky"
  }
}
```

---

## Complete Workflow Examples

### Simple LinkedIn Publisher

```
[Manual Trigger] → [Set Variables] → [Postiz Node]
```

**Set Variables**:
```json
{
  "integration_id": "your-linkedin-integration-id",
  "content": "Hello from n8n! 🚀 #automation"
}
```

### Multi-Platform Publisher

```
[Trigger] → [Get Integrations] → [Split by Platform] → [Create Post per Platform]
```

### Content Pipeline

```
[AI Generate Content] → [Upload Image] → [Create Scheduled Post]
```

---

## Troubleshooting

### "Integration with id X not found"

**Causes**:
1. Wrong integration ID (typo)
2. API Key not linked to user with that integration
3. Integration was disconnected

**Solutions**:
1. Verify ID from `/integrations` endpoint
2. Regenerate API Key in Postiz after connecting integrations
3. Reconnect the social account

### "self-signed certificate" Error

**Cause**: n8n can't verify SSL certificate

**Solution**: Use internal HTTP URL:
```
http://localhost:5000/api
```

Or add to n8n environment:
```env
NODE_TLS_REJECT_UNAUTHORIZED=0
```

### "Request failed with status code 400"

**Causes**:
1. Missing required fields
2. Invalid `__type` value
3. Malformed JSON

**Solution**: Check the API reference for required fields per platform.

### "Couldn't connect with these settings"

**Causes**:
1. Wrong host URL
2. Network connectivity
3. Postiz not running

**Solutions**:
1. Verify host ends with `/api` (not `/api/public/v1`)
2. Check if Postiz is accessible from n8n container
3. Verify Postiz backend is running: `docker exec postiz pm2 status`

---

## Best Practices

1. **Use internal URLs** for self-hosted setups to avoid SSL issues
2. **Test with immediate posts** (`type: "now"`) before scheduling
3. **Store integration IDs** in n8n credentials or Set node
4. **Add error handling** with IF nodes to check responses
5. **Use Wait nodes** between multiple posts to avoid rate limits
6. **Log responses** during development for debugging

## Rate Limiting

Postiz has built-in rate limiting per platform. If posting fails due to limits:

1. Check platform-specific limits (e.g., LinkedIn: 150 posts/day)
2. Add delays between posts
3. Use scheduling instead of immediate posting
