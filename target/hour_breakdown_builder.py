#!/usr/bin/env python3
"""
Hour Breakdown Builder - Builds and updates hour breakdown models every 3 months.

This script should be run quarterly to:
1. Fetch 3 months of historical hourly data for each client
2. Calculate cumulative spend patterns by hour
3. Save trained models to JSON files for use by the viewer

Usage: python hour_breakdown_builder.py
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import json
import os
import sys

# Add main directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from main.timezone_utils import TimezoneUtils


class HourBreakdownModel:
    """Model for calculating cumulative spend targets by hour based on historical patterns."""
    
    def __init__(self, models_dir: str = "target/client_models"):
        """Initialize the hour breakdown model."""
        self.models_dir = models_dir
        self.client_models = {}
        self.timezone_utils = TimezoneUtils()
        
        # Ensure models directory exists
        os.makedirs(models_dir, exist_ok=True)
    
    def train_client_model(self, client_name: str, historical_data: List[Dict[str, Any]], client_timezone: str) -> Dict[str, Any]:
        """
        Train the hour breakdown model for a specific client using 3 months of historical data.
        
        Args:
            client_name: Name of the client
            historical_data: List of cumulative hourly data from last 3 months
            client_timezone: Client's timezone
            
        Returns:
            Model parameters with cumulative percentages by hour
        """
        if not historical_data:
            return self._get_default_pattern()
        
        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(historical_data)
        
        # Calculate cumulative percentages by hour in client's timezone
        cumulative_percentages = self._calculate_cumulative_percentages(df)
        
        # Store model parameters
        model_parameters = {
            'client_name': client_name,
            'timezone': client_timezone,
            'cumulative_percentages': cumulative_percentages,
            'trained_date': datetime.now().isoformat(),
            'data_points': len(historical_data)
        }
        
        # Save model to file
        self._save_client_model(client_name, model_parameters)
        
        # Store in memory
        self.client_models[client_name] = model_parameters
        
        return model_parameters
    
    def train_all_client_models(self, clients: List[Dict[str, Any]], historical_data_func) -> Dict[str, Any]:
        """
        Train models for all clients using historical data function.
        
        Args:
            clients: List of client configurations
            historical_data_func: Function to get historical data for a client
            
        Returns:
            Dictionary of training results
        """
        results = {}
        
        for client in clients:
            client_name = client['name']
            client_timezone = self.timezone_utils.get_client_timezone(client)
            
            print(f"🔄 Training model for {client_name} ({client_timezone})...")
            
            try:
                # Get historical data for this client
                historical_data = historical_data_func(client)
                
                if historical_data:
                    # Train model for this client
                    model_params = self.train_client_model(client_name, historical_data, client_timezone)
                    results[client_name] = {
                        'status': 'success',
                        'data_points': len(historical_data),
                        'model_params': model_params
                    }
                    print(f"✅ {client_name}: Model trained with {len(historical_data)} data points")
                else:
                    results[client_name] = {
                        'status': 'no_data',
                        'data_points': 0
                    }
                    print(f"⚠️  {client_name}: No historical data available")
                    
            except Exception as e:
                results[client_name] = {
                    'status': 'error',
                    'error': str(e)
                }
                print(f"❌ {client_name}: Error training model - {e}")
        
        return results
    
    def _calculate_cumulative_percentages(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate the cumulative percentage of daily spend that should occur by each hour.
        Based on 3 months of historical data.
        """
        cumulative_percentages = {}
        
        # Group by hour and calculate totals across all days
        hourly_totals = df.groupby('hour').agg({
            'hourly_spend': 'sum',
            'hourly_revenue': 'sum'
        }).reset_index()
        
        # Calculate total daily spend
        total_daily_spend = hourly_totals['hourly_spend'].sum()
        
        if total_daily_spend > 0:
            # Calculate cumulative percentages
            cumulative_spend = 0
            
            for _, row in hourly_totals.iterrows():
                hour = row['hour']
                hourly_spend = row['hourly_spend']
                cumulative_spend += hourly_spend
                
                percentage = (cumulative_spend / total_daily_spend) * 100
                cumulative_percentages[hour] = percentage
        else:
            # If no spend data, set all to 0
            for _, row in hourly_totals.iterrows():
                hour = row['hour']
                cumulative_percentages[hour] = 0
        
        return cumulative_percentages
    
    def _save_client_model(self, client_name: str, model_parameters: Dict[str, Any]):
        """Save client model to file."""
        model_file = os.path.join(self.models_dir, f"{client_name}_model.json")
        
        with open(model_file, 'w') as f:
            json.dump(model_parameters, f, indent=2)
    
    def _load_client_model(self, client_name: str) -> Optional[Dict[str, Any]]:
        """Load client model from file."""
        model_file = os.path.join(self.models_dir, f"{client_name}_model.json")
        
        if os.path.exists(model_file):
            with open(model_file, 'r') as f:
                return json.load(f)
        return None
    
    def load_all_client_models(self, clients: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Load all client models from files."""
        loaded_models = {}
        
        for client in clients:
            client_name = client['name']
            model_params = self._load_client_model(client_name)
            
            if model_params:
                self.client_models[client_name] = model_params
                loaded_models[client_name] = model_params
                print(f"✅ Loaded model for {client_name}")
            else:
                print(f"⚠️  No saved model found for {client_name}")
        
        return loaded_models
    
    def _get_default_pattern(self) -> Dict[str, Any]:
        """Get default pattern when no historical data is available."""
        # Default to linear progression (4.17% per hour)
        default_percentages = {}
        
        for hour in range(24):
            hour_str = f"{hour:02d}:00"
            default_percentages[hour_str] = (hour + 1) * (100 / 24)
        
        return {
            'cumulative_percentages': default_percentages
        }
    
    def get_cumulative_target(self, client_name: str, hour: str, daily_target: float) -> float:
        """
        Get the cumulative target spend up to a specific hour for a client.
        
        Args:
            client_name: Name of the client
            hour: Hour in HH:00 format
            daily_target: Daily spend target (provided via CSV)
            
        Returns:
            Cumulative target spend up to the specified hour
        """
        # Get client model
        client_model = self.client_models.get(client_name)
        
        if not client_model:
            # Use default pattern if model not trained
            hour_num = int(hour.split(':')[0])
            return (hour_num + 1) * (daily_target / 24)
        
        cumulative_percentages = client_model.get('cumulative_percentages', {})
        percentage = cumulative_percentages.get(hour, 0)
        
        # Calculate target: daily_target * percentage
        target = (percentage / 100) * daily_target
        return target
    
    def get_hour_target(self, client_name: str, hour: str, daily_target: float) -> float:
        """
        Get the target spend for a specific hour (difference from previous hour) for a client.
        
        Args:
            client_name: Name of the client
            hour: Hour in HH:00 format
            daily_target: Daily spend target
            
        Returns:
            Target spend for the specified hour
        """
        current_cumulative = self.get_cumulative_target(client_name, hour, daily_target)
        
        # Calculate previous hour's cumulative target
        hour_num = int(hour.split(':')[0])
        if hour_num == 0:
            previous_cumulative = 0
        else:
            previous_hour = f"{hour_num-1:02d}:00"
            previous_cumulative = self.get_cumulative_target(client_name, previous_hour, daily_target)
        
        # Hour target is the difference
        return current_cumulative - previous_cumulative
    
    def process_all_clients_daily(self, clients: List[Dict[str, Any]], targets: List[Dict[str, Any]], 
                                 date: str, meta_data_func) -> List[Dict[str, Any]]:
        """
        Process daily tracking for all clients.
        
        Args:
            clients: List of client configurations
            targets: List of daily targets from CSV
            date: Date to process
            meta_data_func: Function to get Meta data for a client
            
        Returns:
            List of processed results for all clients
        """
        results = []
        
        # Load all client models
        self.load_all_client_models(clients)
        
        for client in clients:
            client_name = client['name']
            client_timezone = self.timezone_utils.get_client_timezone(client)
            
            # Get target for this client and date
            client_target = next((t for t in targets if t['client_name'] == client_name), None)
            
            if not client_target:
                print(f"⚠️  No target found for {client_name} on {date}")
                continue
            
            daily_spend_target = client_target['daily_spend_target']
            daily_roas_target = client_target['daily_roas_target']
            
            print(f"📊 Processing {client_name} ({client_timezone})...")
            
            try:
                # Get Meta data for this client
                hourly_data = meta_data_func(client, date)
                
                if hourly_data:
                    # Process client data
                    client_results = self._process_client_data(
                        client_name, client_timezone, hourly_data, 
                        daily_spend_target, daily_roas_target, date
                    )
                    results.extend(client_results)
                    print(f"✅ {client_name}: {len(hourly_data)} hourly data points processed")
                else:
                    print(f"⚠️  {client_name}: No data available for {date}")
                    
            except Exception as e:
                print(f"❌ Error processing {client_name}: {e}")
                continue
        
        return results
    
    def _process_client_data(self, client_name: str, client_timezone: str, 
                           hourly_data: List[Dict[str, Any]], daily_spend_target: float, 
                           daily_roas_target: float, date: str) -> List[Dict[str, Any]]:
        """Process data for a single client."""
        processed_rows = []
        
        # Calculate cumulative totals throughout the day
        cumulative_spend = 0
        cumulative_revenue = 0
        
        for hour_data in hourly_data:
            hour = hour_data.get('hour', '')
            hourly_spend = hour_data.get('spend', 0)
            hourly_revenue = hour_data.get('revenue', 0)
            
            # Add to cumulative totals
            cumulative_spend += hourly_spend
            cumulative_revenue += hourly_revenue
            
            # Get cumulative target spend for this hour
            target_spend = self.get_cumulative_target(client_name, hour, daily_spend_target)
            
            # Calculate revenue targets and actuals
            target_revenue = target_spend * daily_roas_target
            actual_roas = cumulative_revenue / cumulative_spend if cumulative_spend > 0 else 0
            
            # Calculate performance metrics
            spend_percentage = (cumulative_spend / target_spend * 100) if target_spend > 0 else 0
            revenue_percentage = (cumulative_revenue / target_revenue * 100) if target_revenue > 0 else 0
            roas_percentage = (actual_roas / daily_roas_target * 100) if daily_roas_target > 0 else 0
            
            processed_row = {
                'client_name': client_name,
                'time_of_day': hour,
                'target_spend': round(target_spend, 2),
                'actual_spend': round(cumulative_spend, 2),
                'spend_percentage': round(spend_percentage, 2),
                'target_revenue': round(target_revenue, 2),
                'actual_revenue': round(cumulative_revenue, 2),
                'revenue_percentage': round(revenue_percentage, 2),
                'target_roas': round(daily_roas_target, 2),
                'actual_roas': round(actual_roas, 2),
                'roas_percentage': round(roas_percentage, 2)
            }
            
            processed_rows.append(processed_row)
        
        return processed_rows
    
    def _process_client_data_current_time(self, client_name: str, client_timezone: str, 
                                        hourly_data: List[Dict[str, Any]], daily_spend_target: float, 
                                        daily_roas_target: float, date: str) -> List[Dict[str, Any]]:
        """Process data for a single client for current time reporting."""
        processed_rows = []
        
        # Calculate current hour in client's timezone
        current_hour = self.timezone_utils.get_current_hour_in_timezone(client_timezone)
        
        # Calculate cumulative totals for all available data
        cumulative_spend = 0
        cumulative_revenue = 0
        
        for hour_data in hourly_data:
            hour = hour_data.get('hour', '')
            hourly_spend = hour_data.get('spend', 0)
            hourly_revenue = hour_data.get('revenue', 0)
            
            # Parse hour to get hour number (e.g., "00:00:00 - 00:59:59" -> 0)
            hour_num = int(hour.split(':')[0]) if ':' in hour else 0
            
            # Process all available data (don't limit to current hour due to API data lag)
            # The API might return more data than the current hour suggests
            
            # Add to cumulative totals
            cumulative_spend += hourly_spend
            cumulative_revenue += hourly_revenue
            
            # Get cumulative target spend for this hour
            target_spend = self.get_cumulative_target(client_name, hour, daily_spend_target)
            
            # Calculate revenue targets and actuals
            target_revenue = target_spend * daily_roas_target
            actual_roas = cumulative_revenue / cumulative_spend if cumulative_spend > 0 else 0
            
            # Calculate performance metrics
            spend_percentage = (cumulative_spend / target_spend * 100) if target_spend > 0 else 0
            revenue_percentage = (cumulative_revenue / target_revenue * 100) if target_revenue > 0 else 0
            roas_percentage = (actual_roas / daily_roas_target * 100) if daily_roas_target > 0 else 0
            
            processed_row = {
                'client_name': client_name,
                'time_of_day': hour,
                'target_spend': round(target_spend, 2),
                'actual_spend': round(cumulative_spend, 2),
                'spend_percentage': round(spend_percentage, 2),
                'target_revenue': round(target_revenue, 2),
                'actual_revenue': round(cumulative_revenue, 2),
                'revenue_percentage': round(revenue_percentage, 2),
                'target_roas': round(daily_roas_target, 2),
                'actual_roas': round(actual_roas, 2),
                'roas_percentage': round(roas_percentage, 2)
            }
            
            processed_rows.append(processed_row)
        
        return processed_rows


def main():
    """Main execution function for building hour breakdown models."""
    try:
        print("🏗️  Hour Breakdown Model Builder")
        print("=" * 50)
        print("This script builds hour breakdown models for all clients.")
        print("Models are trained on 3 months of historical data.")
        print("Run this script quarterly to update models.\n")
        
        # Import here to avoid circular imports
        from main.config import Config
        from main.meta_api import MetaAPI
        
        # Initialize components
        config = Config("../config.yaml")
        meta_api = MetaAPI(config)
        model_builder = HourBreakdownModel()
        
        print(f"📊 Building models for {len(config.clients)} clients...")
        
        # Define function to get historical data for a client
        def get_historical_data(client):
            """Get 3 months of historical hourly data for a client."""
            try:
                # Calculate date range (3 months ago to yesterday)
                end_date = datetime.now() - timedelta(days=1)
                start_date = end_date - timedelta(days=90)
                
                print(f"  📅 Fetching data for {client['name']} from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
                
                # Get historical hourly data
                historical_data = meta_api.get_historical_hourly_data(
                    client['ad_account_id'],
                    start_date.strftime('%Y-%m-%d'),
                    end_date.strftime('%Y-%m-%d')
                )
                
                return historical_data
            except Exception as e:
                print(f"  ❌ Error fetching data for {client['name']}: {e}")
                return []
        
        # Train models for all clients
        results = model_builder.train_all_client_models(config.clients, get_historical_data)
        
        # Print summary
        print("\n📋 Model Building Summary:")
        print("=" * 30)
        for client_name, result in results.items():
            if result['status'] == 'success':
                print(f"✅ {client_name}: {result['data_points']} data points")
            else:
                print(f"⚠️  {client_name}: {result['status']}")
        
        print(f"\n🎉 Model building complete! Models saved to: {model_builder.models_dir}")
        print("💡 Run 'python hour_breakdown_viewer.py' to view the models.")
        
    except Exception as e:
        print(f"❌ Error building models: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
