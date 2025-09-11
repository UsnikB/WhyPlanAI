FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Expose the port Cloud Run expects
EXPOSE 8080

# Set environment variable for Flask to listen on all interfaces
ENV FLASK_RUN_HOST=0.0.0.0

# Run the Flask app
CMD ["python", "main.py"]