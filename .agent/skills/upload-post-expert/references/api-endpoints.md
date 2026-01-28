# Upload-Post API Endpoints Reference

**Base URL:** `https://api.upload-post.com/api`  
**Authentication:** `Authorization: Apikey YOUR_API_KEY`

---

## Upload Endpoints

### POST /upload
Upload video to social platforms.

**Body (multipart/form-data):**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user | String | Yes | Profile username |
| platform[] | Array | Yes | Target platforms |
| video | File/URL | Yes | Video file or URL |
| title | String | Yes | Default caption |
| description | String | No | Extended text (LinkedIn/YouTube/Pinterest) |
| scheduled_date | ISO-8601 | No | Schedule time (max 365 days) |
| async_upload | Boolean | No | Background processing |
| first_comment | String | No | Auto-comment after publish |

**Platform-specific parameters:** See SKILL.md

**Response (200):**
```json
{
  "success": true,
  "results": {
    "tiktok": {"success": true, "publish_id": "123", "url": "..."},
    "instagram": {"success": false, "error": "Token expired"}
  },
  "usage": {"count": 5, "limit": 100}
}
```

**Response (202 - Scheduled):**
```json
{
  "success": true,
  "job_id": "sched_abc123",
  "scheduled_date": "2025-01-15T14:00:00Z"
}
```

---

### POST /upload_photos
Upload photos/carousel.

**Body (multipart/form-data):**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user | String | Yes | Profile username |
| platform[] | Array | Yes | Target platforms |
| photos[] | Files/URLs | Yes | Photo files or URLs |
| title | String | Yes | Default caption |

**Note:** For Instagram/Threads, videos can be included in photos[] for mixed carousels.

---

### POST /upload_text
Text-only posts with auto-threading.

**Body (JSON):**
```json
{
  "user": "profile_name",
  "platform[]": ["x", "threads", "bluesky"],
  "title": "Long text that will auto-thread...",
  "subreddit": "subredditname",
  "reddit_post_type": "self"
}
```

**Threading limits:** X: 280 chars, Threads: 500 chars, Bluesky: 300 chars

---

## Status & Management

### GET /uploadposts/status
Check async upload status.

**Query:** `?request_id=abc123`

**Response:**
```json
{
  "status": "completed",
  "results": {...},
  "created_at": "2025-01-01T12:00:00Z"
}
```
**Statuses:** pending, processing, completed, error

---

### GET /uploadposts/schedule
List scheduled posts.

**Response:**
```json
[
  {
    "job_id": "sched_123",
    "scheduled_date": "2025-01-15T14:00:00Z",
    "post_type": "video",
    "profile_username": "my_profile",
    "title": "Scheduled post",
    "preview_url": "https://..."
  }
]
```

### DELETE /uploadposts/schedule/{job_id}
Cancel scheduled post.

### PATCH /uploadposts/schedule/{job_id}
Edit scheduled post.

**Body:**
```json
{
  "scheduled_date": "2025-01-16T10:00:00Z",
  "title": "Updated title",
  "caption": "Updated caption"
}
```

---

### GET /uploadposts/history
Upload history (paginated).

**Query:** `?page=1&limit=20` (limit: 10, 20, 50, 100)

**Response:**
```json
{
  "history": [...],
  "total": 150,
  "page": 1,
  "limit": 20
}
```

---

## Platform Resources

### GET /uploadposts/facebook/pages
Get connected Facebook pages.

**Query:** `?profile=optional_profile`

**Response:**
```json
{
  "pages": [
    {"page_id": "123456", "page_name": "My Page", "profile": "my_profile"}
  ]
}
```

### GET /uploadposts/linkedin/pages
Get LinkedIn organization pages.

**Response:**
```json
{
  "pages": [
    {"id": "urn:li:organization:123", "name": "Company", "picture": "..."}
  ]
}
```

### GET /uploadposts/pinterest/boards
Get Pinterest boards.

**Response:**
```json
{
  "boards": [
    {"id": "board_123", "name": "My Board", "privacy": "public"}
  ]
}
```

---

## Analytics

### GET /analytics/{profile_username}
Get platform analytics.

**Query:** `?platforms=instagram,youtube,tiktok`

**Response:**
```json
{
  "instagram": {
    "followers": 1500,
    "impressions": 25000,
    "reach": 12000,
    "profileViews": 500
  }
}
```

---

## FFmpeg Processing

### POST /ffmpeg
Submit FFmpeg job.

**Body (multipart/form-data):**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| file | File | Yes | Input media |
| full_command | String | Yes | FFmpeg command with {input}/{output} |
| output_extension | String | Yes | Output format (mp4, wav, etc.) |

**Multi-input:** Use {input0}, {input1}, etc.

**Response (202):**
```json
{"job_id": "ffmpeg_abc123"}
```

### GET /ffmpeg/{job_id}
Check FFmpeg job status.

**Statuses:** PENDING, PROCESSING, FINISHED, ERROR

### GET /ffmpeg/{job_id}/download
Download processed file (when FINISHED).

---

## User Profiles (White-Label)

### POST /uploadposts/users
Create user profile.

**Body:**
```json
{"username": "unique_user_id"}
```

### GET /uploadposts/users
List user profiles.

### DELETE /uploadposts/users
Delete user profile.

**Query:** `?username=user_id`

### POST /uploadposts/users/generate-jwt
Generate connect URL.

**Body:**
```json
{
  "username": "user_id",
  "redirect_url": "https://yourapp.com/callback",
  "logo_image": "https://yourapp.com/logo.png",
  "platforms": ["instagram", "tiktok"],
  "show_calendar": true
}
```

**Response:**
```json
{
  "access_url": "https://app.upload-post.com/connect?token=...",
  "expires_in": 172800
}
```

### POST /uploadposts/users/validate-jwt
Validate JWT token.

---

## Webhooks

### POST /uploadposts/users/notifications
Configure webhook notifications.

**Body:**
```json
{
  "webhook_url": "https://yourserver.com/webhook",
  "enabled": true
}
```

**Webhook Payload:**
```json
{
  "event": "upload_completed",
  "user_email": "user@example.com",
  "profile_username": "my_profile",
  "platform": "instagram",
  "media_type": "video",
  "title": "Post title",
  "result": {
    "success": true,
    "url": "https://instagram.com/p/...",
    "publish_id": "123456"
  },
  "created_at": "2025-01-01T12:00:00Z"
}
```

---

## Error Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 202 | Accepted (scheduled/async) |
| 400 | Bad request |
| 401 | Invalid API key |
| 404 | Not found |
| 429 | Rate limit exceeded |
| 500 | Server error |

---

## Rate Limits

**Monthly uploads by plan:** Free: 10, Basic+: varies

**Daily platform caps (per connected account):**
- Instagram/X/Threads/Bluesky: 50
- TikTok: 15
- YouTube: 10
- Pinterest: 20
- Facebook: 25
- LinkedIn: 150
- Reddit: 40

**FFmpeg minutes/month:** Free: 30, Basic: 300, Pro: 1000, Advanced: 3000, Business: 10000
