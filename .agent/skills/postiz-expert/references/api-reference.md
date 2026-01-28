# API Reference

## Base URLs

| Environment | URL |
|-------------|-----|
| Postiz Cloud | `https://api.postiz.com/public/v1` |
| Self-hosted (external) | `https://postiz.yourdomain.com/api/public/v1` |
| Self-hosted (internal) | `http://localhost:5000/api/public/v1` |
| n8n Community Node Host | `http://localhost:5000/api` (without `/public/v1`) |

**Authentication**: `Authorization: <api-key>` header (no Bearer prefix)

## Endpoints

### Check Connection
```bash
curl -X GET https://api.postiz.com/public/v1/is-connected \
  -H "Authorization: <api-key>"
```
Response: `{"connected": true}`

### List Integrations
```bash
curl -X GET https://api.postiz.com/public/v1/integrations \
  -H "Authorization: <api-key>"
```
Response:
```json
[
  {
    "id": "cmixw6xwz0001pb7wh3ejei2t",
    "name": "Jonatan Ertel",
    "identifier": "linkedin",
    "picture": "https://uploads.postiz.com/avatar.jpg",
    "disabled": false,
    "profile": "jonatan-ertel-1283731a8"
  }
]
```

**IMPORTANT**: The `id` field is your integration ID. Copy it exactly - a single character difference causes "Integration not found" errors.

### Find Available Slot
```bash
curl -X GET https://api.postiz.com/public/v1/find-slot/{integration-id} \
  -H "Authorization: <api-key>"
```
Response: `{"date": "2025-01-15T10:00:00.000Z"}`

### List Posts
```bash
curl -X GET "https://api.postiz.com/public/v1/posts?from=2024-01-01&to=2024-12-31" \
  -H "Authorization: <api-key>"
```

### Create Post
```bash
curl -X POST https://api.postiz.com/public/v1/posts \
  -H "Authorization: <api-key>" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### Delete Post
```bash
curl -X DELETE https://api.postiz.com/public/v1/posts/{post-id} \
  -H "Authorization: <api-key>"
```

### Upload File
```bash
curl -X POST https://api.postiz.com/public/v1/upload \
  -H "Authorization: <api-key>" \
  -F "file=@image.png"
```
Response:
```json
{
  "id": "e639003b-f727-4a1e-87bd-74a2c48ae41e",
  "name": "image.png",
  "path": "https://uploads.postiz.com/image.png"
}
```

### Upload from URL
```bash
curl -X POST https://api.postiz.com/public/v1/upload-from-url \
  -H "Authorization: <api-key>" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/image.png"}'
```

## Post Request Schema

```json
{
  "type": "schedule",
  "date": "2024-12-14T10:00:00.000Z",
  "shortLink": false,
  "tags": [],
  "posts": [
    {
      "integration": { "id": "integration-id" },
      "value": [
        {
          "content": "Post text content",
          "image": [
            { "id": "file-id", "path": "https://uploads.postiz.com/file.jpg" }
          ]
        }
      ],
      "settings": { "__type": "platform-type", ...platform-specific }
    }
  ]
}
```

| Field | Values |
|-------|--------|
| `type` | `now`, `schedule`, `draft` |
| `date` | ISO 8601 datetime (required for `schedule`) |
| `shortLink` | Enable short link generation |

## Platform Settings Schemas

### X (Twitter)
```json
{
  "__type": "x",
  "who_can_reply_post": "everyone|mentioned_users|following|subscribers",
  "community": ""
}
```

### LinkedIn (Personal Profile)
```json
{
  "__type": "linkedin",
  "post_as_images_carousel": false
}
```

### LinkedIn Page (Company)
```json
{
  "__type": "linkedin-page",
  "post_as_images_carousel": false
}
```

**Note**: LinkedIn Page requires Community Management API approval from LinkedIn.

### Facebook
```json
{
  "__type": "facebook",
  "url": "https://optional-link.com"
}
```

### Instagram / Instagram Standalone
```json
{
  "__type": "instagram",
  "post_type": "post|story",
  "collaborators": [{"label": "username"}]
}
```
Use `"instagram-standalone"` for non-FB-linked accounts.

### Threads
```json
{"__type": "threads"}
```

### YouTube
```json
{
  "__type": "youtube",
  "title": "Video Title (2-100 chars)",
  "type": "public|unlisted|private",
  "selfDeclaredMadeForKids": "yes|no",
  "thumbnail": {"id": "id", "path": "url"},
  "tags": [{"value": "tag", "label": "tag"}]
}
```

### TikTok
```json
{
  "__type": "tiktok",
  "title": "max 90 chars",
  "privacy_level": "PUBLIC_TO_EVERYONE|MUTUAL_FOLLOW_FRIENDS|FOLLOWER_OF_CREATOR|SELF_ONLY",
  "duet": true,
  "stitch": true,
  "comment": true,
  "autoAddMusic": "yes|no",
  "brand_content_toggle": false,
  "brand_organic_toggle": false,
  "video_made_with_ai": false,
  "content_posting_method": "DIRECT_POST|UPLOAD"
}
```

### Reddit
```json
{
  "__type": "reddit",
  "subreddit": [{"value": "subreddit_name", "label": "r/subreddit_name"}]
}
```

### Pinterest
```json
{
  "__type": "pinterest",
  "board": {"value": "board-id", "label": "Board Name"}
}
```

### Discord
```json
{
  "__type": "discord",
  "channel": {"value": "channel-id", "label": "#channel-name"}
}
```

### Slack
```json
{
  "__type": "slack",
  "channel": {"value": "channel-id", "label": "#channel-name"}
}
```

### Medium
```json
{
  "__type": "medium",
  "title": "Article Title",
  "subtitle": "Subtitle"
}
```

### Dev.to
```json
{
  "__type": "devto",
  "title": "Article Title"
}
```

### Hashnode
```json
{
  "__type": "hashnode",
  "title": "Article Title",
  "tags": [{"value": "tag"}]
}
```

### WordPress
```json
{
  "__type": "wordpress",
  "title": "Post Title",
  "type": "post|page"
}
```

### Google My Business
```json
{
  "__type": "gmb",
  "topicType": "STANDARD|EVENT|OFFER",
  "callToActionType": "NONE|BOOK|ORDER|SHOP|LEARN_MORE|SIGN_UP|GET_OFFER|CALL",
  "callToActionUrl": "https://...",
  "eventTitle": "Event Name",
  "eventStartDate": "2024-12-14",
  "eventEndDate": "2024-12-15",
  "eventStartTime": "09:00",
  "eventEndTime": "17:00",
  "offerCouponCode": "CODE",
  "offerRedeemUrl": "https://...",
  "offerTerms": "Terms..."
}
```

### Dribbble
```json
{
  "__type": "dribbble",
  "title": "Shot Title"
}
```

### Mastodon / Bluesky / Nostr / VK / Telegram
```json
{"__type": "mastodon"}
{"__type": "bluesky"}
{"__type": "nostr"}
{"__type": "vk"}
{"__type": "telegram"}
```

### Warpcast (Farcaster)
```json
{
  "__type": "warpcast",
  "subreddit": [{"value": "channel-name"}]
}
```

### Listmonk (Newsletter)
```json
{
  "__type": "listmonk",
  "subject": "Email Subject",
  "preview": "Preview text",
  "list": {"value": "list-id", "label": "List Name"}
}
```

## Complete Working Examples

### LinkedIn Immediate Post (Tested & Working)

```bash
curl -s -k -X POST \
  -H "Authorization: e35e610bbb160401cd4aa7fbed45ce658840997425cd202b7e8ebde880f0b77c" \
  -H "Content-Type: application/json" \
  https://168.231.98.115:8443/api/public/v1/posts \
  -d '{
    "type": "now",
    "shortLink": false,
    "tags": [],
    "posts": [{
      "integration": {"id": "cmixw6xwz0001pb7wh3ejei2t"},
      "value": [{"content": "🚀 Test desde NEXUM Labs - Automatización funcionando! #Marketing #LegalTech", "image": []}],
      "settings": {"__type": "linkedin", "post_as_images_carousel": false}
    }]
  }'
```

### Multi-Platform Post
```json
{
  "type": "schedule",
  "date": "2024-12-14T10:00:00.000Z",
  "shortLink": false,
  "tags": [],
  "posts": [
    {
      "integration": {"id": "x-integration-id"},
      "value": [{"content": "Check out our update! 🚀", "image": []}],
      "settings": {"__type": "x", "who_can_reply_post": "everyone"}
    },
    {
      "integration": {"id": "linkedin-integration-id"},
      "value": [{"content": "Excited to share our latest update! #innovation", "image": []}],
      "settings": {"__type": "linkedin"}
    }
  ]
}
```

### Post with Image
```json
{
  "type": "now",
  "posts": [
    {
      "integration": {"id": "instagram-integration-id"},
      "value": [{
        "content": "Beautiful sunset! 🌅 #photography",
        "image": [{"id": "img-id", "path": "https://uploads.postiz.com/sunset.jpg"}]
      }],
      "settings": {"__type": "instagram", "post_type": "post"}
    }
  ]
}
```

### YouTube Video Upload
```json
{
  "type": "schedule",
  "date": "2024-12-14T10:00:00.000Z",
  "posts": [
    {
      "integration": {"id": "youtube-integration-id"},
      "value": [{
        "content": "Full video description with timestamps...",
        "image": [{"id": "video-id", "path": "https://uploads.postiz.com/video.mp4"}]
      }],
      "settings": {
        "__type": "youtube",
        "title": "My Tutorial Video",
        "type": "public",
        "selfDeclaredMadeForKids": "no",
        "tags": [{"value": "tutorial", "label": "tutorial"}]
      }
    }
  ]
}
```

## API Troubleshooting

### "Integration with id X not found" (400)

**Causes**:
1. Typo in integration ID
2. API Key not linked to user who owns the integration
3. Integration was disconnected

**Solutions**:
1. Get the exact ID from `/integrations` endpoint
2. Regenerate API Key in Postiz Settings after connecting integrations
3. Reconnect the social account

### "Unauthorized" (401)

**Causes**:
1. Invalid API Key
2. Missing Authorization header

**Solutions**:
1. Verify API Key in Postiz Settings
2. Ensure header is `Authorization: <key>` (no Bearer prefix)

### "Bad Request" (400)

**Causes**:
1. Invalid JSON format
2. Missing required fields
3. Invalid `__type` value

**Solutions**:
1. Validate JSON syntax
2. Include all required fields (`integration`, `value`, `settings`)
3. Use correct `__type` for the platform

### Self-Signed Certificate Issues

When using curl with self-signed SSL:
```bash
curl -k ...  # -k ignores certificate verification
```

### Testing API Connection

```bash
# Step 1: Verify API Key
curl -s -H "Authorization: YOUR_API_KEY" \
  http://localhost:5000/api/public/v1/is-connected

# Step 2: List integrations
curl -s -H "Authorization: YOUR_API_KEY" \
  http://localhost:5000/api/public/v1/integrations

# Step 3: Test post (use integration ID from step 2)
curl -s -X POST \
  -H "Authorization: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  http://localhost:5000/api/public/v1/posts \
  -d '{"type":"now","posts":[{"integration":{"id":"YOUR_INTEGRATION_ID"},"value":[{"content":"Test!","image":[]}],"settings":{"__type":"linkedin"}}]}'
```
