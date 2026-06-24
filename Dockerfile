# ── Superstore Dashboard – Production Docker Image ─────────────────────────────
FROM python:3.11-slim

# Keeps Python from generating .pyc files
ENV PYTHONDONTWRITEBYTECODE=1
# Turns off buffering so logs appear immediately
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create necessary directories
RUN mkdir -p logs data/visuals data/processed

# Run the pipeline to build the DB, then start the dashboard via gunicorn
# For development: override CMD with 'python data/scripts/dashboard.py'
EXPOSE 8050

CMD ["sh", "-c", "python run_pipeline.py --skip-analysis --skip-vis && \
     gunicorn 'data.scripts.dashboard:server' \
       --bind 0.0.0.0:8050 \
       --workers 2 \
       --timeout 120 \
       --access-logfile - \
       --error-logfile -"]
