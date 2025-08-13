"""
Target loader for reading daily targets from CSV files.
"""
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Optional


class TargetLoader:
    """Load daily targets from CSV files."""
    
    def __init__(self, csv_path: str = "target/daily_targets.csv"):
        """Initialize target loader."""
        self.csv_path = csv_path
        self.targets_df = None
        self._load_targets()
    
    def _load_targets(self):
        """Load targets from CSV file."""
        try:
            self.targets_df = pd.read_csv(self.csv_path)
            # Convert date column to datetime
            self.targets_df['date'] = pd.to_datetime(self.targets_df['date'])
            
            # Clean and convert spend targets (remove commas and convert to float)
            self.targets_df['daily_spend_target'] = self.targets_df['daily_spend_target'].astype(str).str.replace(',', '').astype(float)
            
            # Convert ROAS targets to float
            self.targets_df['daily_roas_target'] = self.targets_df['daily_roas_target'].astype(float)
            
            print(f"✅ Loaded {len(self.targets_df)} target records from {self.csv_path}")
        except Exception as e:
            print(f"❌ Error loading targets: {e}")
            self.targets_df = pd.DataFrame()
    
    def get_targets_for_date(self, date: str, client_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get targets for a specific date and optionally a specific client.
        
        Args:
            date: Date in YYYY-MM-DD format
            client_name: Optional client name to filter by
            
        Returns:
            List of target dictionaries
        """
        if self.targets_df is None or self.targets_df.empty:
            return []
        
        # Convert date string to datetime
        target_date = pd.to_datetime(date)
        
        # Filter by date
        date_filter = self.targets_df['date'] == target_date
        filtered_df = self.targets_df[date_filter]
        
        # Filter by client if specified
        if client_name:
            client_filter = filtered_df['client_name'] == client_name
            filtered_df = filtered_df[client_filter]
        
        # Convert to list of dictionaries
        targets = []
        for _, row in filtered_df.iterrows():
            target = {
                'date': row['date'].strftime('%Y-%m-%d'),
                'client_name': row['client_name'],
                'daily_spend_target': float(row['daily_spend_target']),
                'daily_roas_target': float(row['daily_roas_target'])
            }
            targets.append(target)
        
        return targets
    
    def get_all_targets(self) -> List[Dict[str, Any]]:
        """Get all targets from the CSV file."""
        if self.targets_df is None or self.targets_df.empty:
            return []
        
        targets = []
        for _, row in self.targets_df.iterrows():
            target = {
                'date': row['date'].strftime('%Y-%m-%d'),
                'client_name': row['client_name'],
                'daily_spend_target': float(row['daily_spend_target']),
                'daily_roas_target': float(row['daily_roas_target'])
            }
            targets.append(target)
        
        return targets
    
    def get_available_dates(self) -> List[str]:
        """Get list of available dates in the CSV."""
        if self.targets_df is None or self.targets_df.empty:
            return []
        
        return sorted(self.targets_df['date'].dt.strftime('%Y-%m-%d').unique().tolist())
    
    def get_available_clients(self) -> List[str]:
        """Get list of available clients in the CSV."""
        if self.targets_df is None or self.targets_df.empty:
            return []
        
        return sorted(self.targets_df['client_name'].unique().tolist())
    
    def validate_targets(self) -> List[str]:
        """
        Validate targets in the CSV file.
        
        Returns:
            List of validation error messages
        """
        errors = []
        
        if self.targets_df is None or self.targets_df.empty:
            errors.append("No targets found in CSV file")
            return errors
        
        # Check for required columns
        required_columns = ['date', 'client_name', 'daily_spend_target', 'daily_roas_target']
        missing_columns = [col for col in required_columns if col not in self.targets_df.columns]
        if missing_columns:
            errors.append(f"Missing required columns: {missing_columns}")
        
        # Check for negative values
        if 'daily_spend_target' in self.targets_df.columns:
            negative_spend = self.targets_df[self.targets_df['daily_spend_target'] < 0]
            if not negative_spend.empty:
                errors.append(f"Found {len(negative_spend)} records with negative spend targets")
        
        if 'daily_roas_target' in self.targets_df.columns:
            negative_roas = self.targets_df[self.targets_df['daily_roas_target'] < 0]
            if not negative_roas.empty:
                errors.append(f"Found {len(negative_roas)} records with negative ROAS targets")
        
        return errors
