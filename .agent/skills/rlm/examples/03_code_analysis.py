#!/usr/bin/env python3
"""
Code Analysis with RLM

This example demonstrates how to use RLM to analyze codebases,
find security issues, and review code quality.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from rlm import RLM

load_dotenv()

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "mistralai/mistral-7b-instruct:free",  # Good for code
    },
    verbose=True,
    max_iterations=20,  # Allow more iterations for complex analysis
)


def analyze_codebase(directory: str, file_extensions: list[str], question: str) -> str:
    """
    Analyze multiple code files from a directory.

    Args:
        directory: Path to the code directory
        file_extensions: List of extensions to include (e.g., ['.py', '.js'])
        question: The analysis question to answer
    """
    code_content = []
    dir_path = Path(directory)

    for ext in file_extensions:
        for file_path in dir_path.rglob(f"*{ext}"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    relative_path = file_path.relative_to(dir_path)
                    code_content.append(f"\n# === {relative_path} ===\n{content}")
            except (IOError, UnicodeDecodeError):
                continue

    full_content = "\n".join(code_content)
    print(f"Total code size: {len(full_content):,} characters")
    print(f"Files analyzed: {len(code_content)}")

    result = rlm.completion(prompt=full_content, root_prompt=question)

    return result.response


# Example with sample code
if __name__ == "__main__":
    sample_code = """
# === app/main.py ===
from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    # WARNING: SQL Injection vulnerability!
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    cursor.execute(query)
    user = cursor.fetchone()

    if user:
        return jsonify({'status': 'success', 'user_id': user[0]})
    return jsonify({'status': 'failed'}), 401

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    # WARNING: Path traversal vulnerability!
    filename = file.filename
    file.save(os.path.join('/uploads', filename))
    return jsonify({'status': 'uploaded'})

@app.route('/execute', methods=['POST'])
def execute():
    # WARNING: Command injection vulnerability!
    cmd = request.form['command']
    result = os.system(cmd)
    return jsonify({'result': result})

# === app/utils.py ===
import hashlib

def hash_password(password):
    # WARNING: Weak hashing (MD5)
    return hashlib.md5(password.encode()).hexdigest()

def validate_email(email):
    # Simple validation
    return '@' in email and '.' in email

# === app/config.py ===
# WARNING: Hardcoded secrets!
DATABASE_URL = "postgresql://admin:password123@localhost/myapp"
SECRET_KEY = "super-secret-key-12345"
API_KEY = "sk-1234567890abcdef"
"""

    # Security analysis
    print("Running security analysis...")
    result = rlm.completion(
        prompt=sample_code,
        root_prompt="""Perform a comprehensive security audit of this code:
1. Identify ALL security vulnerabilities (SQL injection, XSS, etc.)
2. Rate each vulnerability severity (Critical/High/Medium/Low)
3. Provide specific fixes for each issue
4. List any hardcoded secrets found""",
    )

    print("\n" + "=" * 50)
    print("SECURITY ANALYSIS:")
    print("=" * 50)
    print(result.response)

    # Code quality analysis
    print("\n\nRunning code quality analysis...")
    result2 = rlm.completion(
        prompt=sample_code,
        root_prompt="""Review this code for quality issues:
1. Code style and best practices violations
2. Missing error handling
3. Potential bugs
4. Suggestions for improvement""",
    )

    print("\n" + "=" * 50)
    print("CODE QUALITY ANALYSIS:")
    print("=" * 50)
    print(result2.response)
