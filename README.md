# Meta Advertising Spend and Revenue Tracker

A Python-based system for tracking Meta advertising performance by hour, comparing spend and ROAS against daily targets, and providing intra-hour target calculations using a machine learning model.

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/meta-advertising-spend-tracker.git
cd meta-advertising-spend-tracker

# Install dependencies
pip install -r requirements.txt

# Run setup script
python setup.py

# Configure your credentials (see Configuration section below)
# Then run your first report
python main.py daily-report
```

## 📋 Features

- **Hourly Data Collection**: Pulls Meta advertising spend and revenue data by hour via API
- **Target Comparison**: Compares actual spend and ROAS against provided daily targets
- **Hour Breakdown Model**: Calculates intra-hour targets based on historical patterns
- **Performance Alerts**: Generates alerts for significant deviations from targets
- **Terminal Output**: Displays results in formatted tables with all requested metrics
- **Multi-Client Support**: Handles multiple clients with different targets and ad accounts

## 📁 Project Structure

```
pacing_report/
├── main.py                 # Main execution script
├── setup.py               # Automated setup script
├── requirements.txt       # Python dependencies
├── docs/                 # Documentation
│   ├── README.md         # Detailed documentation
│   └── GITHUB_DEPLOYMENT.md # Deployment guide
├── templates/            # Configuration templates
│   ├── env_example.txt   # Environment variables template
│   └── config_template.yaml # Configuration template
├── main/                 # Core reporting and execution logic
│   ├── config.py         # Configuration management
│   ├── meta_api.py       # Meta API integration
│   ├── data_processor.py # Data processing and comparison logic
│   ├── output_formatter.py # Terminal table formatting
│   ├── target_loader.py  # Target data loading
│   └── timezone_utils.py # Timezone utilities
└── target/               # Target data and hour breakdown model
    ├── hour_breakdown_builder.py # Hour target calculation model
    ├── hour_breakdown_viewer.py  # Model viewer
    ├── daily_targets_example.csv # Sample targets
    └── README.md         # Target module documentation
```

## ⚙️ Configuration

1. **Run the setup script** (creates all necessary files):
   ```bash
   python setup.py
   ```

2. **Edit `.env` file** with your Meta API credentials:
   ```bash
   META_ACCESS_TOKEN=your_actual_token
   META_APP_ID=your_actual_app_id
   META_APP_SECRET=your_actual_app_secret
   ```

3. **Edit `config.yaml`** with your client information

4. **Edit `target/daily_targets.csv`** with your daily targets

**🔒 Security Note**: All sensitive files are automatically excluded from git to protect your credentials and client data.

## 📊 Usage

The system operates with three separate commands for different frequencies:

### 1. Quarterly Model Training
```bash
python main.py train-models --historical-days 90
```
**When to run:** Once per quarter (every 3 months)

### 2. Monthly Target Updates
```bash
python main.py update-targets --csv-file target/daily_targets.csv
```
**When to run:** Once per month when updating targets

### 3. Daily Performance Reports
```bash
python main.py daily-report --date 2024-01-15
```
**When to run:** Daily at 8PM UK time

### 4. Hour Breakdown Viewer
```bash
cd target && python hour_breakdown_viewer.py
```
**When to run:** Anytime to view current hour breakdown models

## 📖 Documentation

- **[Detailed Documentation](docs/README.md)** - Complete usage guide and API reference
- **[GitHub Deployment Guide](docs/GITHUB_DEPLOYMENT.md)** - How to deploy this project publicly

## 🔧 API Requirements

To use this system, you need:

1. **Meta Marketing API Access**:
   - Facebook App ID and Secret
   - Access Token with ads_read permissions
   - Ad Account IDs for each client

2. **Required Permissions**:
   - `ads_read` - Read advertising data
   - `ads_management` - Access to ad accounts

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for internal use. Please ensure compliance with Meta's API terms of service.
