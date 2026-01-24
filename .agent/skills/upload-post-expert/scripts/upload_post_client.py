#!/usr/bin/env python3
"""
Upload-Post Python Client
A complete client for interacting with the Upload-Post API.

Usage:
    from upload_post_client import UploadPostClient
    
    client = UploadPostClient("your_api_key")
    result = client.upload_video(
        user="my_profile",
        platforms=["tiktok", "instagram"],
        video_path="video.mp4",
        title="Check this out!"
    )
"""

import os
import time
import requests
from typing import Optional, List, Dict, Any, Union
from pathlib import Path
from dataclasses import dataclass
from enum import Enum


class Platform(Enum):
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    YOUTUBE = "youtube"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"
    X = "x"
    THREADS = "threads"
    PINTEREST = "pinterest"
    REDDIT = "reddit"
    BLUESKY = "bluesky"


class UploadStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class UploadResult:
    success: bool
    results: Dict[str, Any]
    request_id: Optional[str] = None
    job_id: Optional[str] = None
    usage: Optional[Dict[str, int]] = None
    error: Optional[str] = None


class UploadPostClient:
    """Client for Upload-Post API."""
    
    BASE_URL = "https://api.upload-post.com/api"
    
    def __init__(self, api_key: str, timeout: int = 120):
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Apikey {api_key}"
        })
    
    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make API request."""
        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)
        response = self.session.request(method, url, **kwargs)
        return response
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response."""
        try:
            data = response.json()
        except:
            data = {"error": response.text}
        
        if response.status_code >= 400:
            raise UploadPostError(
                response.status_code,
                data.get("message") or data.get("error") or str(data)
            )
        return data
    
    # ==================== Video Upload ====================
    
    def upload_video(
        self,
        user: str,
        platforms: List[str],
        video: Union[str, Path],
        title: str,
        description: Optional[str] = None,
        scheduled_date: Optional[str] = None,
        async_upload: bool = False,
        first_comment: Optional[str] = None,
        **platform_params
    ) -> UploadResult:
        """
        Upload video to social platforms.
        
        Args:
            user: Profile username
            platforms: List of platform names
            video: Path to video file or URL
            title: Post caption
            description: Extended description (LinkedIn/YouTube/Pinterest)
            scheduled_date: ISO-8601 datetime for scheduling
            async_upload: Use async processing
            first_comment: Auto-comment after publish
            **platform_params: Platform-specific parameters
                - tiktok_title, instagram_title, etc.
                - privacy_level, media_type, etc.
        
        Returns:
            UploadResult with success status and per-platform results
        """
        data = {
            "user": user,
            "title": title,
        }
        
        # Add platforms
        for p in platforms:
            data.setdefault("platform[]", []).append(p)
        
        if description:
            data["description"] = description
        if scheduled_date:
            data["scheduled_date"] = scheduled_date
        if async_upload:
            data["async_upload"] = "true"
        if first_comment:
            data["first_comment"] = first_comment
        
        # Add platform-specific params
        data.update(platform_params)
        
        files = None
        video_path = Path(video) if not str(video).startswith("http") else None
        
        if video_path and video_path.exists():
            files = {"video": open(video_path, "rb")}
        else:
            data["video"] = str(video)
        
        try:
            response = self._request("POST", "/upload", data=data, files=files)
            result_data = self._handle_response(response)
            
            return UploadResult(
                success=result_data.get("success", False),
                results=result_data.get("results", {}),
                request_id=result_data.get("request_id"),
                job_id=result_data.get("job_id"),
                usage=result_data.get("usage")
            )
        finally:
            if files:
                files["video"].close()
    
    # ==================== Photo Upload ====================
    
    def upload_photos(
        self,
        user: str,
        platforms: List[str],
        photos: List[Union[str, Path]],
        title: str,
        description: Optional[str] = None,
        scheduled_date: Optional[str] = None,
        async_upload: bool = False,
        **platform_params
    ) -> UploadResult:
        """
        Upload photos/carousel to social platforms.
        
        Args:
            user: Profile username
            platforms: List of platform names
            photos: List of photo paths or URLs
            title: Post caption
        """
        data = {
            "user": user,
            "title": title,
        }
        
        for p in platforms:
            data.setdefault("platform[]", []).append(p)
        
        if description:
            data["description"] = description
        if scheduled_date:
            data["scheduled_date"] = scheduled_date
        if async_upload:
            data["async_upload"] = "true"
        
        data.update(platform_params)
        
        files = []
        opened_files = []
        photo_urls = []
        
        for photo in photos:
            photo_path = Path(photo) if not str(photo).startswith("http") else None
            if photo_path and photo_path.exists():
                f = open(photo_path, "rb")
                opened_files.append(f)
                files.append(("photos[]", f))
            else:
                photo_urls.append(str(photo))
        
        # Add URLs as data fields
        for url in photo_urls:
            data.setdefault("photos[]", []).append(url)
        
        try:
            response = self._request(
                "POST", "/upload_photos",
                data=data,
                files=files if files else None
            )
            result_data = self._handle_response(response)
            
            return UploadResult(
                success=result_data.get("success", False),
                results=result_data.get("results", {}),
                request_id=result_data.get("request_id"),
                job_id=result_data.get("job_id"),
                usage=result_data.get("usage")
            )
        finally:
            for f in opened_files:
                f.close()
    
    # ==================== Text Upload ====================
    
    def upload_text(
        self,
        user: str,
        platforms: List[str],
        title: str,
        subreddit: Optional[str] = None,
        reddit_post_type: str = "self",
        **platform_params
    ) -> UploadResult:
        """
        Upload text-only post (with auto-threading for long text).
        """
        payload = {
            "user": user,
            "platform[]": platforms,
            "title": title,
        }
        
        if subreddit:
            payload["subreddit"] = subreddit
            payload["reddit_post_type"] = reddit_post_type
        
        payload.update(platform_params)
        
        response = self._request("POST", "/upload_text", json=payload)
        result_data = self._handle_response(response)
        
        return UploadResult(
            success=result_data.get("success", False),
            results=result_data.get("results", {}),
            request_id=result_data.get("request_id")
        )
    
    # ==================== Status & Scheduling ====================
    
    def get_upload_status(self, request_id: str) -> Dict[str, Any]:
        """Get status of async upload."""
        response = self._request("GET", f"/uploadposts/status?request_id={request_id}")
        return self._handle_response(response)
    
    def wait_for_completion(
        self,
        request_id: str,
        poll_interval: int = 5,
        max_wait: int = 300
    ) -> Dict[str, Any]:
        """Poll until upload completes or times out."""
        start = time.time()
        while time.time() - start < max_wait:
            status = self.get_upload_status(request_id)
            if status.get("status") in ["completed", "error"]:
                return status
            time.sleep(poll_interval)
        raise TimeoutError(f"Upload did not complete within {max_wait} seconds")
    
    def list_scheduled(self) -> List[Dict[str, Any]]:
        """List all scheduled posts."""
        response = self._request("GET", "/uploadposts/schedule")
        return self._handle_response(response)
    
    def cancel_scheduled(self, job_id: str) -> Dict[str, Any]:
        """Cancel a scheduled post."""
        response = self._request("DELETE", f"/uploadposts/schedule/{job_id}")
        return self._handle_response(response)
    
    def edit_scheduled(
        self,
        job_id: str,
        scheduled_date: Optional[str] = None,
        title: Optional[str] = None,
        caption: Optional[str] = None
    ) -> Dict[str, Any]:
        """Edit a scheduled post."""
        payload = {}
        if scheduled_date:
            payload["scheduled_date"] = scheduled_date
        if title:
            payload["title"] = title
        if caption:
            payload["caption"] = caption
        
        response = self._request("PATCH", f"/uploadposts/schedule/{job_id}", json=payload)
        return self._handle_response(response)
    
    # ==================== History ====================
    
    def get_history(self, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get upload history."""
        response = self._request(
            "GET",
            f"/uploadposts/history?page={page}&limit={limit}"
        )
        return self._handle_response(response)
    
    # ==================== Platform Resources ====================
    
    def get_facebook_pages(self, profile: Optional[str] = None) -> List[Dict]:
        """Get connected Facebook pages."""
        url = "/uploadposts/facebook/pages"
        if profile:
            url += f"?profile={profile}"
        response = self._request("GET", url)
        data = self._handle_response(response)
        return data.get("pages", [])
    
    def get_linkedin_pages(self, profile: Optional[str] = None) -> List[Dict]:
        """Get LinkedIn organization pages."""
        url = "/uploadposts/linkedin/pages"
        if profile:
            url += f"?profile={profile}"
        response = self._request("GET", url)
        data = self._handle_response(response)
        return data.get("pages", [])
    
    def get_pinterest_boards(self, profile: Optional[str] = None) -> List[Dict]:
        """Get Pinterest boards."""
        url = "/uploadposts/pinterest/boards"
        if profile:
            url += f"?profile={profile}"
        response = self._request("GET", url)
        data = self._handle_response(response)
        return data.get("boards", [])
    
    # ==================== Analytics ====================
    
    def get_analytics(
        self,
        profile: str,
        platforms: List[str]
    ) -> Dict[str, Dict]:
        """Get analytics for platforms."""
        platforms_str = ",".join(platforms)
        response = self._request(
            "GET",
            f"/analytics/{profile}?platforms={platforms_str}"
        )
        return self._handle_response(response)
    
    # ==================== FFmpeg ====================
    
    def process_ffmpeg(
        self,
        file_path: Union[str, Path],
        command: str,
        output_extension: str
    ) -> str:
        """Submit FFmpeg job and return job_id."""
        with open(file_path, "rb") as f:
            response = self._request(
                "POST",
                "/ffmpeg",
                data={
                    "full_command": command,
                    "output_extension": output_extension
                },
                files={"file": f}
            )
        data = self._handle_response(response)
        return data["job_id"]
    
    def get_ffmpeg_status(self, job_id: str) -> Dict[str, Any]:
        """Get FFmpeg job status."""
        response = self._request("GET", f"/ffmpeg/{job_id}")
        return self._handle_response(response)
    
    def download_ffmpeg_result(self, job_id: str, output_path: Union[str, Path]) -> Path:
        """Download FFmpeg result when finished."""
        response = self._request("GET", f"/ffmpeg/{job_id}/download")
        output_path = Path(output_path)
        with open(output_path, "wb") as f:
            f.write(response.content)
        return output_path
    
    def process_and_wait(
        self,
        file_path: Union[str, Path],
        command: str,
        output_extension: str,
        output_path: Union[str, Path],
        poll_interval: int = 5,
        max_wait: int = 600
    ) -> Path:
        """Process with FFmpeg and wait for result."""
        job_id = self.process_ffmpeg(file_path, command, output_extension)
        
        start = time.time()
        while time.time() - start < max_wait:
            status = self.get_ffmpeg_status(job_id)
            if status["status"] == "FINISHED":
                return self.download_ffmpeg_result(job_id, output_path)
            if status["status"] == "ERROR":
                raise UploadPostError(500, f"FFmpeg error: {status.get('error')}")
            time.sleep(poll_interval)
        
        raise TimeoutError(f"FFmpeg job did not complete within {max_wait} seconds")
    
    # ==================== User Profiles ====================
    
    def create_user_profile(self, username: str) -> Dict[str, Any]:
        """Create a user profile for white-label integration."""
        response = self._request(
            "POST",
            "/uploadposts/users",
            json={"username": username}
        )
        return self._handle_response(response)
    
    def generate_connect_url(
        self,
        username: str,
        redirect_url: Optional[str] = None,
        logo_image: Optional[str] = None,
        platforms: Optional[List[str]] = None,
        show_calendar: bool = True
    ) -> Dict[str, Any]:
        """Generate JWT URL for user to connect accounts."""
        payload = {"username": username}
        if redirect_url:
            payload["redirect_url"] = redirect_url
        if logo_image:
            payload["logo_image"] = logo_image
        if platforms:
            payload["platforms"] = platforms
        payload["show_calendar"] = show_calendar
        
        response = self._request(
            "POST",
            "/uploadposts/users/generate-jwt",
            json=payload
        )
        return self._handle_response(response)
    
    def delete_user_profile(self, username: str) -> Dict[str, Any]:
        """Delete a user profile."""
        response = self._request(
            "DELETE",
            f"/uploadposts/users?username={username}"
        )
        return self._handle_response(response)


class UploadPostError(Exception):
    """Upload-Post API error."""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"[{status_code}] {message}")


# ==================== Convenience Functions ====================

def quick_upload_video(
    api_key: str,
    user: str,
    platforms: List[str],
    video: str,
    title: str,
    wait: bool = True
) -> Dict[str, Any]:
    """Quick video upload with optional wait."""
    client = UploadPostClient(api_key)
    result = client.upload_video(
        user=user,
        platforms=platforms,
        video=video,
        title=title,
        async_upload=True
    )
    
    if wait and result.request_id:
        return client.wait_for_completion(result.request_id)
    return result.__dict__


if __name__ == "__main__":
    # Example usage
    import os
    
    api_key = os.environ.get("UPLOAD_POST_API_KEY")
    if not api_key:
        print("Set UPLOAD_POST_API_KEY environment variable")
        exit(1)
    
    client = UploadPostClient(api_key)
    
    # Example: Upload video
    result = client.upload_video(
        user="my_profile",
        platforms=["tiktok", "instagram"],
        video="https://example.com/video.mp4",
        title="Test upload! 🎬"
    )
    
    print(f"Success: {result.success}")
    for platform, data in result.results.items():
        if data.get("success"):
            print(f"  {platform}: {data.get('url')}")
        else:
            print(f"  {platform}: FAILED - {data.get('error')}")
