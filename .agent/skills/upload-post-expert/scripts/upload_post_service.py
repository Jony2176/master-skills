#!/usr/bin/env python3
"""
Upload-Post Self-Hosted Service
A Flask-based wrapper service with queue management, retry logic, and webhook support.

Features:
- Queue-based upload processing
- Automatic retry on failure
- Webhook notifications
- Rate limit handling
- SQLite job tracking
- REST API for job management

Installation:
    pip install flask requests python-dotenv gunicorn

Usage:
    # Development
    python upload_post_service.py
    
    # Production
    gunicorn -w 4 -b 0.0.0.0:5000 upload_post_service:app

Environment variables:
    UPLOAD_POST_API_KEY=your_api_key
    WEBHOOK_URL=https://yourserver.com/callback (optional)
    MAX_RETRIES=3
    RETRY_DELAY=30
"""

import os
import json
import time
import sqlite3
import threading
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
from queue import Queue, Empty
from flask import Flask, request, jsonify
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
API_KEY = os.environ.get("UPLOAD_POST_API_KEY", "")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "3"))
RETRY_DELAY = int(os.environ.get("RETRY_DELAY", "30"))
DB_PATH = os.environ.get("DB_PATH", "upload_jobs.db")
WORKER_COUNT = int(os.environ.get("WORKER_COUNT", "2"))

# Upload-Post API
BASE_URL = "https://api.upload-post.com/api"

app = Flask(__name__)

# Job queue
job_queue: Queue = Queue()


@dataclass
class UploadJob:
    id: str
    user: str
    platforms: List[str]
    media_type: str  # video, photo, text
    media_url: str
    title: str
    description: Optional[str] = None
    scheduled_date: Optional[str] = None
    platform_params: Optional[Dict] = None
    status: str = "pending"
    attempts: int = 0
    result: Optional[Dict] = None
    error: Optional[str] = None
    created_at: str = None
    updated_at: str = None
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.utcnow().isoformat()
        self.updated_at = datetime.utcnow().isoformat()


class Database:
    """SQLite database for job tracking."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()
    
    def _get_conn(self):
        return sqlite3.connect(self.db_path)
    
    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    user TEXT NOT NULL,
                    platforms TEXT NOT NULL,
                    media_type TEXT NOT NULL,
                    media_url TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    scheduled_date TEXT,
                    platform_params TEXT,
                    status TEXT DEFAULT 'pending',
                    attempts INTEGER DEFAULT 0,
                    result TEXT,
                    error TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_status ON jobs(status)")
    
    def save_job(self, job: UploadJob):
        job.updated_at = datetime.utcnow().isoformat()
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO jobs 
                (id, user, platforms, media_type, media_url, title, description,
                 scheduled_date, platform_params, status, attempts, result, error,
                 created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job.id, job.user, json.dumps(job.platforms), job.media_type,
                job.media_url, job.title, job.description, job.scheduled_date,
                json.dumps(job.platform_params) if job.platform_params else None,
                job.status, job.attempts,
                json.dumps(job.result) if job.result else None,
                job.error, job.created_at, job.updated_at
            ))
    
    def get_job(self, job_id: str) -> Optional[UploadJob]:
        with self._get_conn() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM jobs WHERE id = ?", (job_id,)
            ).fetchone()
            
            if row:
                return UploadJob(
                    id=row["id"],
                    user=row["user"],
                    platforms=json.loads(row["platforms"]),
                    media_type=row["media_type"],
                    media_url=row["media_url"],
                    title=row["title"],
                    description=row["description"],
                    scheduled_date=row["scheduled_date"],
                    platform_params=json.loads(row["platform_params"]) if row["platform_params"] else None,
                    status=row["status"],
                    attempts=row["attempts"],
                    result=json.loads(row["result"]) if row["result"] else None,
                    error=row["error"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
        return None
    
    def list_jobs(self, status: Optional[str] = None, limit: int = 50) -> List[UploadJob]:
        with self._get_conn() as conn:
            conn.row_factory = sqlite3.Row
            if status:
                rows = conn.execute(
                    "SELECT * FROM jobs WHERE status = ? ORDER BY created_at DESC LIMIT ?",
                    (status, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",
                    (limit,)
                ).fetchall()
            
            return [
                UploadJob(
                    id=row["id"],
                    user=row["user"],
                    platforms=json.loads(row["platforms"]),
                    media_type=row["media_type"],
                    media_url=row["media_url"],
                    title=row["title"],
                    description=row["description"],
                    scheduled_date=row["scheduled_date"],
                    platform_params=json.loads(row["platform_params"]) if row["platform_params"] else None,
                    status=row["status"],
                    attempts=row["attempts"],
                    result=json.loads(row["result"]) if row["result"] else None,
                    error=row["error"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"]
                )
                for row in rows
            ]


# Initialize database
db = Database(DB_PATH)


class UploadWorker(threading.Thread):
    """Background worker for processing upload jobs."""
    
    def __init__(self, queue: Queue, worker_id: int):
        super().__init__(daemon=True)
        self.queue = queue
        self.worker_id = worker_id
        self.running = True
    
    def run(self):
        logger.info(f"Worker {self.worker_id} started")
        while self.running:
            try:
                job_id = self.queue.get(timeout=1)
                self.process_job(job_id)
                self.queue.task_done()
            except Empty:
                continue
            except Exception as e:
                logger.error(f"Worker {self.worker_id} error: {e}")
    
    def process_job(self, job_id: str):
        """Process a single upload job."""
        job = db.get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        if job.status not in ["pending", "retrying"]:
            logger.info(f"Job {job_id} already {job.status}")
            return
        
        job.status = "processing"
        job.attempts += 1
        db.save_job(job)
        
        logger.info(f"Processing job {job_id} (attempt {job.attempts})")
        
        try:
            result = self._upload(job)
            job.status = "completed"
            job.result = result
            job.error = None
            db.save_job(job)
            
            logger.info(f"Job {job_id} completed successfully")
            self._send_webhook(job, "completed")
            
        except RateLimitError as e:
            logger.warning(f"Job {job_id} rate limited: {e}")
            job.status = "rate_limited"
            job.error = str(e)
            db.save_job(job)
            self._send_webhook(job, "rate_limited")
            
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            
            if job.attempts < MAX_RETRIES:
                job.status = "retrying"
                job.error = str(e)
                db.save_job(job)
                
                # Re-queue with delay
                time.sleep(RETRY_DELAY * job.attempts)
                self.queue.put(job_id)
            else:
                job.status = "failed"
                job.error = str(e)
                db.save_job(job)
                self._send_webhook(job, "failed")
    
    def _upload(self, job: UploadJob) -> Dict[str, Any]:
        """Execute upload to Upload-Post API."""
        headers = {"Authorization": f"Apikey {API_KEY}"}
        
        if job.media_type == "video":
            endpoint = f"{BASE_URL}/upload"
        elif job.media_type == "photo":
            endpoint = f"{BASE_URL}/upload_photos"
        elif job.media_type == "text":
            endpoint = f"{BASE_URL}/upload_text"
        else:
            raise ValueError(f"Unknown media type: {job.media_type}")
        
        # Build request data
        data = {
            "user": job.user,
            "title": job.title,
        }
        
        for p in job.platforms:
            data.setdefault("platform[]", []).append(p)
        
        if job.description:
            data["description"] = job.description
        if job.scheduled_date:
            data["scheduled_date"] = job.scheduled_date
        
        # Add media
        if job.media_type == "video":
            data["video"] = job.media_url
        elif job.media_type == "photo":
            # Assume comma-separated URLs for multiple photos
            for url in job.media_url.split(","):
                data.setdefault("photos[]", []).append(url.strip())
        
        # Add platform-specific params
        if job.platform_params:
            data.update(job.platform_params)
        
        # Use JSON for text uploads
        if job.media_type == "text":
            response = requests.post(endpoint, headers=headers, json=data, timeout=120)
        else:
            response = requests.post(endpoint, headers=headers, data=data, timeout=120)
        
        if response.status_code == 429:
            raise RateLimitError(response.json().get("message", "Rate limited"))
        
        response.raise_for_status()
        return response.json()
    
    def _send_webhook(self, job: UploadJob, event: str):
        """Send webhook notification."""
        if not WEBHOOK_URL:
            return
        
        try:
            payload = {
                "event": event,
                "job_id": job.id,
                "user": job.user,
                "platforms": job.platforms,
                "media_type": job.media_type,
                "status": job.status,
                "result": job.result,
                "error": job.error,
                "attempts": job.attempts,
                "timestamp": datetime.utcnow().isoformat()
            }
            requests.post(WEBHOOK_URL, json=payload, timeout=10)
        except Exception as e:
            logger.error(f"Webhook failed: {e}")


class RateLimitError(Exception):
    pass


# Start workers
workers = []
for i in range(WORKER_COUNT):
    worker = UploadWorker(job_queue, i)
    worker.start()
    workers.append(worker)


# ==================== API Routes ====================

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "queue_size": job_queue.qsize(),
        "workers": WORKER_COUNT
    })


@app.route("/jobs", methods=["POST"])
def create_job():
    """Create a new upload job."""
    data = request.json
    
    # Validate required fields
    required = ["user", "platforms", "media_type", "title"]
    for field in required:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400
    
    # Generate job ID
    import uuid
    job_id = str(uuid.uuid4())[:8]
    
    # Create job
    job = UploadJob(
        id=job_id,
        user=data["user"],
        platforms=data["platforms"],
        media_type=data["media_type"],
        media_url=data.get("media_url", ""),
        title=data["title"],
        description=data.get("description"),
        scheduled_date=data.get("scheduled_date"),
        platform_params=data.get("platform_params")
    )
    
    # Save and queue
    db.save_job(job)
    job_queue.put(job_id)
    
    return jsonify({
        "success": True,
        "job_id": job_id,
        "status": "pending",
        "queue_position": job_queue.qsize()
    }), 202


@app.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id: str):
    """Get job status."""
    job = db.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    return jsonify(asdict(job))


@app.route("/jobs", methods=["GET"])
def list_jobs():
    """List jobs with optional status filter."""
    status = request.args.get("status")
    limit = int(request.args.get("limit", "50"))
    
    jobs = db.list_jobs(status=status, limit=limit)
    return jsonify({
        "jobs": [asdict(j) for j in jobs],
        "count": len(jobs)
    })


@app.route("/jobs/<job_id>/retry", methods=["POST"])
def retry_job(job_id: str):
    """Retry a failed job."""
    job = db.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    if job.status not in ["failed", "rate_limited"]:
        return jsonify({"error": f"Cannot retry job with status: {job.status}"}), 400
    
    job.status = "pending"
    job.attempts = 0
    job.error = None
    db.save_job(job)
    
    job_queue.put(job_id)
    
    return jsonify({
        "success": True,
        "job_id": job_id,
        "status": "pending"
    })


@app.route("/jobs/<job_id>", methods=["DELETE"])
def cancel_job(job_id: str):
    """Cancel a pending job."""
    job = db.get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    if job.status not in ["pending", "retrying"]:
        return jsonify({"error": f"Cannot cancel job with status: {job.status}"}), 400
    
    job.status = "cancelled"
    db.save_job(job)
    
    return jsonify({"success": True, "job_id": job_id, "status": "cancelled"})


@app.route("/batch", methods=["POST"])
def batch_upload():
    """Create multiple upload jobs at once."""
    data = request.json
    jobs_data = data.get("jobs", [])
    
    if not jobs_data:
        return jsonify({"error": "No jobs provided"}), 400
    
    import uuid
    created_jobs = []
    
    for job_data in jobs_data:
        job_id = str(uuid.uuid4())[:8]
        
        job = UploadJob(
            id=job_id,
            user=job_data.get("user", data.get("user")),
            platforms=job_data.get("platforms", data.get("platforms", [])),
            media_type=job_data.get("media_type", data.get("media_type", "video")),
            media_url=job_data.get("media_url", ""),
            title=job_data.get("title", ""),
            description=job_data.get("description"),
            scheduled_date=job_data.get("scheduled_date"),
            platform_params=job_data.get("platform_params")
        )
        
        db.save_job(job)
        job_queue.put(job_id)
        created_jobs.append(job_id)
    
    return jsonify({
        "success": True,
        "job_ids": created_jobs,
        "count": len(created_jobs)
    }), 202


@app.route("/stats", methods=["GET"])
def get_stats():
    """Get upload statistics."""
    with db._get_conn() as conn:
        stats = {}
        for status in ["pending", "processing", "completed", "failed", "rate_limited"]:
            count = conn.execute(
                "SELECT COUNT(*) FROM jobs WHERE status = ?", (status,)
            ).fetchone()[0]
            stats[status] = count
        
        total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        stats["total"] = total
    
    return jsonify(stats)


if __name__ == "__main__":
    if not API_KEY:
        logger.error("UPLOAD_POST_API_KEY environment variable not set")
        exit(1)
    
    logger.info(f"Starting Upload-Post Service with {WORKER_COUNT} workers")
    app.run(host="0.0.0.0", port=5000, debug=False)
