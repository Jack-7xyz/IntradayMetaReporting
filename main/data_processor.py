"""
Data processor for comparing Meta advertising performance against targets.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd
from target.hour_breakdown_builder import HourBreakdownModel


class DataProcessor:
    """Process and compare advertising data against targets."""
    
    def __init__(self):
        """Initialize the data processor."""
        self.hour_model = HourBreakdownModel()
    
    def process_client_data(
        self,
        client_name: str,
        hourly_data: List[Dict[str, Any]],
        daily_spend_target: float,
        daily_roas_target: float,
        date: str
    ) -> List[Dict[str, Any]]:
        """
        Process client data and compare against targets.
        
        Args:
            client_name: Name of the client
            hourly_data: Hourly spend and revenue data from Meta API
            daily_spend_target: Daily spend target
            daily_roas_target: Daily ROAS target
            date: Date being analyzed
            
        Returns:
            List of processed data rows for terminal output
        """
        if not hourly_data:
            return []
        
        # Note: Hour breakdown model is now handled separately in the main tracker
        # This method is kept for backward compatibility but models are trained quarterly
        
        processed_rows = []
        
        for hour_data in hourly_data:
            hour = hour_data.get('hour', '')
            actual_spend = hour_data.get('spend', 0)
            actual_revenue = hour_data.get('revenue', 0)
            actual_roas = hour_data.get('roas', 0)
            
            # Get target spend for this hour
            target_spend = self.hour_model.get_hour_target(hour, daily_spend_target)
            
            # Calculate target ROAS for this hour (same as daily for now)
            target_roas = daily_roas_target
            
            # Calculate performance metrics
            spend_percentage = (actual_spend / target_spend * 100) if target_spend > 0 else 0
            roas_percentage = (actual_roas / target_roas * 100) if target_roas > 0 else 0
            
            processed_row = {
                'client_name': client_name,
                'time_of_day': hour,
                'target_spend': round(target_spend, 2),
                'actual_spend': round(actual_spend, 2),
                'spend_percentage': round(spend_percentage, 2),
                'target_roas': round(target_roas, 2),
                'actual_roas': round(actual_roas, 2),
                'roas_percentage': round(roas_percentage, 2)
            }
            
            processed_rows.append(processed_row)
        
        return processed_rows
    
    def aggregate_daily_performance(
        self,
        hourly_data: List[Dict[str, Any]],
        daily_spend_target: float,
        daily_roas_target: float
    ) -> Dict[str, Any]:
        """
        Aggregate daily performance metrics.
        
        Args:
            hourly_data: Hourly spend and revenue data
            daily_spend_target: Daily spend target
            daily_roas_target: Daily ROAS target
            
        Returns:
            Daily performance summary
        """
        if not hourly_data:
            return {
                'total_spend': 0,
                'total_revenue': 0,
                'total_roas': 0,
                'spend_percentage': 0,
                'roas_percentage': 0
            }
        
        total_spend = sum(hour_data.get('spend', 0) for hour_data in hourly_data)
        total_revenue = sum(hour_data.get('revenue', 0) for hour_data in hourly_data)
        total_roas = total_revenue / total_spend if total_spend > 0 else 0
        
        spend_percentage = (total_spend / daily_spend_target * 100) if daily_spend_target > 0 else 0
        roas_percentage = (total_roas / daily_roas_target * 100) if daily_roas_target > 0 else 0
        
        return {
            'total_spend': round(total_spend, 2),
            'total_revenue': round(total_revenue, 2),
            'total_roas': round(total_roas, 2),
            'spend_percentage': round(spend_percentage, 2),
            'roas_percentage': round(roas_percentage, 2)
        }
    
    def get_performance_alerts(
        self,
        processed_data: List[Dict[str, Any]],
        spend_threshold: float = 20.0,
        roas_threshold: float = 20.0
    ) -> List[str]:
        """
        Generate performance alerts based on thresholds.
        
        Args:
            processed_data: Processed hourly data
            spend_threshold: Percentage threshold for spend alerts
            roas_threshold: Percentage threshold for ROAS alerts
            
        Returns:
            List of alert messages
        """
        alerts = []
        
        for row in processed_data:
            client_name = row['client_name']
            hour = row['time_of_day']
            
            # Check spend performance
            spend_pct = row['spend_percentage']
            if spend_pct < (100 - spend_threshold):
                alerts.append(f"⚠️  {client_name} at {hour}: Spend {spend_pct}% of target")
            elif spend_pct > (100 + spend_threshold):
                alerts.append(f"⚠️  {client_name} at {hour}: Spend {spend_pct}% of target")
            
            # Check ROAS performance
            roas_pct = row['roas_percentage']
            if roas_pct < (100 - roas_threshold):
                alerts.append(f"⚠️  {client_name} at {hour}: ROAS {roas_pct}% of target")
            elif roas_pct > (100 + roas_threshold):
                alerts.append(f"✅ {client_name} at {hour}: ROAS {roas_pct}% of target")
        
        return alerts
    
    def update_hour_model(
        self,
        historical_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Update the hour breakdown model with historical data.
        
        Args:
            historical_data: Historical cumulative hourly data from last 3 months
            
        Returns:
            Updated model parameters
        """
        return self.hour_model.train_model(historical_data)
