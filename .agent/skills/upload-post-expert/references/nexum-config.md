# NEXUM Labs - Upload-Post Configuration

## Credentials

**API Key:**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo
```

**Account:** ertel.solucionesdigitales@gmail.com  
**Dashboard:** https://upload-post.com

## n8n Configuration

### Header Auth Credential

Create a credential in n8n with:
- **Type:** Header Auth
- **Name:** `Upload-Post NEXUM`
- **Header Name:** `Authorization`
- **Header Value:** `Apikey eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo`

### HTTP Request Node - Video Upload (Binary)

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
  "name": "Upload Video to TikTok"
}
```

### HTTP Request Node - Video Upload (URL)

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
          "name": "platform[]",
          "value": "instagram"
        },
        {
          "name": "video",
          "value": "={{ $json.video_url }}"
        }
      ]
    },
    "options": {}
  },
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.3,
  "name": "Upload Video Multi-Platform"
}
```

### HTTP Request Node - Photo Upload

```json
{
  "parameters": {
    "method": "POST",
    "url": "https://api.upload-post.com/api/upload_photos",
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
          "value": "instagram"
        },
        {
          "name": "photos[]",
          "value": "={{ $json.photo_url }}"
        }
      ]
    },
    "options": {}
  },
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.3,
  "name": "Upload Photo to Instagram"
}
```

### HTTP Request Node - Text Post

```json
{
  "parameters": {
    "method": "POST",
    "url": "https://api.upload-post.com/api/upload_text",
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
    "contentType": "json",
    "body": {
      "user": "={{ $json.profile_user }}",
      "platform[]": ["x", "threads", "bluesky"],
      "title": "={{ $json.text_content }}"
    },
    "options": {}
  },
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.3,
  "name": "Post Text to X/Threads/Bluesky"
}
```

## Python Configuration

### Install SDK

```bash
pip install upload-post
```

### SDK Usage (Recommended)

```python
from upload_post import UploadPostClient

client = UploadPostClient(api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo")

# Upload video
response = client.upload_video(
    video_path="/path/to/video.mp4",
    title="My Awesome Video",
    user="nexum_profile",
    platforms=["tiktok", "instagram"]
)

print(response)
```

### Environment Variable Setup

```bash
export UPLOAD_POST_API_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo"
```

### .env File

```env
# Upload-Post API (NEXUM Labs)
UPLOAD_POST_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo
UPLOAD_POST_BASE_URL=https://api.upload-post.com/api
```

### Quick Test Script

```python
import requests
import os

API_KEY = os.getenv("UPLOAD_POST_API_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo")

# Test API connection - List upload history
response = requests.get(
    "https://api.upload-post.com/api/uploadposts/history",
    headers={"Authorization": f"Apikey {API_KEY}"}
)

if response.status_code == 200:
    print("✅ API Key válida!")
    data = response.json()
    print(f"Total uploads: {data.get('total', 0)}")
else:
    print(f"❌ Error: {response.status_code}")
    print(response.json())
```

## NEXUM Profiles

Create managed user profiles for different clients:

```python
import requests

API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6ImVydGVsLnNvbHVjaW9uZXNkaWdpdGFsZXNAZ21haWwuY29tIiwiZXhwIjo0OTE5MjUwMTIyLCJqdGkiOiIyYzFkNGRkYS1iZWFhLTRmNGYtODFmNS1lMTEyZGUzMDk0NmYifQ.Rgs5zETqZzvXT7nwfqdvAgPlnh5CcQjw-wYUvgDEGNo"

# Create profile for a NEXUM client
response = requests.post(
    "https://api.upload-post.com/api/uploadposts/users",
    headers={"Authorization": f"Apikey {API_KEY}"},
    json={"username": "cliente_abogados_martinez"}
)

print(response.json())

# Generate connect URL for client to link their social accounts
jwt_response = requests.post(
    "https://api.upload-post.com/api/uploadposts/users/generate-jwt",
    headers={"Authorization": f"Apikey {API_KEY}"},
    json={
        "username": "cliente_abogados_martinez",
        "redirect_url": "https://nexumlabs.com/callback",
        "logo_image": "https://nexumlabs.com/logo.png",
        "platforms": ["instagram", "tiktok", "linkedin"]
    }
)

print(f"Send this URL to client: {jwt_response.json()['access_url']}")
```
