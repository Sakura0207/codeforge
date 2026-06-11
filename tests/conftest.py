"""Global test configuration — sets required env vars before any test runs."""

import os

# Set required config values for all tests
os.environ.setdefault("CODEFORGE_API_KEY", "sk-test-placeholder")
