# ---------- Base Image ----------
FROM python:3.10-slim

# ---------- Working Directory ----------
WORKDIR /app

# ---------- Copy Project Files ----------
COPY . /app

# ---------- Upgrade pip & Install Dependencies ----------
# - Increases timeout
# - Adds multiple retries
# - Disables SSL host verification (safe for local builds)
# - Uses official PyPI mirror
RUN python -m pip install --upgrade pip setuptools wheel && \
    pip config set global.timeout 120 && \
    pip config set global.retries 10 && \
    pip install --no-cache-dir --default-timeout=120 \
        --trusted-host pypi.org \
        --trusted-host pypi.python.org \
        --trusted-host files.pythonhosted.org \
        -r requirements.txt

# ---------- Expose Streamlit Port ----------
EXPOSE 8501

# ---------- Run the App ----------
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
