# Environment Configuration for Mitra

This file provides instructions for configuring the environment variables required for Mitra's Voice Integration module.

## Required Environment Variables

Create a `.env` file in the project root with the following variables:

```
# Google Cloud API Credentials
# Base64 encoded service account credentials JSON
MITRA_GOOGLE_CREDENTIALS="{\"type\":\"service_account\",\"project_id\":\"your-project-id\",\"private_key_id\":\"key-id\",\"private_key\":\"-----BEGIN PRIVATE KEY-----\\n...\\n-----END PRIVATE KEY-----\\n\",\"client_email\":\"service-account@project.iam.gserviceaccount.com\",\"client_id\":\"client-id\",\"auth_uri\":\"https://accounts.google.com/o/oauth2/auth\",\"token_uri\":\"https://oauth2.googleapis.com/token\",\"auth_provider_x509_cert_url\":\"https://www.googleapis.com/oauth2/v1/certs\",\"client_x509_cert_url\":\"https://www.googleapis.com/robot/v1/metadata/x509/service-account%40project.iam.gserviceaccount.com\"}"

# Optional: Google Cloud API Key 
GEMINI_API_KEY=your_gemini_api_key

# Voice Integration Settings
MITRA_VOICE_ENABLED=true
MITRA_VOICE_DEFAULT_LANGUAGE=en-US

# Security Settings
MITRA_JWT_SECRET=your_jwt_secret_key
```

## Converting key.json to Environment Variable

If you already have a `key.json` file, you can convert it to the environment variable format using this Python script:

```python
import json
import base64

# Read the key.json file
with open('key.json', 'r') as f:
    key_data = json.load(f)

# Convert to JSON string
key_json = json.dumps(key_data)

print(f"MITRA_GOOGLE_CREDENTIALS='{key_json}'")
```

## Setting up Environment Variables

### Windows

```powershell
# PowerShell
$env:MITRA_GOOGLE_CREDENTIALS='{"type":"service_account",...}'
$env:GEMINI_API_KEY='your_gemini_api_key'
```

### Linux/MacOS

```bash
# Bash
export MITRA_GOOGLE_CREDENTIALS='{"type":"service_account",...}'
export GEMINI_API_KEY='your_gemini_api_key'
```

## Security Precautions

1. Never commit `.env` files or `key.json` files to version control
2. Make sure `.env` and `*.json` credential files are in `.gitignore`
3. For production, use a secure secrets management system
4. Rotate API keys and credentials regularly

## Verifying Configuration

Run the test script to verify your credentials are configured correctly:

```bash
python test_credentials.py
```
