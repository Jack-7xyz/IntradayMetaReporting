"""
Meta API integration for pulling advertising spend and revenue data.
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adreportrun import AdReportRun
import time


class MetaAPIClient:
    """Client for interacting with Meta Marketing API."""
    
    def __init__(self, access_token: str, app_id: str, app_secret: str):
        """Initialize Meta API client."""
        self.access_token = access_token
        self.app_id = app_id
        self.app_secret = app_secret
        self._initialize_api()
    
    def _initialize_api(self):
        """Initialize Facebook Ads API."""
        FacebookAdsApi.init(
            app_id=self.app_id,
            app_secret=self.app_secret,
            access_token=self.access_token
        )
    
    def get_hourly_data(self, ad_account_id: str, date: str) -> List[Dict[str, Any]]:
        """
        Get hourly advertising spend and revenue data for a specific date.
        
        Args:
            ad_account_id: Meta ad account ID
            date: Date in YYYY-MM-DD format
            
        Returns:
            List of hourly data points with spend and revenue
        """
        try:
            account = AdAccount(ad_account_id)
            
            # Define the insights parameters using account level for faster aggregation
            params = {
                'level': 'account',  # Changed from 'ad' to 'account' for daily totals
                'fields': [
                    'spend',
                    'actions',
                    'action_values',
                    'purchase_roas'
                ],
                'time_range': {
                    'since': date,
                    'until': date
                },
                'breakdowns': ['hourly_stats_aggregated_by_advertiser_time_zone'],
                'limit': 100,
                'action_attribution_windows': ['7d_click']  # Use 7-day click attribution for Purchase ROAS
            }
            
            # Get insights
            insights = account.get_insights(params=params)
            
            # Process and aggregate hourly data
            hourly_data = self._process_hourly_insights(insights)
            
            return hourly_data
            
        except Exception as e:
            print(f"Error fetching hourly data: {e}")
            return []

    def get_daily_cumulative_data(self, ad_account_id: str, date: str) -> Dict[str, Any]:
        """
        Get cumulative spend and revenue data for the current day so far.
        This is used for intra-day reporting to compare against targets.
        
        Args:
            ad_account_id: Meta ad account ID
            date: Date in YYYY-MM-DD format
            
        Returns:
            Dictionary with cumulative spend, revenue, and ROAS for the day
        """
        try:
            account = AdAccount(ad_account_id)
            
            # Define the insights parameters for the entire day at account level
            params = {
                'level': 'account',  # Changed from 'ad' to 'account' for daily totals
                'fields': [
                    'spend',
                    'actions',
                    'action_values',
                    'purchase_roas'
                ],
                'time_range': {
                    'since': date,
                    'until': date
                },
                'limit': 100,  # Reduced limit since we're getting account-level data
                'action_attribution_windows': ['7d_click']  # Use 7-day click attribution for Purchase ROAS
            }
            
            # Get insights
            insights = account.get_insights(params=params)
            
            # Calculate cumulative totals
            total_spend = 0.0
            total_revenue = 0.0
            total_roas = 0.0
            insight_count = 0
            
            for insight in insights:
                spend = float(insight.get('spend', 0))
                total_spend += spend
                
                            # Extract revenue from action_values with 7-day click attribution
            revenue = 0.0
            action_values = insight.get('action_values', [])
            for action_value in action_values:
                # Check for various purchase action types
                action_type = action_value.get('action_type', '')
                if action_type in ['purchase', 'omni_purchase', 'onsite_web_purchase', 'onsite_web_app_purchase']:
                    # Use 7-day click attribution value if available, otherwise fallback to default
                    revenue += float(action_value.get('7d_click', action_value.get('value', 0)))
                
                total_revenue += revenue
                
                # Get ROAS directly from purchase_roas field with 7-day click attribution
                purchase_roas_data = insight.get('purchase_roas', [])
                purchase_roas = 0.0
                
                if purchase_roas_data:
                    for roas_item in purchase_roas_data:
                        if roas_item.get('action_type') == 'omni_purchase':
                            # Use 7-day click attribution value if available, otherwise fallback to default
                            purchase_roas = float(roas_item.get('7d_click', roas_item.get('value', 0)))
                            break
                
                if purchase_roas > 0:
                    total_roas += purchase_roas
                    insight_count += 1
            
            # Calculate average ROAS
            avg_roas = total_roas / insight_count if insight_count > 0 else 0
            
            # Fallback: calculate ROAS from revenue/spend if purchase_roas not available
            if avg_roas == 0 and total_spend > 0:
                avg_roas = total_revenue / total_spend
            
            return {
                'date': date,
                'cumulative_spend': total_spend,
                'cumulative_revenue': total_revenue,
                'cumulative_roas': avg_roas,
                'data_pull_time': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error fetching daily cumulative data: {e}")
            return {
                'date': date,
                'cumulative_spend': 0.0,
                'cumulative_revenue': 0.0,
                'cumulative_roas': 0.0,
                'data_pull_time': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def _process_hourly_insights(self, insights) -> List[Dict[str, Any]]:
        """Process raw insights into hourly data format."""
        # Aggregate data by hour
        hourly_totals = {}
        
        for insight in insights:
            hour = insight.get('hourly_stats_aggregated_by_advertiser_time_zone', '')
            spend = float(insight.get('spend', 0))
            
            # Extract revenue from action_values with 7-day click attribution
            revenue = 0.0
            action_values = insight.get('action_values', [])
            for action_value in action_values:
                # Check for various purchase action types
                action_type = action_value.get('action_type', '')
                if action_type in ['purchase', 'omni_purchase', 'onsite_web_purchase', 'onsite_web_app_purchase']:
                    # Use 7-day click attribution value if available, otherwise fallback to default
                    revenue += float(action_value.get('7d_click', action_value.get('value', 0)))
            
            # Get ROAS directly from purchase_roas field with 7-day click attribution
            purchase_roas_data = insight.get('purchase_roas', [])
            purchase_roas = 0.0
            
            if purchase_roas_data:
                for roas_item in purchase_roas_data:
                    if roas_item.get('action_type') == 'omni_purchase':
                        # Use 7-day click attribution value if available, otherwise fallback to default
                        purchase_roas = float(roas_item.get('7d_click', roas_item.get('value', 0)))
                        break
            
            if hour not in hourly_totals:
                hourly_totals[hour] = {'spend': 0, 'revenue': 0, 'roas_sum': 0, 'roas_count': 0}
            
            hourly_totals[hour]['spend'] += spend
            hourly_totals[hour]['revenue'] += revenue
            if purchase_roas > 0:
                hourly_totals[hour]['roas_sum'] += purchase_roas
                hourly_totals[hour]['roas_count'] += 1
        
        # Convert to list format
        hourly_data = []
        for hour in sorted(hourly_totals.keys()):
            total_spend = hourly_totals[hour]['spend']
            total_revenue = hourly_totals[hour]['revenue']
            
            # Use average ROAS from purchase_roas field, fallback to calculated ROAS
            avg_roas = hourly_totals[hour]['roas_sum'] / hourly_totals[hour]['roas_count'] if hourly_totals[hour]['roas_count'] > 0 else 0
            if avg_roas == 0 and total_spend > 0:
                avg_roas = total_revenue / total_spend
            
            hourly_data.append({
                'hour': hour,
                'spend': total_spend,
                'revenue': total_revenue,
                'roas': avg_roas
            })
        
        return hourly_data
    
    def get_cumulative_hourly_data(self, ad_account_id: str, date: str) -> List[Dict[str, Any]]:
        """
        Get cumulative hourly data for modeling purposes.
        This will be used for the hour breakdown model.
        """
        try:
            account = AdAccount(ad_account_id)
            
            # Get data for the entire day at account level
            params = {
                'level': 'account',  # Changed from 'ad' to 'account' for daily totals
                'fields': [
                    'spend',
                    'actions',
                    'action_values',
                    'purchase_roas'
                ],
                'time_range': {
                    'since': date,
                    'until': date
                },
                'breakdowns': ['hourly_stats_aggregated_by_advertiser_time_zone'],
                'limit': 100,  # Reduced limit since we're getting account-level data
                'action_attribution_windows': ['7d_click']  # Use 7-day click attribution for Purchase ROAS
            }
            
            insights = account.get_insights(params=params)
            
            # Process into cumulative format
            cumulative_data = self._process_cumulative_data(insights)
            
            return cumulative_data
            
        except Exception as e:
            print(f"Error fetching cumulative data: {e}")
            return []
    
    def _process_cumulative_data(self, insights) -> List[Dict[str, Any]]:
        """Process insights into cumulative hourly format."""
        hourly_totals = {}
        
        for insight in insights:
            hour = insight.get('hourly_stats_aggregated_by_advertiser_time_zone', '')
            spend = float(insight.get('spend', 0))
            
            # Extract revenue from action_values with 7-day click attribution
            revenue = 0.0
            action_values = insight.get('action_values', [])
            for action_value in action_values:
                # Check for various purchase action types
                action_type = action_value.get('action_type', '')
                if action_type in ['purchase', 'omni_purchase', 'onsite_web_purchase', 'onsite_web_app_purchase']:
                    # Use 7-day click attribution value if available, otherwise fallback to default
                    revenue += float(action_value.get('7d_click', action_value.get('value', 0)))
            
            # Get ROAS directly from purchase_roas field with 7-day click attribution
            purchase_roas_data = insight.get('purchase_roas', [])
            purchase_roas = 0.0
            
            if purchase_roas_data:
                for roas_item in purchase_roas_data:
                    if roas_item.get('action_type') == 'omni_purchase':
                        # Use 7-day click attribution value if available, otherwise fallback to default
                        purchase_roas = float(roas_item.get('7d_click', roas_item.get('value', 0)))
                        break
            
            if hour not in hourly_totals:
                hourly_totals[hour] = {'spend': 0, 'revenue': 0, 'roas_sum': 0, 'roas_count': 0}
            
            hourly_totals[hour]['spend'] += spend
            hourly_totals[hour]['revenue'] += revenue
            if purchase_roas > 0:
                hourly_totals[hour]['roas_sum'] += purchase_roas
                hourly_totals[hour]['roas_count'] += 1
        
        # Convert to cumulative format
        cumulative_data = []
        cumulative_spend = 0
        cumulative_revenue = 0
        
        for hour in sorted(hourly_totals.keys()):
            cumulative_spend += hourly_totals[hour]['spend']
            cumulative_revenue += hourly_totals[hour]['revenue']
            
            # Calculate cumulative ROAS
            cumulative_roas = cumulative_revenue / cumulative_spend if cumulative_spend > 0 else 0
            
            # Get hourly ROAS (average from purchase_roas field)
            hourly_roas = hourly_totals[hour]['roas_sum'] / hourly_totals[hour]['roas_count'] if hourly_totals[hour]['roas_count'] > 0 else 0
            if hourly_roas == 0 and hourly_totals[hour]['spend'] > 0:
                hourly_roas = hourly_totals[hour]['revenue'] / hourly_totals[hour]['spend']
            
            cumulative_data.append({
                'hour': hour,
                'cumulative_spend': cumulative_spend,
                'cumulative_revenue': cumulative_revenue,
                'cumulative_roas': cumulative_roas,
                'hourly_spend': hourly_totals[hour]['spend'],
                'hourly_revenue': hourly_totals[hour]['revenue'],
                'hourly_roas': hourly_roas
            })
        
        return cumulative_data
