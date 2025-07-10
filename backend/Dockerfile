FROM python:3.11.7-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
COPY runtime.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directory
RUN mkdir -p data

# Expose port (will be overridden by Render)
EXPOSE 8000

# Start the application with dynamic port
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"] 