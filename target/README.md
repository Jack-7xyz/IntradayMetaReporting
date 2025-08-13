# Hour Breakdown Models

This directory contains the hour breakdown functionality for analyzing daily spend patterns.

## Files

### `hour_breakdown_builder.py`
- **Purpose**: Builds and updates hour breakdown models every 3 months
- **Usage**: `python hour_breakdown_builder.py`
- **Frequency**: Run quarterly to update models
- **What it does**:
  - Fetches 3 months of historical hourly data for each client
  - Calculates cumulative spend patterns by hour
  - Saves trained models to JSON files in `client_models/`

### `hour_breakdown_viewer.py`
- **Purpose**: Displays saved hour breakdown models in clean table format
- **Usage**: `python hour_breakdown_viewer.py`
- **Frequency**: Run anytime to view current models
- **What it shows**:
  - Tables for each client showing hour buckets (07, 11, 15, 19, 22, 23)
  - Cumulative % of total daily spend
  - Average % spend within each 4-hour bucket
  - Hour column represents the END of each bucket

## Model Files

### `client_models/`
- Contains JSON files with trained models for each client
- Format: `{client_name}_model.json`
- Includes cumulative percentages, timezone, training date, and data points

## Example Output

The viewer displays tables like:
```
Client A | Hour Breakdown Model (Buckets by End Hour)
Timezone: America/New_York | Trained: 2025-08-13T18:18:30.769413 | Data Points: 720
Note: Hour = End of bucket, % Total Spend = avg for bucket (e.g., 07 = avg of hours 04-07)
+--------+----------------+-----------------+
|   Hour | Cumulative %   | % Total Spend   |
+========+================+=================+
|     07 | 21.62%         | 4.65%           |
|     11 | 46.04%         | 6.11%           |
|     15 | 67.58%         | 5.38%           |
|     19 | 88.76%         | 5.29%           |
|     22 | 98.68%         | 3.31%           |
|     23 | 100.00%        | 1.32%           |
+--------+----------------+-----------------+
```

## Workflow

1. **Quarterly**: Run `python hour_breakdown_builder.py` to update models
2. **Daily**: Run `python hour_breakdown_viewer.py` to view current patterns
3. **Analysis**: Use the tables to understand when each client typically spends their budget
