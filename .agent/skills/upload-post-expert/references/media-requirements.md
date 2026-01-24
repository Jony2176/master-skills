# Media Requirements by Platform

## Video Requirements

### TikTok
- **Formats:** MP4 (recommended), WebM, MOV
- **Codecs:** H.264 (recommended), H.265, VP8
- **Framerate:** 23-60 FPS
- **Resolution:** 360-4096 pixels
- **Duration:** Max 10 minutes via API
- **File size:** Max 4GB

### Instagram
- **Container:** MOV or MP4 (MPEG-4 Part 14)
- **Video codec:** HEVC or H264, progressive scan, closed GOP
- **Audio codec:** AAC, max 48kHz, mono/stereo, 128kbps
- **Framerate:** 23-60 FPS
- **Resolution:** Max 1920px width
- **Aspect ratio:** 0.01:1 to 10:1 (9:16 recommended)
- **Bitrate:** VBR, max 25 Mbps
- **Duration:** 3 seconds - 15 minutes
- **File size:** Max 300 MB

### YouTube
- **File size:** Max 256 GB
- **MIME types:** video/*, application/octet-stream
- **Note:** Custom thumbnails not supported for Shorts

### LinkedIn
- **File size:** 75 KB - 5 GB
- **Duration:** 3 seconds - 10 minutes
- **Resolution:** 256x144 to 4096x2304
- **Aspect ratio:** 1:2.4 to 2.4:1
- **Framerate:** 10-60 FPS
- **Bitrate:** 192 kbps - 30 Mbps
- **Formats:** AAC, ASF, FLV, MP3, MP4, MPEG-1, MPEG-4, MKV, WebM, H264/AVC, Vorbis, VP8, VP9, WMV2, WMV3

### Facebook Reels
- **Format:** MP4 (recommended)
- **Resolution:** 1080x1920 (recommended), min 540x960
- **Aspect ratio:** 9:16
- **Duration:** 3-90 seconds (max 60 for stories)
- **Framerate:** 24-60 FPS
- **Video codec:** H.264, H.265, VP9, AV1
- **Audio:** AAC, 128kbps+, stereo, 48kHz

### X (Twitter)
- **Codec:** H264 High Profile (video), AAC LC (audio)
- **Framerate:** Max 60 FPS (30/60 recommended)
- **Resolution:** 1280x720 (landscape), 720x1280 (portrait), 720x720 (square)
- **Dimensions:** 32x32 to 1280x1024
- **Bitrate:** Min 5000 kbps (video), 128 kbps (audio)
- **Aspect ratio:** 16:9, 1:1 (1:3 to 3:1 range)
- **Duration:** 0.5 - 140 seconds
- **File size:** Max 512 MB
- **Pixel format:** YUV 4:2:0
- **Audio:** Mono or stereo only (no 5.1)

### Threads
- **Container:** MOV or MP4
- **Video codec:** HEVC or H264, progressive, closed GOP
- **Audio:** AAC, 48kHz max, mono/stereo, 128kbps
- **Framerate:** 23-60 FPS
- **Resolution:** Max 1920px width
- **Aspect ratio:** 0.01:1 to 10:1 (9:16 recommended)
- **Bitrate:** VBR, max 100 Mbps
- **Duration:** 0 - 300 seconds (5 minutes)
- **File size:** Max 1 GB

### Pinterest
- **File size:** Max 1 GB
- **Formats:** MP4, MOV, M4V
- **Duration:** 4 seconds - 15 minutes
- **Aspect ratio:** 1:1, 2:3, 4:5, or 9:16 recommended

### Bluesky
- **File size:** Max 100 MB
- **Formats:** MP4, MPEG, WebM, MOV
- **Duration:** 1-60 seconds
- **Framerate:** 10-60 FPS
- **Resolution:** 360x360 - 1920x1920 px
- **Daily limit:** 50 uploads (photos + videos combined)

### Reddit
**Video API posting not supported**

---

## Photo Requirements

### Instagram
- **Formats:** PNG, JPEG, GIF
- **Type:** IMAGE (feed) or STORIES

### TikTok (Slideshows)
- **Formats:** JPG, JPEG, WEBP only

### Threads
- **Formats:** JPEG, PNG
- **File size:** Max 8 MB
- **Aspect ratio:** 1:10 to 10:1
- **Width:** 320px (min) - 1440px (max)
- **Color space:** sRGB

### Facebook
- **Formats:** JPEG, PNG, GIF, WebP

### X (Twitter)
- **Formats:** JPEG, PNG, GIF

### LinkedIn
- **Formats:** JPEG, PNG, GIF

### Pinterest
- **File size:** Max 20 MB
- **Formats:** BMP, JPEG, PNG, TIFF, GIF, Animated GIF, WEBP
- **Recommended:** 1000x1500 px (2:3)
- **Range:** 600x900 - 2000x3000 px
- **Carousel:** Up to 5 images (same dimensions)

### Reddit
- **File size:** Max 10 MB
- **Formats:** JPG, PNG, GIF, WEBP

### Bluesky
- **Max images:** 4 per post
- **File size:** Max 1 MB per image
- **Formats:** JPEG, PNG, GIF, WEBP
- **Alt text:** Supported
- **Daily limit:** 50 uploads

---

## Universal FFmpeg Command

Re-encode for maximum compatibility:

```bash
ffmpeg -i input.mov \
  -c:v libx264 \
  -preset medium \
  -profile:v high \
  -level 4.0 \
  -pix_fmt yuv420p \
  -b:v 5000k \
  -c:a aac \
  -b:a 192k \
  -ar 48000 \
  -ac 2 \
  -movflags +faststart \
  output.mp4
```

### Parameter Explanation
- `-c:v libx264`: H.264 codec
- `-preset medium`: Balance speed/quality
- `-profile:v high -level 4.0`: Compatibility
- `-pix_fmt yuv420p`: Standard pixel format
- `-b:v 5000k`: Video bitrate
- `-c:a aac -b:a 192k`: AAC audio
- `-ar 48000 -ac 2`: 48kHz stereo
- `-movflags +faststart`: Web streaming optimization

### Platform-Specific Variations

**Instagram/TikTok (9:16 vertical):**
```bash
ffmpeg -i input.mov -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
  -c:v libx264 -preset medium -crf 23 -c:a aac -b:a 128k output.mp4
```

**YouTube Shorts (max quality):**
```bash
ffmpeg -i input.mov -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 256k output.mp4
```

**Twitter (under 512MB, 140s):**
```bash
ffmpeg -i input.mov -t 140 -c:v libx264 -b:v 3000k -maxrate 5000k -bufsize 10000k \
  -c:a aac -b:a 128k -vf "scale='min(1280,iw)':'min(720,ih)'" output.mp4
```
