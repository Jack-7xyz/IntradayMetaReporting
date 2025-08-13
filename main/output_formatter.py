"""
Output formatter for displaying Meta advertising performance data in terminal tables.
"""
from typing import Dict, List, Any
from tabulate import tabulate
import pandas as pd


class OutputFormatter:
    """Format and display advertising performance data in terminal tables."""
    
    def __init__(self, table_format: str = "grid", decimal_places: int = 2):
        """Initialize the output formatter."""
        self.table_format = table_format
        self.decimal_places = decimal_places
    
    def format_performance_table(
        self,
        processed_data: List[Dict[str, Any]]
    ) -> str:
        """
        Format processed data into a terminal table.
        
        Args:
            processed_data: List of processed data rows
            
        Returns:
            Formatted table string
        """
        if not processed_data:
            return "No data available for the specified date."
        
        # Define table headers
        headers = [
            "Time",
            "Target Spend",
            "Actual Spend",
            "Spend %",
            "Target ROAS",
            "Actual ROAS",
            "ROAS %"
        ]
        
        # Prepare table rows
        table_rows = []
        for row in processed_data:
            # Parse time to show only first 2 numbers (e.g., "00:00:00 - 00:59:59" -> "00")
            time_str = row['time_of_day']
            time_hour = time_str.split(':')[0] if ':' in time_str else time_str
            
            # Calculate percentage differences (-100% so negative numbers show when behind target)
            spend_percentage = row['spend_percentage'] - 100
            roas_percentage = row['roas_percentage'] - 100
            
            table_row = [
                time_hour,
                f"${row['target_spend']:,.{self.decimal_places}f}",
                f"${row['actual_spend']:,.{self.decimal_places}f}",
                f"{spend_percentage:+.{self.decimal_places}f}%",
                f"{row['target_roas']:.{self.decimal_places}f}",
                f"{row['actual_roas']:.{self.decimal_places}f}",
                f"{roas_percentage:+.{self.decimal_places}f}%"
            ]
            table_rows.append(table_row)
        
        # Generate table
        table = tabulate(
            table_rows,
            headers=headers,
            tablefmt=self.table_format,
            numalign="right",
            stralign="left"
        )
        
        return table
    
    def format_daily_summary(
        self,
        daily_summary: Dict[str, Any],
        date: str
    ) -> str:
        """
        Format daily performance summary.
        
        Args:
            daily_summary: Daily performance metrics
            date: Date being summarized
            
        Returns:
            Formatted summary string
        """
        summary_lines = [
            f"\n📊 Daily Performance Summary - {date}",
            "=" * 50,
            f"Total Spend: ${daily_summary['total_spend']:,.{self.decimal_places}f}",
            f"Total Revenue: ${daily_summary['total_revenue']:,.{self.decimal_places}f}",
            f"Overall ROAS: {daily_summary['total_roas']:.{self.decimal_places}f}",
            f"Spend vs Target: {daily_summary['spend_percentage']:.{self.decimal_places}f}%",
            f"ROAS vs Target: {daily_summary['roas_percentage']:.{self.decimal_places}f}%",
            "=" * 50
        ]
        
        return "\n".join(summary_lines)
    
    def format_alerts(
        self,
        alerts: List[str]
    ) -> str:
        """
        Format performance alerts.
        
        Args:
            alerts: List of alert messages
            
        Returns:
            Formatted alerts string
        """
        if not alerts:
            return ""
        
        alert_lines = [
            "\n🚨 Performance Alerts",
            "=" * 30
        ]
        
        for alert in alerts:
            alert_lines.append(alert)
        
        return "\n".join(alert_lines)
    
    def format_model_info(
        self,
        model_parameters: Dict[str, Any]
    ) -> str:
        """
        Format hour breakdown model information.
        
        Args:
            model_parameters: Model parameters
            
        Returns:
            Formatted model info string
        """
        model_lines = [
            "\n📈 Hour Breakdown Model",
            "=" * 30,
            "Based on 3 months of historical Meta spend data",
            "=" * 30
        ]
        
        return "\n".join(model_lines)
    
    def format_complete_report(
        self,
        processed_data: List[Dict[str, Any]],
        daily_summary: Dict[str, Any],
        alerts: List[str],
        model_parameters: Dict[str, Any],
        date: str
    ) -> str:
        """
        Format a complete performance report.
        
        Args:
            processed_data: Processed hourly data
            daily_summary: Daily performance summary
            alerts: Performance alerts
            model_parameters: Model parameters
            date: Date being reported
            
        Returns:
            Complete formatted report
        """
        report_parts = []
        
        # Add daily summary
        report_parts.append(self.format_daily_summary(daily_summary, date))
        
        # Add model info
        report_parts.append(self.format_model_info(model_parameters))
        
        # Add performance table
        report_parts.append("\n📋 Hourly Performance Details")
        report_parts.append(self.format_performance_table(processed_data))
        
        # Add alerts
        if alerts:
            report_parts.append(self.format_alerts(alerts))
        
        return "\n".join(report_parts)
    
    def format_simple_report(
        self,
        processed_data: List[Dict[str, Any]],
        client_name: str,
        date: str
    ) -> str:
        """
        Format a simple performance report for multiple clients.
        
        Args:
            processed_data: Processed hourly data
            client_name: Name of the client
            date: Date being reported
            
        Returns:
            Simple formatted report
        """
        if not processed_data:
            return f"No data available for {client_name} on {date}"
        
        # Create headline
        headline = f"{client_name} | {date}"
        
        # Format table
        table = self.format_performance_table(processed_data)
        
        # Combine headline and table
        report = f"{headline}\n{table}"
        
        return report
