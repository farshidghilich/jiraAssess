# Use Python 3.10 slim image from private registry
FROM nexus.bz91.ir:5443/library/python:3.10-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

# Install curl for health check
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* || true

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN mkdir -p data && \
    PIP_INDEX_URL="https://nexus.bz91.ir/repository/pipy/simple" \
    PIP_TRUSTED_HOST="nexus.bz91.ir" \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create reports directory
RUN mkdir -p reports logs

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

# Expose port
EXPOSE 8000


USER root
RUN mkdir -p data && \
    PIP_INDEX_URL="https://nexus.bz91.ir/repository/pipy/simple" \
    PIP_TRUSTED_HOST="nexus.bz91.ir" \
    pip install --no-cache-dir gunicorn
USER app

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "30", "web_app:app"]
