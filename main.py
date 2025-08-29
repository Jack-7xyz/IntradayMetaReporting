#!/usr/bin/env python3
"""
Main execution script for Meta advertising spend and revenue tracking system.
"""
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add main and target directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'main'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'target'))

from main.config import Config
from main.meta_api import MetaAPIClient
from main.data_processor import DataProcessor
from main.output_formatter import OutputFormatter
from main.target_loader import TargetLoader
from target.hour_breakdown_builder import HourBreakdownModel


class MetaAdvertisingTracker:
    """Main class for tracking Meta advertising performance."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the tracking system."""
        self.config = Config(config_path)
        self.target_loader = TargetLoader()
        self.hour_model = HourBreakdownModel()
        self.output_formatter = OutputFormatter(
            table_format=self.config.output_settings.get('table_format', 'grid'),
            decimal_places=self.config.output_settings.get('decimal_places', 2)
        )
    
    def _get_meta_client_for_client(self, client: Dict[str, Any]) -> MetaAPIClient:
        """Get Meta API client for a specific client."""
        # Get client-specific API credentials or fallback to agency credentials
        api_creds = self.config.get_client_api_credentials(client)
        
        return MetaAPIClient(
            access_token=api_creds['access_token'],
            app_id=api_creds['app_id'],
            app_secret=api_creds['app_secret']
        )
    
    def _get_daily_7day_click_roas(self, date: str) -> float:
        """Get the daily 7-day click ROAS for the first client."""
        try:
            if not self.config.clients:
                return 0.0
            
            client = self.config.clients[0]  # Use first client
            meta_client = self._get_meta_client_for_client(client)
            ad_account_id = client['ad_account_id']
            
            # Get daily data without breakdowns to get the 7-day click ROAS
            daily_data = meta_client.get_daily_cumulative_data(ad_account_id, date)
            
            if daily_data and 'cumulative_roas' in daily_data:
                return daily_data['cumulative_roas']
            
            return 0.0
            
        except Exception as e:
            print(f"❌ Error getting daily 7-day click ROAS: {e}")
            return 0.0
    
    def train_models_quarterly(self, historical_days: int = 90) -> Dict[str, Any]:
        """
        Train hour breakdown models for all clients using 3 months of historical data.
        This should be run once per quarter.
        
        Args:
            historical_days: Number of days of historical data to use (default: 90 days)
            
        Returns:
            Training results for all clients
        """
        print(f"🔄 Training hour breakdown models for all clients using {historical_days} days of data...")
        
        def get_historical_data_for_client(client):
            """Get historical data for a specific client."""
            meta_client = self._get_meta_client_for_client(client)
            ad_account_id = client['ad_account_id']
            
            historical_data = []
            
            # Collect historical data
            for i in range(historical_days):
                date = (datetime.now() - timedelta(days=i+1)).strftime('%Y-%m-%d')
                
                try:
                    cumulative_data = meta_client.get_cumulative_hourly_data(ad_account_id, date)
                    if cumulative_data:
                        historical_data.extend(cumulative_data)
                except Exception as e:
                    print(f"⚠️  Could not collect data for {client['name']} on {date}: {e}")
                    continue
            
            return historical_data
        
        # Train models for all clients
        results = self.hour_model.train_all_client_models(
            self.config.clients, 
            get_historical_data_for_client
        )
        
        print(f"✅ Model training completed for {len(results)} clients")
        return results
    
    def update_targets_monthly(self, csv_file: str = "target/daily_targets.csv") -> Dict[str, Any]:
        """
        Update daily targets from CSV file.
        This should be run once per month.
        
        Args:
            csv_file: Path to CSV file with daily targets
            
        Returns:
            Validation results
        """
        print(f"📊 Updating daily targets from {csv_file}...")
        
        # Validate targets
        errors = self.target_loader.validate_targets()
        
        if errors:
            print("❌ Target validation errors:")
            for error in errors:
                print(f"  - {error}")
            return {'status': 'error', 'errors': errors}
        
        # Get available dates and clients
        available_dates = self.target_loader.get_available_dates()
        available_clients = self.target_loader.get_available_clients()
        
        print(f"✅ Targets loaded successfully")
        print(f"  - Available dates: {len(available_dates)}")
        print(f"  - Available clients: {available_clients}")
        
        return {
            'status': 'success',
            'available_dates': available_dates,
            'available_clients': available_clients
        }
    
    def run_daily_report(self, date: str = None) -> str:
        """
        Run daily performance report for all clients.
        This should be run daily at 8PM UK time.
        
        Args:
            date: Date to analyze (YYYY-MM-DD format). Defaults to today.
            
        Returns:
            Formatted report string
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        print(f"🔍 Running daily performance report for {date}...")
        
        # Get targets for this date (can be empty list if no targets found)
        targets = self.target_loader.get_targets_for_date(date) or []
        
        def get_meta_data_for_client(client, target_date):
            """Get Meta data for a specific client and date."""
            meta_client = self._get_meta_client_for_client(client)
            ad_account_id = client['ad_account_id']
            
            try:
                return meta_client.get_hourly_data(ad_account_id, target_date)
            except Exception as e:
                print(f"❌ Error getting data for {client['name']}: {e}")
                return []
        
        # Process each client separately and generate simple reports
        all_reports = []
        
        for client in self.config.clients:
            client_name = client['name']
            
            # Get target for this client and date (default to 0 if not found)
            client_target = next((t for t in targets if t['client_name'] == client_name), None)
            daily_spend_target = client_target['daily_spend_target'] if client_target else 0
            daily_roas_target = client_target['daily_roas_target'] if client_target else 0
            
            # Process this client's data
            try:
                hourly_data = get_meta_data_for_client(client, date)
                
                if hourly_data:
                    # Process client data using the hour breakdown model (unified approach)
                    client_processed_data = self.hour_model._process_client_data(
                        client_name,
                        self.hour_model.timezone_utils.get_client_timezone(client),
                        hourly_data,
                        daily_spend_target,
                        daily_roas_target,
                        date
                    )
                    
                    # Generate simple report for this client (unified approach)
                    client_report = self.output_formatter.format_simple_report(
                        client_processed_data,
                        client_name,
                        date
                    )
                    
                    all_reports.append(client_report)
                    
            except Exception as e:
                print(f"❌ Error processing {client_name}: {e}")
                continue
        
        if not all_reports:
            return f"No data available for {date}"
        
        # Combine all client reports
        return "\n\n".join(all_reports)
    
    def run_current_time_report(self, date: str = None) -> str:
        """
        Run current time performance report for all clients.
        This shows performance up to the current hour in each client's timezone.
        
        Args:
            date: Date to analyze (YYYY-MM-DD format). Defaults to today.
            
        Returns:
            Formatted report string
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        print(f"🔍 Running current time performance report for {date}...")
        
        # Get targets for this date (can be empty list if no targets found)
        targets = self.target_loader.get_targets_for_date(date) or []
        
        def get_meta_data_for_client(client, target_date):
            """Get Meta data for a specific client and date."""
            meta_client = self._get_meta_client_for_client(client)
            ad_account_id = client['ad_account_id']
            
            try:
                return meta_client.get_hourly_data(ad_account_id, target_date)
            except Exception as e:
                print(f"❌ Error getting data for {client['name']}: {e}")
                return []
        
        # Process each client separately and generate simple reports
        all_reports = []
        
        for client in self.config.clients:
            client_name = client['name']
            
            # Get target for this client and date (default to 0 if not found)
            client_target = next((t for t in targets if t['client_name'] == client_name), None)
            daily_spend_target = client_target['daily_spend_target'] if client_target else 0
            daily_roas_target = client_target['daily_roas_target'] if client_target else 0
            
            # Process this client's data
            try:
                hourly_data = get_meta_data_for_client(client, date)
                
                if hourly_data:
                    # Process client data using the hour breakdown model for current time (unified approach)
                    client_processed_data = self.hour_model._process_client_data_current_time(
                        client_name,
                        self.hour_model.timezone_utils.get_client_timezone(client),
                        hourly_data,
                        daily_spend_target,
                        daily_roas_target,
                        date
                    )
                    
                    # Generate simple report for this client (unified approach)
                    client_report = self.output_formatter.format_simple_report(
                        client_processed_data,
                        client_name,
                        date
                    )
                    
                    all_reports.append(client_report)
                    
            except Exception as e:
                print(f"❌ Error processing {client_name}: {e}")
                continue
        
        if not all_reports:
            return f"No data available for {date}"
        
        # Combine all client reports
        return "\n\n".join(all_reports)


def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Meta Advertising Performance Tracker')
    
    # Create subparsers for different operations
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Quarterly model training
    train_parser = subparsers.add_parser('train-models', help='Train hour breakdown models (quarterly)')
    train_parser.add_argument('--historical-days', type=int, default=90, help='Days of historical data (default: 90)')
    
    # Monthly target updates
    targets_parser = subparsers.add_parser('update-targets', help='Update daily targets from CSV (monthly)')
    targets_parser.add_argument('--csv-file', type=str, default='target/daily_targets.csv', help='Path to CSV file')
    
    # Daily reporting
    report_parser = subparsers.add_parser('daily-report', help='Run daily performance report (daily)')
    report_parser.add_argument('--date', type=str, help='Date to analyze (YYYY-MM-DD format, defaults to today)')
    report_parser.add_argument('--current-time', action='store_true', help='Run report for current time instead of end-of-day')
    
    args = parser.parse_args()
    
    try:
        # Initialize tracker
        tracker = MetaAdvertisingTracker()
        
        if args.command == 'train-models':
            # Train models quarterly
            print("🔄 Quarterly Model Training")
            print("=" * 50)
            results = tracker.train_models_quarterly(args.historical_days)
            print("\nTraining Results:")
            for client, result in results.items():
                print(f"  {client}: {result['status']}")
                
        elif args.command == 'update-targets':
            # Update targets monthly
            print("📊 Monthly Target Update")
            print("=" * 50)
            result = tracker.update_targets_monthly(args.csv_file)
            if result['status'] == 'success':
                print(f"✅ Targets updated successfully")
            else:
                print(f"❌ Target update failed")
                
        elif args.command == 'daily-report':
            # Run daily report
            if args.current_time:
                print("📈 Current Time Performance Report")
                print("=" * 50)
                report = tracker.run_current_time_report(args.date)
            else:
                print("📈 Daily Performance Report")
                print("=" * 50)
                report = tracker.run_daily_report(args.date)
            print(report)
            
        else:
            # Show help if no command specified
            parser.print_help()
            
    except FileNotFoundError as e:
        print(f"❌ Configuration error: {e}")
        print("Please ensure config.yaml exists and contains valid settings.")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
