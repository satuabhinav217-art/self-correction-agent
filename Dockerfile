# 1. Use an official, lightweight Python runtime image
FROM python:3.11-slim

# 2. Set environment variables to optimize Python inside the container
# PYTHONDONTWRITEBYTECODE: Prevents Python from writing .pyc files to disk
# PYTHONUNBUFFERED: Ensures console logs stream to the terminal instantly without lag
# PYTHONPATH: Explicitly registers the app root so absolute imports track perfectly
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Install system level dependencies required for building package wheels if necessary
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 5. Copy only the requirements file first to take advantage of Docker's layer caching
COPY requirements.txt .

# 6. Install Python package dependencies directly into the global container layer
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 7. Copy the rest of your application source files into the container working directory
COPY . .

# 8. Expose both system network ports to allow external host traffic access
# 8000: FastAPI Backend Endpoint Gateway
# 8501: Streamlit Frontend Web Interface Dashboard
EXPOSE 8000 8501

# 9. Set a default fallback command. 
# By default, building and running the container directly will launch your main API backend server.
CMD ["python", "main.py"]