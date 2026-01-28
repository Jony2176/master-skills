#!/usr/bin/env python3
"""
Log File Analysis with RLM

This example shows how to process and analyze large log files
to identify patterns, errors, and anomalies.
"""

import os
from datetime import datetime, timedelta
import random

from dotenv import load_dotenv

from rlm import RLM

load_dotenv()

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",
    },
    verbose=True,
)


def generate_sample_logs(num_entries: int = 500) -> str:
    """Generate sample server logs for demonstration."""
    log_levels = ["INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"]
    services = ["api", "auth", "database", "cache", "worker"]

    error_messages = [
        "Connection timeout to database",
        "Failed to authenticate user",
        "Rate limit exceeded for IP",
        "Memory usage above threshold",
        "Disk space running low",
        "SSL certificate expiring soon",
        "Failed to process payment",
        "Invalid API key provided",
        "Cache miss for session",
        "Worker process crashed",
    ]

    info_messages = [
        "Request processed successfully",
        "User logged in",
        "Cache hit",
        "Background job completed",
        "Health check passed",
        "New connection established",
        "Session created",
        "Data synchronized",
    ]

    logs = []
    base_time = datetime.now() - timedelta(hours=24)

    for i in range(num_entries):
        timestamp = base_time + timedelta(seconds=i * 10 + random.randint(0, 5))
        level = random.choices(
            log_levels,
            weights=[50, 20, 15, 12, 3]  # INFO most common, CRITICAL rare
        )[0]
        service = random.choice(services)

        if level in ["ERROR", "CRITICAL"]:
            message = random.choice(error_messages)
        else:
            message = random.choice(info_messages)

        log_entry = f"[{timestamp.isoformat()}] [{level}] [{service}] {message}"
        logs.append(log_entry)

    return "\n".join(logs)


def analyze_logs(log_content: str) -> dict:
    """Analyze logs for patterns and issues."""

    # Pattern analysis
    pattern_result = rlm.completion(
        prompt=log_content,
        root_prompt="""Analyze these server logs and identify:
1. The distribution of log levels (count each type)
2. Which services have the most errors
3. Any time-based patterns (e.g., errors clustering at certain times)
4. The most common error messages"""
    )

    # Anomaly detection
    anomaly_result = rlm.completion(
        prompt=log_content,
        root_prompt="""Look for anomalies and concerning patterns in these logs:
1. Unusual spikes in errors
2. Potential security issues (failed auth, rate limits)
3. System health concerns (memory, disk, connections)
4. Any cascading failures or correlated issues"""
    )

    # Recommendations
    recommend_result = rlm.completion(
        prompt=log_content,
        root_prompt="""Based on these logs, provide actionable recommendations:
1. Immediate issues that need attention
2. Preventive measures to implement
3. Monitoring alerts to set up
4. Infrastructure improvements needed"""
    )

    return {
        "patterns": pattern_result.response,
        "anomalies": anomaly_result.response,
        "recommendations": recommend_result.response,
    }


if __name__ == "__main__":
    # Generate sample logs
    print("Generating sample logs...")
    logs = generate_sample_logs(500)
    print(f"Generated {len(logs.splitlines())} log entries")
    print(f"Total size: {len(logs):,} characters")

    # Save logs to file for reference
    with open("sample_logs.txt", "w") as f:
        f.write(logs)
    print("Logs saved to sample_logs.txt")

    # Analyze logs
    print("\nAnalyzing logs...")
    analysis = analyze_logs(logs)

    print("\n" + "=" * 50)
    print("LOG PATTERN ANALYSIS:")
    print("=" * 50)
    print(analysis["patterns"])

    print("\n" + "=" * 50)
    print("ANOMALY DETECTION:")
    print("=" * 50)
    print(analysis["anomalies"])

    print("\n" + "=" * 50)
    print("RECOMMENDATIONS:")
    print("=" * 50)
    print(analysis["recommendations"])
