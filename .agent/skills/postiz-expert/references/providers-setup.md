# Provider Setup Guide

## CRITICAL: OAuth Redirect URI Discovery

**IMPORTANT**: Postiz uses different redirect URI patterns than documented in generic OAuth guides.

### Actual Redirect URI Pattern for Social Integrations

```
https://postiz.yourdomain.com/integrations/social/{provider}
```

**NOT** the legacy pattern: `https://postiz.yourdomain.com/api/auth/oauth2/{provider}`

### How to Discover the Correct URI

1. Go to Postiz → **Channels** → **Add Channel**
2. Click on the provider you want to add
3. When the OAuth authorization page loads, check the URL
4. Look for the `redirect_uri` parameter - that's the exact URI to configure

Example (LinkedIn):
```
https://www.linkedin.com/oauth/v2/authorization?
  response_type=code&
  client_id=xxxxx&
  redirect_uri=https://postiz.yourdomain.com/integrations/social/linkedin&
  scope=...
```

## Provider-Specific URIs

| Provider | Redirect URI |
|----------|-------------|
| LinkedIn (personal) | `/integrations/social/linkedin` |
| LinkedIn Page | `/integrations/social/linkedin-page` |
| Instagram | `/integrations/social/instagram` |
| Facebook | `/integrations/social/facebook` |
| X (Twitter) | `/integrations/social/x` |
| YouTube | `/integrations/social/youtube` |
| TikTok | `/integrations/social/tiktok` |
| Threads | `/integrations/social/threads` |
| Reddit | `/integrations/social/reddit` |
| Discord | `/integrations/social/discord` |
| Slack | `/integrations/social/slack` |
| Pinterest | `/integrations/social/pinterest` |
| Mastodon | `/integrations/social/mastodon` |

---

## LinkedIn

### LinkedIn Personal Profile

**Developer Portal**: https://www.linkedin.com/developers/apps

**Required Products** (in Products tab):
1. ✅ Share on LinkedIn (Default Tier) - instant approval
2. ✅ Sign In with LinkedIn using OpenID Connect (Standard Tier) - instant approval

**Redirect URI** (add in Auth tab):
```
https://postiz.yourdomain.com/integrations/social/linkedin
```

**Environment Variables**:
```env
LINKEDIN_CLIENT_ID="your-client-id"
LINKEDIN_CLIENT_SECRET="your-client-secret"
```

**Available Scopes** (auto-granted):
- `w_member_social` - Post on behalf of user
- `r_basicprofile` - Read basic profile
- `openid` - OpenID Connect

### LinkedIn Company Page

**IMPORTANT**: Requires additional LinkedIn approval that can take days or weeks.

**Required Products**:
1. ✅ Share on LinkedIn
2. ✅ Sign In with LinkedIn using OpenID Connect
3. ⚠️ **Community Management API** (Development Tier) - **REQUIRES APPROVAL**

**How to Request Community Management API**:
1. Go to your LinkedIn app → Products tab
2. Find "Community Management API" in Available products
3. Click "Request access"
4. Fill out the use case form
5. Wait for LinkedIn approval (can take days/weeks)

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/linkedin-page
```

**Scopes Granted by Community Management API**:
- `r_organization_social` - Read organization posts
- `w_organization_social` - Write organization posts
- `rw_organization_admin` - Manage organization pages

**Error Without Approval**: OAuth will complete but API calls return 403 Forbidden.

### LinkedIn Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| 403 Forbidden after OAuth | Missing Community Management API | Request and wait for approval |
| OAuth redirect mismatch | Wrong URI configured | Use exact URI from OAuth flow |
| "Integration not found" in API | API Key not linked | Regenerate API Key after connecting |

---

## X (Twitter)

**Developer Portal**: https://developer.twitter.com

**Setup Steps**:
1. Create a new project and app
2. Enable **OAuth 1.0a** (NOT OAuth 2.0)
3. Set App permissions to "Read and write"

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/x
```

**Environment Variables**:
```env
X_API_KEY="your-api-key"
X_API_SECRET="your-api-secret"
```

---

## Facebook / Instagram (via Facebook)

**Developer Portal**: https://developers.facebook.com/apps

**Setup Steps**:
1. Create a **Business** type app
2. Add **Facebook Login** product
3. Configure OAuth settings
4. For production: Switch app to **Live** mode

**Privacy Policy Requirement**: Meta requires valid Privacy Policy and Terms of Service URLs. Create simple pages on your server if needed.

**Redirect URIs**:
```
https://postiz.yourdomain.com/integrations/social/facebook
https://postiz.yourdomain.com/integrations/social/instagram
```

**Required Permissions**:
- Facebook: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`
- Instagram: `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`

**Environment Variables**:
```env
FACEBOOK_APP_ID="your-app-id"
FACEBOOK_APP_SECRET="your-app-secret"
```

---

## Instagram Standalone

For Instagram accounts not linked to Facebook Business:

**Developer Portal**: Same Meta app as above

**Additional Setup**:
1. Add Instagram Basic Display API product
2. Configure Instagram App settings

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/instagram-standalone
```

**Environment Variables**:
```env
INSTAGRAM_APP_ID="instagram-app-id"
INSTAGRAM_APP_SECRET="instagram-app-secret"
```

---

## YouTube

**Developer Portal**: https://console.cloud.google.com

**Setup Steps**:
1. Create a new project
2. Enable **YouTube Data API v3**
3. Create **OAuth 2.0 credentials** (not API key)
4. Configure consent screen

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/youtube
```

**Required Scopes**:
- `youtube.upload`
- `youtube.readonly`

**Environment Variables**:
```env
YOUTUBE_CLIENT_ID="your-client-id"
YOUTUBE_CLIENT_SECRET="your-client-secret"
```

---

## TikTok

**Developer Portal**: https://developers.tiktok.com

**Setup Steps**:
1. Create an app
2. Add **Login Kit** product
3. Add **Content Posting API** product
4. Submit for review (required for production)

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/tiktok
```

**Required Scopes**:
- `user.info.basic`
- `video.upload`
- `video.publish`

**Environment Variables**:
```env
TIKTOK_CLIENT_ID="your-client-key"
TIKTOK_CLIENT_SECRET="your-client-secret"
```

---

## Threads

**Developer Portal**: Same Meta app as Facebook

**Setup Steps**:
1. Add **Threads API** product to your Meta app
2. Configure permissions

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/threads
```

**Environment Variables**:
```env
THREADS_APP_ID="app-id"
THREADS_APP_SECRET="app-secret"
```

---

## Reddit

**Developer Portal**: https://www.reddit.com/prefs/apps

**Setup Steps**:
1. Create a new app (select "web app" type)
2. Set redirect URI

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/reddit
```

**Environment Variables**:
```env
REDDIT_CLIENT_ID="your-client-id"
REDDIT_CLIENT_SECRET="your-client-secret"
```

---

## Discord

**Developer Portal**: https://discord.com/developers/applications

**Setup Steps**:
1. Create a new application
2. Add a bot to the application
3. Enable required Gateway Intents
4. Configure OAuth2 settings

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/discord
```

**Environment Variables**:
```env
DISCORD_CLIENT_ID="your-client-id"
DISCORD_CLIENT_SECRET="your-client-secret"
DISCORD_BOT_TOKEN_ID="your-bot-token"
```

---

## Slack

**Developer Portal**: https://api.slack.com/apps

**Setup Steps**:
1. Create a new app
2. Add OAuth scopes: `chat:write`, `channels:read`
3. Configure OAuth redirect URLs

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/slack
```

**Environment Variables**:
```env
SLACK_ID="your-client-id"
SLACK_SECRET="your-client-secret"
SLACK_SIGNING_SECRET="your-signing-secret"
```

---

## Pinterest

**Developer Portal**: https://developers.pinterest.com

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/pinterest
```

**Environment Variables**:
```env
PINTEREST_CLIENT_ID="your-app-id"
PINTEREST_CLIENT_SECRET="your-app-secret"
```

---

## Dribbble

**Developer Portal**: https://dribbble.com/account/applications

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/dribbble
```

**Environment Variables**:
```env
DRIBBBLE_CLIENT_ID="your-client-id"
DRIBBBLE_CLIENT_SECRET="your-client-secret"
```

---

## Mastodon

**Setup**: On your Mastodon instance settings → Development → New Application

**Redirect URI**:
```
https://postiz.yourdomain.com/integrations/social/mastodon
```

**Required Scopes**: `read`, `write`, `follow`

**Environment Variables**:
```env
MASTODON_URL="https://mastodon.social"
MASTODON_CLIENT_ID="your-client-id"
MASTODON_CLIENT_SECRET="your-client-secret"
```

---

## Bluesky

**No developer app needed**. Users connect with their Bluesky credentials (handle + app password) directly in Postiz.

**Recommended**: Create an App Password in Bluesky settings instead of using main password.

---

## Nostr

**No developer app needed**. Users connect with their Nostr private key directly in Postiz.

---

## Generic OAuth (SSO)

For authentication with Authentik, Keycloak, etc.:

```env
POSTIZ_GENERIC_OAUTH="true"
POSTIZ_OAUTH_URL="https://auth.yourdomain.com"
POSTIZ_OAUTH_AUTH_URL="https://auth.yourdomain.com/application/o/authorize"
POSTIZ_OAUTH_TOKEN_URL="https://auth.yourdomain.com/application/o/token"
POSTIZ_OAUTH_USERINFO_URL="https://auth.yourdomain.com/application/o/userinfo"
POSTIZ_OAUTH_CLIENT_ID="your-client-id"
POSTIZ_OAUTH_CLIENT_SECRET="your-client-secret"

NEXT_PUBLIC_POSTIZ_OAUTH_DISPLAY_NAME="Authentik"
NEXT_PUBLIC_POSTIZ_OAUTH_LOGO_URL="https://example.com/logo.png"
```

---

## General Troubleshooting

| Issue | Solution |
|-------|----------|
| OAuth redirect mismatch | Copy exact URI from OAuth flow (check browser URL) |
| Invalid credentials | Regenerate API keys in provider's developer portal |
| Permission denied | Verify all required scopes are granted |
| App not in live mode | Switch from Development to Live mode |
| Token expired | Reconnect the integration in Postiz |
| 403 after successful OAuth | Missing required API product (e.g., Community Management API) |
| "Invalid redirect URI" | Ensure no trailing slash mismatch; use exact URI |

### Quick Debugging Command

```bash
# Check OAuth flow in Postiz logs
docker compose logs postiz 2>&1 | grep -i "oauth\|redirect\|error" | tail -30
```
