# GitHub Deployment Guide

This guide will help you deploy the Meta Advertising Spend Tracker to GitHub as a public repository while keeping sensitive information secure.

## 🔒 Security Overview

The following sensitive information has been secured:

- **Meta API Credentials**: Moved to environment variables
- **Client Names**: Replaced with generic placeholders
- **Ad Account IDs**: Replaced with example IDs
- **Daily Targets**: Moved to ignored CSV files

## 📋 Pre-Deployment Checklist

### ✅ Files Created for Security
- [x] `.gitignore` - Excludes sensitive files
- [x] `templates/env_example.txt` - Environment variables template
- [x] `templates/config_template.yaml` - Configuration template
- [x] `target/daily_targets_example.csv` - Sample targets
- [x] `setup.py` - Automated setup script
- [x] Updated `main/config.py` - Environment variable support
- [x] Updated `requirements.txt` - Added python-dotenv

### ✅ Files That Will Be Ignored
- `.env` - Your actual environment variables
- `config.yaml` - Your actual configuration
- `target/daily_targets.csv` - Your actual targets
- `target/client_models/` - Trained model files

## 🚀 Deployment Steps

### 1. Initialize Git Repository
```bash
git init
git add .
git commit -m "Initial commit: Meta Advertising Spend Tracker"
```

### 2. Create GitHub Repository
1. Go to GitHub.com
2. Click "New repository"
3. Name it: `meta-advertising-spend-tracker`
4. Make it **Public**
5. Don't initialize with README (we already have one)
6. Click "Create repository"

### 3. Push to GitHub
```bash
git remote add origin https://github.com/YOUR_USERNAME/meta-advertising-spend-tracker.git
git branch -M main
git push -u origin main
```

### 4. Verify Security
Check that these files are **NOT** in your GitHub repository:
- `.env`
- `config.yaml` (with real credentials)
- `target/daily_targets.csv` (with real client data)
- `target/client_models/`

## 🔧 For Daily Use After Deployment

### Local Setup (After Cloning)
```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/meta-advertising-spend-tracker.git
cd meta-advertising-spend-tracker

# Run setup script
python setup.py

# Install dependencies
pip install -r requirements.txt

# Edit configuration files with your real data
# 1. Edit .env with your Meta API credentials
# 2. Edit config.yaml with your client information
# 3. Edit target/daily_targets.csv with your targets
```

### Daily Workflow
```bash
# Quarterly: Train models
python main.py train-models

# Monthly: Update targets
python main.py update-targets

# Daily: Run reports
python main.py daily-report

# View hour breakdown models
cd target && python hour_breakdown_viewer.py
```

## 📝 Repository Description

Add this description to your GitHub repository:

```
Meta Advertising Spend Tracker - A Python-based system for tracking Meta advertising performance by hour, comparing spend and ROAS against daily targets, and providing intra-hour target calculations using machine learning models.

Features:
- Hourly data collection from Meta API
- Multi-client support with timezone handling
- Daily target comparison and alerts
- Hour breakdown models for spend optimization
- Terminal-based reporting with formatted tables

Perfect for agencies and advertisers who need detailed hourly performance tracking and optimization insights.
```

## 🏷️ Repository Tags

Add these topics to your repository:
- `meta-api`
- `facebook-ads`
- `advertising`
- `performance-tracking`
- `python`
- `data-analysis`
- `machine-learning`
- `hourly-analytics`

## 📊 GitHub Features to Enable

1. **Issues**: Enable for bug reports and feature requests
2. **Discussions**: Enable for community questions
3. **Wiki**: Consider adding detailed usage documentation
4. **Actions**: Consider adding CI/CD for testing

## 🔄 Ongoing Maintenance

### Regular Tasks
- **Quarterly**: Update hour breakdown models
- **Monthly**: Update daily targets
- **Weekly**: Review and respond to issues
- **As needed**: Update dependencies in requirements.txt

### Security Updates
- Regularly rotate Meta API tokens
- Keep dependencies updated
- Monitor for security vulnerabilities

## 🎯 Success Metrics

Your repository is ready for public use when:
- [ ] All sensitive data is excluded from git
- [ ] Setup script works for new users
- [ ] README provides clear instructions
- [ ] Example files are properly templated
- [ ] Environment variables are working
- [ ] All functionality works with placeholder data

## 🆘 Troubleshooting

### Common Issues
1. **Import errors**: Make sure you're in the right directory
2. **Config not found**: Run `python setup.py` first
3. **API errors**: Check your `.env` file credentials
4. **Target errors**: Verify your CSV file format

### Getting Help
- Check the README.md for detailed instructions
- Review the setup.py script for configuration steps
- Ensure all dependencies are installed: `pip install -r requirements.txt`

---

**🎉 Congratulations!** Your Meta Advertising Spend Tracker is now ready for public GitHub deployment while keeping all sensitive information secure.
