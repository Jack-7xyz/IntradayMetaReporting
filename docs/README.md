# Meta Advertising Spend and Revenue Tracker

A Python-based system for tracking Meta advertising performance by hour, comparing spend and ROAS against daily targets, and providing intra-hour target calculations using a machine learning model.

## Features

- **Hourly Data Collection**: Pulls Meta advertising spend and revenue data by hour via API
- **Target Comparison**: Compares actual spend and ROAS against provided daily targets
- **Hour Breakdown Model**: Calculates intra-hour targets based on historical patterns
- **Performance Alerts**: Generates alerts for significant deviations from targets
- **Terminal Output**: Displays results in formatted tables with all requested metrics
- **Multi-Client Support**: Handles multiple clients with different targets and ad accounts

## Project Structure

```
pacing_report/
├── main.py                 # Main execution script
├── config.yaml            # Configuration file (API tokens, client settings)
├── requirements.txt       # Python dependencies
├── setup.py              # Automated setup script
├── docs/                 # Documentation
│   ├── README.md         # This file
│   └── GITHUB_DEPLOYMENT.md # Deployment guide
├── templates/            # Configuration templates
│   ├── env_example.txt   # Environment variables template
│   └── config_template.yaml # Configuration template
├── main/                 # Core reporting and execution logic
│   ├── __init__.py
│   ├── config.py         # Configuration management
│   ├── meta_api.py       # Meta API integration
│   ├── data_processor.py # Data processing and comparison logic
│   ├── output_formatter.py # Terminal table formatting
│   ├── target_loader.py  # Target data loading
│   └── timezone_utils.py # Timezone utilities
└── target/               # Target data and hour breakdown model
    ├── __init__.py
    ├── hour_breakdown_builder.py # Hour target calculation model
    ├── hour_breakdown_viewer.py  # Model viewer
    ├── daily_targets_example.csv # Sample targets
    └── README.md         # Target module documentation
```

## Installation

1. **Clone or create the project directory**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the setup script**:
   ```bash
   python setup.py
   ```

## Configuration

1. **Copy environment template**:
   ```bash
   cp templates/env_example.txt .env.example
   cp .env.example .env
   ```

2. **Edit `.env` file** with your actual values:
   ```bash
   META_ACCESS_TOKEN=your_actual_token
   META_APP_ID=your_actual_app_id
   META_APP_SECRET=your_actual_app_secret
   ```

3. **Create your targets CSV**:
   ```bash
   cp target/daily_targets_example.csv target/daily_targets.csv
   # Edit with your actual client data
   ```

4. **Update config_template.yaml** with your client information and rename to `config.yaml`

**Note**: The actual `config.yaml` and `target/daily_targets.csv` files are ignored by git to protect sensitive information.

## Usage

The system operates with three separate commands for different frequencies:

### 1. Quarterly Model Training

Train hour breakdown models for all clients using 3 months of historical data:
```bash
python main.py train-models --historical-days 90
```

**When to run:** Once per quarter (every 3 months)

### 2. Monthly Target Updates

Update daily targets from CSV file:
```bash
python main.py update-targets --csv-file target/daily_targets.csv
```

**When to run:** Once per month when updating targets

### 3. Daily Performance Reports

Run daily performance report for all clients:
```bash
python main.py daily-report --date 2024-01-15
```

**When to run:** Daily at 8PM UK time

### Command Help

Get help for any command:
```bash
python main.py --help
python main.py train-models --help
python main.py update-targets --help
python main.py daily-report --help
```

## Output Format

The system outputs a comprehensive report including:

1. **Daily Performance Summary**: Total spend, revenue, ROAS, and percentage to targets
2. **Hour Breakdown Model Info**: Model confidence and daily target
3. **Hourly Performance Table** with columns:
   - Client Name
   - Time of Day
   - Target Spend
   - Actual Spend
   - Spend % to Target
   - Target ROAS
   - Actual ROAS
   - ROAS % to Target
4. **Performance Alerts**: Warnings for significant deviations

## Hour Breakdown Model

The hour breakdown model calculates cumulative spend targets by hour based on:

- **3 months of historical Meta spend data** by hour breakdown
- **Cumulative percentage patterns** (e.g., 50% of daily spend should occur by 8PM)
- **Daily targets provided via CSV input** (not predicted by the model)

**Example**: If historical data shows that 50% of daily spend typically occurs by 8PM, and the daily target is $1000, then the 8PM cumulative target would be $500.

The model focuses on understanding spend distribution patterns, not predicting daily targets.

## API Requirements

To use this system, you need:

1. **Meta Marketing API Access**:
   - Facebook App ID and Secret
   - Access Token with ads_read permissions
   - Ad Account IDs for each client

2. **Required Permissions**:
   - `ads_read` - Read advertising data
   - `ads_management` - Access to ad accounts

## Future Enhancements

- **Shopify Integration**: Add intra-hour revenue tracking from Shopify API
- **Advanced Modeling**: Implement more sophisticated hour breakdown algorithms
- **Real-time Monitoring**: Add continuous monitoring capabilities
- **Dashboard**: Web-based dashboard for visualization
- **Automated Alerts**: Email/Slack notifications for performance issues

## Error Handling

The system includes comprehensive error handling for:
- API connection issues
- Missing or invalid configuration
- No data available for specified dates
- Invalid API credentials

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for internal use. Please ensure compliance with Meta's API terms of service.
