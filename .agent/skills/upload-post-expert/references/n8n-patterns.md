# n8n Workflow Patterns for Upload-Post

## Pattern 1: Basic Video Upload Workflow

```json
{
  "nodes": [
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.upload-post.com/api/upload",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "sendBody": true,
        "contentType": "multipart-form-data",
        "bodyParameters": {
          "parameters": [
            {"name": "user", "value": "={{ $json.profile_username }}"},
            {"name": "platform[]", "value": "tiktok"},
            {"name": "platform[]", "value": "instagram"},
            {"name": "title", "value": "={{ $json.caption }}"},
            {"name": "video", "value": "={{ $json.video_url }}"}
          ]
        }
      },
      "name": "Upload to Social Media",
      "type": "n8n-nodes-base.httpRequest"
    }
  ]
}
```

## Pattern 2: Async Upload with Polling

```javascript
// Code node: Start async upload
const response = await $http.request({
  method: 'POST',
  url: 'https://api.upload-post.com/api/upload',
  headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY },
  body: {
    user: $json.profile,
    'platform[]': ['tiktok', 'instagram'],
    title: $json.caption,
    video: $json.video_url,
    async_upload: 'true'
  }
});

return [{ request_id: response.data.request_id }];
```

```javascript
// Code node: Poll status (use with Wait node in loop)
const status = await $http.request({
  method: 'GET',
  url: `https://api.upload-post.com/api/uploadposts/status?request_id=${$json.request_id}`,
  headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY }
});

return [{
  ...status.data,
  is_complete: ['completed', 'error'].includes(status.data.status)
}];
```

## Pattern 3: Multi-Platform with Different Titles

```json
{
  "bodyParameters": {
    "parameters": [
      {"name": "user", "value": "my_profile"},
      {"name": "platform[]", "value": "tiktok"},
      {"name": "platform[]", "value": "instagram"},
      {"name": "platform[]", "value": "youtube"},
      {"name": "title", "value": "Default caption"},
      {"name": "tiktok_title", "value": "🔥 TikTok exclusive! #fyp #viral"},
      {"name": "instagram_title", "value": "📸 New post! Link in bio"},
      {"name": "youtube_title", "value": "Full Tutorial - Watch Now!"},
      {"name": "description", "value": "Extended description for YouTube/LinkedIn"}
    ]
  }
}
```

## Pattern 4: Scheduled Post

```json
{
  "bodyParameters": {
    "parameters": [
      {"name": "user", "value": "my_profile"},
      {"name": "platform[]", "value": "instagram"},
      {"name": "title", "value": "Scheduled content!"},
      {"name": "video", "value": "={{ $json.video_url }}"},
      {"name": "scheduled_date", "value": "={{ DateTime.now().plus({ hours: 2 }).toISO() }}"}
    ]
  }
}
```

## Pattern 5: Photo Carousel Upload

```json
{
  "parameters": {
    "method": "POST",
    "url": "https://api.upload-post.com/api/upload_photos",
    "contentType": "multipart-form-data",
    "bodyParameters": {
      "parameters": [
        {"name": "user", "value": "my_profile"},
        {"name": "platform[]", "value": "instagram"},
        {"name": "platform[]", "value": "threads"},
        {"name": "title", "value": "Photo carousel! 📸"},
        {"name": "photos[]", "value": "={{ $json.photo_url_1 }}"},
        {"name": "photos[]", "value": "={{ $json.photo_url_2 }}"},
        {"name": "photos[]", "value": "={{ $json.photo_url_3 }}"}
      ]
    }
  }
}
```

## Pattern 6: Text-Only Post (Twitter Thread)

```json
{
  "parameters": {
    "method": "POST",
    "url": "https://api.upload-post.com/api/upload_text",
    "contentType": "json",
    "body": {
      "user": "={{ $json.profile }}",
      "platform[]": ["x", "threads", "bluesky"],
      "title": "={{ $json.long_text }}"
    }
  }
}
```

## Pattern 7: Get Facebook Pages Before Upload

```javascript
// Code node: Get available Facebook pages
const pages = await $http.request({
  method: 'GET',
  url: 'https://api.upload-post.com/api/uploadposts/facebook/pages',
  headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY },
  qs: { profile: $json.profile_username }
});

// Returns list of {page_id, page_name, profile}
return pages.data.pages.map(p => ({
  page_id: p.page_id,
  page_name: p.page_name
}));
```

## Pattern 8: Complete Workflow - Google Drive to Social Media

Workflow structure:
1. **Google Drive Trigger** - Watch folder for new videos
2. **Get File** - Download video binary
3. **OpenAI** - Generate caption from video (optional)
4. **HTTP Request** - Upload to Upload-Post
5. **IF** - Check success/failure
6. **Slack/Email** - Send notification

```javascript
// Code node: Process Upload-Post response
const response = $json;
const results = [];

for (const [platform, data] of Object.entries(response.results || {})) {
  results.push({
    platform,
    success: data.success,
    url: data.url || null,
    error: data.error || null
  });
}

return results;
```

## Pattern 9: Error Handling with Retry

```javascript
// Code node: Upload with retry logic
const maxRetries = 3;
let attempt = 0;
let lastError = null;

while (attempt < maxRetries) {
  try {
    const response = await $http.request({
      method: 'POST',
      url: 'https://api.upload-post.com/api/upload',
      headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY },
      body: {
        user: $json.profile,
        'platform[]': $json.platforms,
        title: $json.caption,
        video: $json.video_url,
        async_upload: 'true'
      }
    });
    
    return [{ 
      success: true, 
      request_id: response.data.request_id,
      attempts: attempt + 1
    }];
  } catch (error) {
    lastError = error.message;
    attempt++;
    if (attempt < maxRetries) {
      await new Promise(r => setTimeout(r, 2000 * attempt));
    }
  }
}

return [{ success: false, error: lastError, attempts: attempt }];
```

## Pattern 10: Batch Upload from Airtable/Database

```javascript
// Code node: Process batch of posts
const posts = $input.all();
const results = [];

for (const post of posts) {
  const uploadData = {
    user: post.json.profile_username,
    'platform[]': post.json.platforms.split(','),
    title: post.json.caption,
    video: post.json.video_url
  };
  
  if (post.json.schedule_time) {
    uploadData.scheduled_date = post.json.schedule_time;
  }
  
  results.push(uploadData);
}

return results;
```

## Pattern 11: Webhook Receiver for Upload Status

Set up webhook node to receive Upload-Post notifications:

```javascript
// Webhook response handler
const payload = $json.body;

if (payload.event === 'upload_completed') {
  return [{
    platform: payload.platform,
    success: payload.result.success,
    post_url: payload.result.url,
    post_id: payload.result.publish_id,
    error: payload.result.error,
    timestamp: payload.created_at
  }];
}
```

## Pattern 12: FFmpeg Processing Before Upload

```javascript
// Step 1: Submit FFmpeg job
const ffmpegJob = await $http.request({
  method: 'POST',
  url: 'https://api.upload-post.com/api/ffmpeg',
  headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY },
  formData: {
    file: {
      value: $binary.data,
      options: { filename: 'input.mov' }
    },
    full_command: 'ffmpeg -y -i {input} -c:v libx264 -crf 23 -c:a aac {output}',
    output_extension: 'mp4'
  }
});

return [{ job_id: ffmpegJob.data.job_id }];
```

```javascript
// Step 2: Poll FFmpeg status (use with Wait + Loop)
const status = await $http.request({
  method: 'GET',
  url: `https://api.upload-post.com/api/ffmpeg/${$json.job_id}`,
  headers: { 'Authorization': 'Apikey ' + $env.UPLOAD_POST_API_KEY }
});

return [{
  ...status.data,
  download_url: status.data.status === 'FINISHED' 
    ? `https://api.upload-post.com/api/ffmpeg/${$json.job_id}/download`
    : null
}];
```

## Credential Configuration

Create a credential of type "Header Auth" in n8n:
- **Name**: `upload-post-api`
- **Header Name**: `Authorization`
- **Header Value**: `Apikey YOUR_API_KEY`

## Environment Variables

Store API key as environment variable:
```
UPLOAD_POST_API_KEY=your_api_key_here
```

Access in Code nodes: `$env.UPLOAD_POST_API_KEY`
