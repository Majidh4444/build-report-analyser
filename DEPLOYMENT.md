# 🚀 Deployment Guide

## Complete Setup Instructions

This guide will help you deploy the Report Analyser from scratch.

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS, or Linux
- **Python**: Version 3.10 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: 500MB free space
- **Internet**: Required for LLM API calls

### Required Accounts
- **OpenRouter Account**: For LLM access
  - Sign up at: https://openrouter.ai/
  - Get API key from: https://openrouter.ai/keys

## Installation Steps

### Step 1: Extract the Project

**Windows**:
```cmd
# Extract the tar.gz file using 7-Zip or WinRAR
# Or use PowerShell:
tar -xzf report-analyser_complete.tar.gz
cd report-analyser
```

**macOS/Linux**:
```bash
tar -xzf report-analyser_complete.tar.gz
cd report-analyser
```

### Step 2: Set Up Python Environment

**Option A: Using Virtual Environment (Recommended)**

Windows:
```cmd
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Option B: Using Conda**

```bash
conda create -n report-analyser python=3.10
conda activate report-analyser
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected installation time**: 2-3 minutes

**Verify installation**:
```bash
pip list | grep -E "streamlit|langchain|pandas"
```

You should see:
```
langchain            0.1.0
langchain-core       0.1.10
langchain-openai     0.0.2
langgraph            0.0.20
pandas               2.1.4
streamlit            1.30.0
```

### Step 4: Configure Environment

1. **Copy the template**:
```bash
cp .env.example .env
```

2. **Edit the .env file**:

**Windows**:
```cmd
notepad .env
```

**macOS**:
```bash
open .env
```

**Linux**:
```bash
nano .env
# or
vi .env
```

3. **Add your API key**:
```
OPENROUTER_API_KEY=sk-or-v1-YOUR_ACTUAL_KEY_HERE
MODEL_NAME=anthropic/claude-3.5-sonnet
TEMPERATURE=0.1
```

**Important**: Replace `YOUR_ACTUAL_KEY_HERE` with your real OpenRouter API key!

### Step 5: Test the Setup

Run the component tests:
```bash
python test_components.py
```

**Expected output**:
```
====================================================================
📊 REPORT ANALYSER - COMPONENT TESTS
====================================================================

====================================================================
TEST 1: Parsing a Smoke Test Report
====================================================================

✅ Report parsed successfully!
...
====================================================================
✅ ALL TESTS COMPLETED
====================================================================
```

If tests pass, you're ready to go! 🎉

### Step 6: Launch the Application

```bash
streamlit run app/streamlit_app.py
```

**Expected output**:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.1.X:8501
```

The app will automatically open in your default browser!

## Configuration Options

### LLM Model Selection

In `.env`, you can choose different models:

```bash
# Best performance (recommended)
MODEL_NAME=anthropic/claude-3.5-sonnet

# Faster, lower cost
MODEL_NAME=anthropic/claude-3-haiku

# Maximum capability (slower, more expensive)
MODEL_NAME=anthropic/claude-3-opus

# Alternative provider
MODEL_NAME=openai/gpt-4-turbo
```

### Temperature Settings

```bash
# Very focused (best for test analysis)
TEMPERATURE=0.0

# Balanced (default)
TEMPERATURE=0.1

# More creative (not recommended for test reports)
TEMPERATURE=0.7
```

## Deployment Options

### Option 1: Local Desktop (Simplest)

**Best for**: Individual use, team leads

**Setup**:
1. Follow installation steps above
2. Run `streamlit run app/streamlit_app.py`
3. Use on your local machine

**Pros**:
- ✅ Easy to set up
- ✅ No server needed
- ✅ Full control

**Cons**:
- ❌ Not accessible to team
- ❌ Runs only when you run it

### Option 2: Shared Network Server

**Best for**: Team access, centralized deployment

**Requirements**:
- Dedicated server or VM
- Python 3.10+
- Network accessibility

**Setup**:
1. Install on server
2. Configure firewall to allow port 8501
3. Run with external access:
```bash
streamlit run app/streamlit_app.py --server.address 0.0.0.0
```

**Access**: `http://server-ip:8501`

**Pros**:
- ✅ Team can access
- ✅ Centralized data
- ✅ Always running

**Cons**:
- ❌ Requires server setup
- ❌ Need to manage access

### Option 3: Cloud Deployment

**Best for**: Remote teams, production use

#### Streamlit Cloud (Easiest)

1. Push code to GitHub
2. Sign up at https://streamlit.io/cloud
3. Connect your GitHub repo
4. Add secrets (API key)
5. Deploy!

**Pros**:
- ✅ Free tier available
- ✅ Easy deployment
- ✅ Automatic updates
- ✅ HTTPS included

#### AWS/Azure/GCP

Use Docker for containerized deployment:

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address", "0.0.0.0"]
```

Build and run:
```bash
docker build -t report-analyser .
docker run -p 8501:8501 -e OPENROUTER_API_KEY=your_key report-analyser
```

## Production Considerations

### Security

**Protect Your API Key**:
- ✅ Use environment variables (not hardcoded)
- ✅ Never commit `.env` to git
- ✅ Rotate keys regularly
- ✅ Use different keys for dev/prod

**Access Control**:
- Set up authentication if deploying to team
- Use VPN for network server deployment
- Implement IP whitelisting if needed

### Performance

**Optimize for Speed**:
```python
# In .env
TEMPERATURE=0.0  # Faster responses
```

**Caching**:
- Streamlit automatically caches some operations
- Clear cache if experiencing issues: `Ctrl+Shift+R` in browser

### Monitoring

**Track Usage**:
- OpenRouter dashboard shows API usage
- Monitor costs and rate limits
- Set up budget alerts

**Error Logging**:
- Check terminal output for errors
- Save logs for troubleshooting:
```bash
streamlit run app/streamlit_app.py > app.log 2>&1
```

### Backups

**Important Data to Backup**:
1. Generated PDF reports
2. PowerPoint presentations
3. Configuration files
4. Custom modifications

**Backup Script** (Linux/Mac):
```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d)
BACKUP_DIR="/path/to/backups"

# Create backup
tar -czf "$BACKUP_DIR/smoke_analyzer_$DATE.tar.gz" \
    outputs/ \
    .env \
    custom_modifications/

echo "Backup created: smoke_analyzer_$DATE.tar.gz"
```

## Troubleshooting Deployment

### "Port 8501 already in use"

```bash
# Find and kill process using port 8501
# Linux/Mac:
lsof -ti:8501 | xargs kill -9

# Windows:
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

### "Module not found" errors

```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

### "Connection refused" errors

**Check**:
1. Is the app running?
2. Is firewall blocking port 8501?
3. Is the correct IP/hostname used?

**Fix**:
```bash
# Allow port in firewall (Linux)
sudo ufw allow 8501

# Windows: Add firewall rule in Windows Defender
```

### "API rate limit exceeded"

**Solutions**:
1. Wait for rate limit to reset
2. Upgrade OpenRouter plan
3. Switch to different API key
4. Reduce concurrent usage

## Updating the Application

### To Update Code

```bash
# Stop the app (Ctrl+C in terminal)

# Pull new changes (if using git)
git pull

# Or extract new version
tar -xzf report-analyser_v2.tar.gz

# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Restart app
streamlit run app/streamlit_app.py
```

### To Update Dependencies

```bash
# Check for outdated packages
pip list --outdated

# Update specific package
pip install package_name --upgrade

# Update all (caution!)
pip install -r requirements.txt --upgrade
```

## Running as a Service

### Linux (systemd)

Create `/etc/systemd/system/smoke-analyzer.service`:

```ini
[Unit]
Description=Report Analyser
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/report-analyser
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run app/streamlit_app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable smoke-analyzer
sudo systemctl start smoke-analyzer
sudo systemctl status smoke-analyzer
```

### Windows (Service)

Use NSSM (Non-Sucking Service Manager):

```cmd
# Install NSSM
# Download from https://nssm.cc/

# Install service
nssm install SmokeAnalyzer "C:\path\to\venv\Scripts\streamlit.exe" "run app/streamlit_app.py"
nssm set SmokeAnalyzer AppDirectory "C:\path\to\report-analyser"

# Start service
nssm start SmokeAnalyzer
```

## Health Checks

Create a monitoring script `health_check.py`:

```python
import requests
import sys

try:
    response = requests.get("http://localhost:8501", timeout=5)
    if response.status_code == 200:
        print("✅ Application is healthy")
        sys.exit(0)
    else:
        print(f"⚠️ Unexpected status: {response.status_code}")
        sys.exit(1)
except Exception as e:
    print(f"❌ Health check failed: {str(e)}")
    sys.exit(1)
```

Run periodically:
```bash
# Add to crontab (Linux)
*/5 * * * * /path/to/venv/bin/python /path/to/health_check.py
```

## Post-Deployment Checklist

- [ ] Application starts successfully
- [ ] API key is configured and working
- [ ] Can upload Excel files
- [ ] Reports generate correctly
- [ ] Charts display properly
- [ ] PDF downloads work
- [ ] PowerPoint downloads work
- [ ] Team can access (if deployed to network)
- [ ] Backups configured
- [ ] Monitoring set up
- [ ] Documentation accessible

## Support and Maintenance

### Regular Maintenance Tasks

**Weekly**:
- [ ] Clear `temp_uploads/` directory
- [ ] Review `outputs/` for disk space
- [ ] Check error logs

**Monthly**:
- [ ] Update dependencies
- [ ] Review API usage and costs
- [ ] Backup important reports
- [ ] Clean up old generated files

**Quarterly**:
- [ ] Review and optimize prompts
- [ ] Update documentation
- [ ] Gather user feedback
- [ ] Plan improvements

## Success Metrics

Track these to measure deployment success:

- **Usage**: Reports generated per day
- **Performance**: Average analysis time
- **Reliability**: Uptime percentage
- **Cost**: API usage and expenses
- **Satisfaction**: User feedback

## Next Steps

After successful deployment:

1. ✅ Train your team (see USER_GUIDE.md)
2. ✅ Set up backup schedule
3. ✅ Configure monitoring
4. ✅ Document your specific workflow
5. ✅ Gather feedback and iterate

Congratulations on your deployment! 🎉
