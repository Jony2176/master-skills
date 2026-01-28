---
name: upload-post-expert
description: Expert guide for integrating Upload-Post API into automation workflows. Upload-Post is a unified social media publishing API supporting TikTok, Instagram, YouTube, LinkedIn, Facebook, X (Twitter), Threads, Pinterest, Reddit, and Bluesky. Use this skill when building social media automation, scheduling posts, uploading videos/photos/text to multiple platforms, creating n8n workflows for social publishing, Python scripts for content distribution, white-label social media integrations, or any task involving programmatic social media content management.
---

# Upload-Post Expert

Expert-level guidance for Upload-Post API integration in n8n workflows and Python applications.

## Quick Reference

**Base URL:** `https://api.upload-post.com/api`  
**Auth Header:** `Authorization: Apikey YOUR_API_KEY`  
**Dashboard:** https://upload-post.com

## Core Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/upload` | POST | Upload video |
| `/upload_photos` | POST | Upload photos |
| `/upload_text` | POST | Text-only posts |
| `/uploadposts/status` | GET | Check async upload status |
| `/uploadposts/schedule` | GET/DELETE/PATCH | Manage scheduled posts |
| `/uploadposts/history` | GET | Upload history |
| `/analytics/{profile}` | GET | Platform analytics |
| `/ffmpeg` | POST | Process media with FFmpeg |

## Supported Platforms

`tiktok`, `instagram`, `youtube`, `linkedin`, `facebook`, `x`, `threads`, `pinterest`, `reddit`, `bluesky`

## Essential Parameters (All Upload Endpoints)

```
user           (required) - Profile username
platform[]     (required) - Array of platforms
title          (required) - Post caption/title  
description    (optional) - Extended text for LinkedIn/YouTube/Pinterest
scheduled_date (optional) - ISO-8601 date for scheduling (max 365 days)
async_upload   (optional) - true for background processing
first_comment  (optional) - Auto-post first comment after publish
```

## Platform-Specific Titles

Override default title per platform: `instagram_title`, `tiktok_title`, `youtube_title`, `linkedin_title`, `facebook_title`, `x_title`, `threads_title`, `pinterest_title`, `bluesky_title`

## Python SDK (Recommended)

Install the official SDK:
```bash
pip install upload-post
```

### Basic Usage

```python
from upload_post import UploadPostClient

client = UploadPostClient(api_key="YOUR_API_KEY")

response = client.upload_video(
    video_path="/path/to/video.mp4",
    title="My Awesome Video",
    user="your_profile_user",
    platforms=["tiktok", "instagram"]
)
```

### SDK Methods

```python
# Upload video
client.upload_video(video_path, title, user, platforms, **kwargs)

# Upload photos
client.upload_photos(photo_paths, title, user, platforms, **kwargs)

# Upload text
client.upload_text(title, user, platforms, **kwargs)
```

## Video Upload (/api/upload)

### Using SDK (Recommended)

```python
from upload_post import UploadPostClient

client = UploadPostClient(api_key="YOUR_KEY")

response = client.upload_video(
    video_path="/path/to/video.mp4",
    title="Check this out! #viral",
    user="my_profile",
    platforms=["tiktok", "instagram"]
)
```

### Using Requests (Alternative)

```python
import requests

response = requests.post(
    "https://api.upload-post.com/api/upload",
    headers={"Authorization": "Apikey YOUR_KEY"},
    data={
        "user": "my_profile",
        "platform[]": ["tiktok", "instagram"],
        "title": "Check this out! #viral"
    },
    files={"video": open("video.mp4", "rb")}
)
```

**Video URL support:** Pass URL string instead of file: `"video": "https://example.com/video.mp4"`

### Platform-Specific Video Parameters

**TikTok:**
- `privacy_level`: PUBLIC_TO_EVERYONE | MUTUAL_FOLLOW_FRIENDS | FOLLOWER_OF_CREATOR | SELF_ONLY
- `disable_duet`, `disable_comment`, `disable_stitch`: Boolean
- `post_mode`: DIRECT_POST | MEDIA_UPLOAD (draft)
- `is_aigc`: true for AI-generated content

**Instagram:**
- `media_type`: REELS | STORIES
- `share_to_feed`: Boolean
- `collaborators`: Comma-separated usernames
- `cover_url`: Custom cover image URL

**YouTube:**
- `privacyStatus`: public | unlisted | private
- `tags`: Array of tags
- `categoryId`: YouTube category ID (default "22")
- `madeForKids`: Boolean
- `thumbnail`: File or `thumbnail_url` for custom thumbnail

**Facebook:**
- `facebook_page_id`: Required (get from `/uploadposts/facebook/pages`)
- `facebook_media_type`: REELS | STORIES

**LinkedIn:**
- `visibility`: PUBLIC | CONNECTIONS | LOGGED_IN
- `target_linkedin_page_id`: For organization pages (get from `/uploadposts/linkedin/pages`)

## Photo Upload (/api/upload_photos)

```python
response = requests.post(
    "https://api.upload-post.com/api/upload_photos",
    headers={"Authorization": "Apikey YOUR_KEY"},
    data={
        "user": "my_profile",
        "platform[]": ["instagram", "threads"],
        "title": "Photo carousel! 📸"
    },
    files=[
        ("photos[]", open("photo1.jpg", "rb")),
        ("photos[]", open("photo2.jpg", "rb"))
    ]
)
```

**Mixed carousels (Instagram/Threads only):** Include videos in photos[] array.

## Text-Only Posts (/api/upload_text)

```python
response = requests.post(
    "https://api.upload-post.com/api/upload_text",
    headers={"Authorization": "Apikey YOUR_KEY"},
    json={
        "user": "my_profile",
        "platform[]": ["x", "threads", "bluesky"],
        "title": "Long text automatically creates threads when exceeding character limits!"
    }
)
```

**Auto-threading:** X (280 chars), Threads (500 chars), Bluesky (300 chars) - API automatically splits long text.

**Reddit-specific:** Requires `subreddit` and `reddit_post_type` (link | self | image | video | gallery)

## Async Upload & Status Polling

```python
# Start async upload
response = requests.post(
    "https://api.upload-post.com/api/upload",
    data={"async_upload": "true", ...}
)
request_id = response.json()["request_id"]

# Poll status
import time
while True:
    status = requests.get(
        f"https://api.upload-post.com/api/uploadposts/status?request_id={request_id}",
        headers={"Authorization": "Apikey YOUR_KEY"}
    ).json()
    
    if status["status"] in ["completed", "error"]:
        break
    time.sleep(5)
```

**Statuses:** `pending` → `processing` → `completed` | `error`

## Scheduling Posts

```python
# Schedule for future
response = requests.post(
    "https://api.upload-post.com/api/upload",
    data={
        "scheduled_date": "2025-01-15T14:00:00Z",
        ...
    }
)
job_id = response.json()["job_id"]  # 202 Accepted

# List scheduled
scheduled = requests.get(
    "https://api.upload-post.com/api/uploadposts/schedule",
    headers={"Authorization": "Apikey YOUR_KEY"}
).json()

# Cancel
requests.delete(
    f"https://api.upload-post.com/api/uploadposts/schedule/{job_id}",
    headers={"Authorization": "Apikey YOUR_KEY"}
)

# Edit
requests.patch(
    f"https://api.upload-post.com/api/uploadposts/schedule/{job_id}",
    headers={"Authorization": "Apikey YOUR_KEY"},
    json={"scheduled_date": "2025-01-16T10:00:00Z", "title": "Updated title"}
)
```

## FFmpeg Media Processing

```python
# Process video before upload
response = requests.post(
    "https://api.upload-post.com/api/ffmpeg",
    headers={"Authorization": "Apikey YOUR_KEY"},
    data={
        "full_command": "ffmpeg -y -i {input} -c:v libx264 -crf 23 {output}",
        "output_extension": "mp4"
    },
    files={"file": open("input.mov", "rb")}
)
job_id = response.json()["job_id"]

# Poll until FINISHED
status = requests.get(
    f"https://api.upload-post.com/api/ffmpeg/{job_id}",
    headers={"Authorization": "Apikey YOUR_KEY"}
).json()

# Download result
if status["status"] == "FINISHED":
    result = requests.get(
        f"https://api.upload-post.com/api/ffmpeg/{job_id}/download",
        headers={"Authorization": "Apikey YOUR_KEY"}
    )
```

**Multiple inputs:** Use `{input0}`, `{input1}`, etc. for concatenation.

## n8n Integration

See `references/n8n-patterns.md` for complete workflow patterns.

### Basic HTTP Request Node Config

```json
{
  "method": "POST",
  "url": "https://api.upload-post.com/api/upload",
  "authentication": "genericCredentialType",
  "genericAuthType": "httpHeaderAuth",
  "sendBody": true,
  "contentType": "multipart-form-data",
  "bodyParameters": {
    "parameters": [
      {"name": "user", "value": "={{ $json.profile }}"},
      {"name": "platform[]", "value": "tiktok"},
      {"name": "platform[]", "value": "instagram"},
      {"name": "title", "value": "={{ $json.caption }}"}
    ]
  }
}
```

### Using Video URLs (No Binary)

```json
{
  "bodyParameters": {
    "parameters": [
      {"name": "video", "value": "={{ $json.videoUrl }}"}
    ]
  }
}
```

## White-Label Integration (User Profiles)

```python
# 1. Create user profile
profile = requests.post(
    "https://api.upload-post.com/api/uploadposts/users",
    headers={"Authorization": "Apikey YOUR_KEY"},
    json={"username": "user_12345"}
).json()

# 2. Generate connect URL
jwt_response = requests.post(
    "https://api.upload-post.com/api/uploadposts/users/generate-jwt",
    headers={"Authorization": "Apikey YOUR_KEY"},
    json={
        "username": "user_12345",
        "redirect_url": "https://yourapp.com/callback",
        "logo_image": "https://yourapp.com/logo.png",
        "platforms": ["instagram", "tiktok", "youtube"]
    }
).json()

# 3. Redirect user to: jwt_response["access_url"]
# User connects their social accounts, then returns to redirect_url
```

## Webhooks

Configure at `/api/uploadposts/users/notifications`:

```python
requests.post(
    "https://api.upload-post.com/api/uploadposts/users/notifications",
    headers={"Authorization": "Apikey YOUR_KEY"},
    json={
        "webhook_url": "https://yourserver.com/webhook",
        "enabled": True
    }
)
```

**Payload:** `event`, `platform`, `media_type`, `result.success`, `result.url`, `result.error`

## Rate Limits & Quotas

| Plan | Uploads/Month | FFmpeg Minutes |
|------|---------------|----------------|
| Free | 10 | 30 |
| Basic | - | 300 |
| Professional | - | 1000 |
| Advanced | - | 3000 |
| Business | - | 10000 |

**Daily Platform Caps (per connected account):**
- Instagram/X/Threads/Bluesky: 50
- TikTok: 15
- YouTube: 10
- Pinterest: 20
- Facebook: 25
- LinkedIn: 150
- Reddit: 40

## Error Handling

```python
response = requests.post(...)
data = response.json()

if response.status_code == 200:
    # Check per-platform results
    for platform, result in data.get("results", {}).items():
        if result.get("success"):
            print(f"{platform}: {result.get('url')}")
        else:
            print(f"{platform} failed: {result.get('error')}")
elif response.status_code == 429:
    print("Rate limit:", data.get("message"))
elif response.status_code == 401:
    print("Auth failed:", data.get("message"))
```

## Common HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success (check per-platform results) |
| 202 | Scheduled job accepted |
| 400 | Bad request (missing params, invalid platform) |
| 401 | Invalid/expired API key |
| 404 | User/resource not found |
| 429 | Rate limit exceeded |
| 500 | Server error |

## Video Format Quick Reference

See `references/media-requirements.md` for full specifications.

**Universal safe settings:**
```bash
ffmpeg -i input.mov -c:v libx264 -preset medium -profile:v high -level 4.0 \
  -pix_fmt yuv420p -b:v 5000k -c:a aac -b:a 192k -movflags +faststart output.mp4
```

## Self-Hosted Python Service

See `scripts/upload_post_service.py` for a complete Flask-based wrapper service with queue management, retry logic, and webhook support.

## NEXUM Labs Configuration

**API Key (NEXUM Labs account):**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo
```

**Account:** ertel.solucionesdigitales@gmail.com

### n8n HTTP Request Node - Configuración de Referencia (NEXUM)

Configuración exacta del nodo HTTP Request para n8n con la API key de NEXUM Labs:

```json
{
  "parameters": {
    "method": "POST",
    "url": "https://api.upload-post.com/api/upload",
    "sendHeaders": true,
    "headerParameters": {
      "parameters": [
        {
          "name": "Authorization",
          "value": "Apikey eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo"
        }
      ]
    },
    "sendBody": true,
    "contentType": "multipart-form-data",
    "bodyParameters": {
      "parameters": [
        {
          "name": "title",
          "value": "={{ $json.title }}"
        },
        {
          "name": "user",
          "value": "={{ $json.profile_user }}"
        },
        {
          "name": "platform[]",
          "value": "tiktok"
        },
        {
          "parameterType": "formBinaryData",
          "name": "video"
        }
      ]
    },
    "options": {}
  },
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.3,
  "name": "Upload-Post Video"
}
```

### Uso Rápido en n8n (NEXUM)

1. **Video desde URL:**
```json
{
  "bodyParameters": {
    "parameters": [
      {"name": "title", "value": "={{ $json.caption }}"},
      {"name": "user", "value": "nexum_profile"},
      {"name": "platform[]", "value": "tiktok"},
      {"name": "platform[]", "value": "instagram"},
      {"name": "video", "value": "={{ $json.video_url }}"}
    ]
  }
}
```

2. **Video desde Binary (archivo subido):**
```json
{
  "bodyParameters": {
    "parameters": [
      {"name": "title", "value": "={{ $json.caption }}"},
      {"name": "user", "value": "nexum_profile"},
      {"name": "platform[]", "value": "tiktok"},
      {"parameterType": "formBinaryData", "name": "video"}
    ]
  }
}
```

### Python SDK (NEXUM) - Recommended

```python
from upload_post import UploadPostClient

client = UploadPostClient(api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo")

response = client.upload_video(
    video_path="/path/to/video.mp4",
    title="Video de prueba desde NEXUM! 🚀",
    user="nexum_profile",
    platforms=["tiktok", "instagram"]
)

print(response)
```

### Python Requests (Alternative)

```python
import requests

NEXUM_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo"

response = requests.post(
    "https://api.upload-post.com/api/upload",
    headers={"Authorization": f"Apikey {NEXUM_API_KEY}"},
    data={
        "user": "nexum_profile",
        "platform[]": ["tiktok", "instagram"],
        "title": "Video de prueba desde NEXUM! 🚀"
    },
    files={"video": open("video.mp4", "rb")}
)

print(response.json())
```

## Additional References

- `references/n8n-patterns.md` - Complete n8n workflow examples
- `references/media-requirements.md` - Platform video/photo specs
- `references/api-endpoints.md` - Full API reference
- `references/nexum-config.md` - NEXUM Labs specific configuration
- `scripts/upload_post_client.py` - Python client class
- `scripts/upload_post_service.py` - Self-hosted Flask service
- `assets/n8n-workflows/nexum-upload-post.json` - n8n workflow template for NEXUM
