#!/usr/bin/env python3
"""
Document Analysis with RLM

This example shows how to analyze large documents using RLM's recursive decomposition.
"""

import os

from dotenv import load_dotenv

from rlm import RLM
from rlm.logger import RLMLogger

load_dotenv()

# Set up logging to save trajectories
logger = RLMLogger(log_dir="./rlm_logs")

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",
    },
    logger=logger,
    verbose=True,
)


def analyze_document(file_path: str, question: str) -> str:
    """Analyze a document with a specific question."""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    print(f"Document size: {len(content):,} characters")

    result = rlm.completion(prompt=content, root_prompt=question)

    return result.response


# Example usage with a README file
if __name__ == "__main__":
    # You can replace this with any large document
    sample_document = """
    # Project Documentation

    ## Overview
    This is a sample project that demonstrates various software engineering concepts.
    The project includes multiple modules for data processing, API handling, and user interface.

    ## Architecture
    The system follows a microservices architecture with the following components:
    - API Gateway: Handles all incoming requests and routes them to appropriate services
    - Auth Service: Manages user authentication and authorization
    - Data Service: Handles data storage and retrieval
    - Analytics Service: Processes and analyzes user data

    ## Installation
    1. Clone the repository
    2. Install dependencies: pip install -r requirements.txt
    3. Set up environment variables
    4. Run migrations: python manage.py migrate
    5. Start the server: python manage.py runserver

    ## API Endpoints
    - GET /api/users - List all users
    - POST /api/users - Create a new user
    - GET /api/users/{id} - Get user by ID
    - PUT /api/users/{id} - Update user
    - DELETE /api/users/{id} - Delete user

    ## Security Considerations
    - All endpoints require authentication except /api/health
    - Rate limiting is enabled (100 requests per minute)
    - Data is encrypted at rest and in transit
    - Regular security audits are performed

    ## Performance
    The system is designed to handle 10,000 concurrent users with:
    - Response time < 100ms for 95th percentile
    - 99.9% uptime SLA
    - Automatic scaling based on load
    """

    # Analyze the document
    analysis = analyze_document(
        file_path=None,  # We'll use the sample document directly
        question="What are the main components and their responsibilities?",
    )

    # Since we're using sample text directly:
    result = rlm.completion(
        prompt=sample_document,
        root_prompt="Summarize the architecture and list all API endpoints with their purposes",
    )

    print("\n" + "=" * 50)
    print("ANALYSIS RESULT:")
    print("=" * 50)
    print(result.response)
