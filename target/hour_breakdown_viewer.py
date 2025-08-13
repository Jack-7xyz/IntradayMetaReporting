#!/usr/bin/env python3
"""
Hour Breakdown Viewer - Displays saved hour breakdown models in clean table format.

This script reads the saved models (built by hour_breakdown_builder.py) and displays
them as formatted tables showing cumulative spend percentages and bucket averages.

Usage: python hour_breakdown_viewer.py
"""
import sys
import os
import json
from typing import Dict, List, Any
from tabulate import tabulate

# Add main directory to path (since we're now in target directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from main.config import Config


class HourBreakdownViewer:
    """Viewer for displaying saved hour breakdown models."""
    
    def __init__(self, models_dir: str = "client_models"):
        """Initialize the viewer."""
        self.config = Config("../config.yaml")
        self.models_dir = models_dir
    
    def load_client_model(self, client_name: str) -> Dict[str, Any]:
        """Load a client's saved model from JSON file."""
        model_file = os.path.join(self.models_dir, f"{client_name}_model.json")
        
        if not os.path.exists(model_file):
            return None
        
        try:
            with open(model_file, 'r') as f:
                model_data = json.load(f)
            return model_data
        except Exception as e:
            print(f"❌ Error loading model for {client_name}: {e}")
            return None
    
    def calculate_individual_percentages(self, cumulative_percentages: Dict[str, float]) -> Dict[str, float]:
        """Calculate individual hour percentages from cumulative percentages."""
        individual_percentages = {}
        previous_percentage = 0
        
        for hour in sorted(cumulative_percentages.keys()):
            current_percentage = cumulative_percentages[hour]
            individual_percentage = current_percentage - previous_percentage
            individual_percentages[hour] = individual_percentage
            previous_percentage = current_percentage
        
        return individual_percentages
    
    def format_client_table(self, client_name: str, model_data: Dict[str, Any]) -> str:
        """Format a single client's hour breakdown as a table."""
        cumulative_percentages = model_data.get('cumulative_percentages', {})
        individual_percentages = self.calculate_individual_percentages(cumulative_percentages)
        
        # Prepare table data - hour column represents END of bucket
        headers = ['Hour', 'Cumulative %', '% Total Spend']
        rows = []
        
        # Show hours: 07, 11, 15, 19, 22, 23 (END of each bucket)
        hour_increments = [7, 11, 15, 19, 22, 23]
        
        for i, hour_num in enumerate(hour_increments):
            hour = f"{hour_num:02d}"
            hour_key = f"{hour_num:02d}:00:00 - {hour_num:02d}:59:59"
            
            cumulative_pct = cumulative_percentages.get(hour_key, 0)
            
            # Calculate average for the bucket ending at this hour
            if hour_num == 23:
                # For hour 23, just use the individual hour percentage
                avg_pct = individual_percentages.get(hour_key, 0)
            elif hour_num == 22:
                # For hour 22, average of hours 20, 21, 22
                range_hours = []
                for h in range(20, 23):
                    range_key = f"{h:02d}:00:00 - {h:02d}:59:59"
                    range_hours.append(individual_percentages.get(range_key, 0))
                avg_pct = sum(range_hours) / len(range_hours) if range_hours else 0
            else:
                # For other hours, calculate average of the 4-hour bucket ending at this hour
                range_hours = []
                for h in range(hour_num - 3, hour_num + 1):  # 4-hour bucket ending at this hour
                    if h >= 0 and h < 24:
                        range_key = f"{h:02d}:00:00 - {h:02d}:59:59"
                        range_hours.append(individual_percentages.get(range_key, 0))
                
                avg_pct = sum(range_hours) / len(range_hours) if range_hours else 0
            
            rows.append([
                hour,
                f"{cumulative_pct:.2f}%",
                f"{avg_pct:.2f}%"
            ])
        
        # Create table using tabulate
        table = tabulate(
            rows,
            headers=headers,
            tablefmt="grid",
            numalign="right",
            stralign="left"
        )
        
        # Add model info
        timezone = model_data.get('timezone', 'Unknown')
        trained_date = model_data.get('trained_date', 'Unknown')
        data_points = model_data.get('data_points', 0)
        
        info_lines = [
            f"{client_name} | Hour Breakdown Model (Buckets by End Hour)",
            f"Timezone: {timezone} | Trained: {trained_date} | Data Points: {data_points}",
            f"Note: Hour = End of bucket, % Total Spend = avg for bucket (e.g., 07 = avg of hours 04-07)",
            ""
        ]
        
        return "\n".join(info_lines) + table
    
    def display_all_client_tables(self) -> str:
        """Display separate tables for each client."""
        print("📈 Hour Breakdown Models - All Clients")
        print("=" * 60)
        
        all_reports = []
        
        for client in self.config.clients:
            client_name = client['name']
            print(f"📊 Loading {client_name}...")
            
            # Load saved model
            model_data = self.load_client_model(client_name)
            
            if model_data:
                # Format table for this client
                client_report = self.format_client_table(client_name, model_data)
                all_reports.append(client_report)
                
                print(f"✅ {client_name}: Model loaded successfully")
            else:
                print(f"⚠️  {client_name}: No saved model found")
                # Create empty table for missing model
                empty_model = {
                    'cumulative_percentages': {},
                    'timezone': 'Unknown',
                    'trained_date': 'Not available',
                    'data_points': 0
                }
                client_report = self.format_client_table(client_name, empty_model)
                all_reports.append(client_report)
        
        return "\n\n".join(all_reports)


def main():
    """Main execution function."""
    try:
        # Initialize viewer
        viewer = HourBreakdownViewer()
        
        # Display all client tables
        report = viewer.display_all_client_tables()
        print(report)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
