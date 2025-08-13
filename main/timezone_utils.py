"""
Timezone utilities for handling multi-client timezone conversions.
"""
from datetime import datetime, time
from typing import Dict, Any
import pytz


class TimezoneUtils:
    """Utility class for timezone conversions."""
    
    @staticmethod
    def get_client_timezone(client: Dict[str, Any]) -> str:
        """Get timezone for a client."""
        return client.get('timezone', 'UTC')
    
    @staticmethod
    def convert_time_to_client_timezone(
        target_time: str,
        target_timezone: str,
        client_timezone: str
    ) -> time:
        """
        Convert target time from target timezone to client timezone.
        
        Args:
            target_time: Time in HH:MM format
            target_timezone: Source timezone (e.g., 'Europe/London')
            client_timezone: Destination timezone (e.g., 'America/New_York')
            
        Returns:
            Time object in client timezone
        """
        # Parse target time
        hour, minute = map(int, target_time.split(':'))
        
        # Create datetime object in target timezone
        target_tz = pytz.timezone(target_timezone)
        target_dt = datetime.now(target_tz).replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # Convert to client timezone
        client_tz = pytz.timezone(client_timezone)
        client_dt = target_dt.astimezone(client_tz)
        
        return client_dt.time()
    
    @staticmethod
    def get_hour_in_client_timezone(
        uk_hour: int,
        client_timezone: str
    ) -> int:
        """
        Convert UK hour to client timezone hour.
        
        Args:
            uk_hour: Hour in UK time (0-23)
            client_timezone: Client timezone
            
        Returns:
            Hour in client timezone
        """
        # Create UK datetime
        uk_tz = pytz.timezone('Europe/London')
        uk_dt = datetime.now(uk_tz).replace(hour=uk_hour, minute=0, second=0, microsecond=0)
        
        # Convert to client timezone
        client_tz = pytz.timezone(client_timezone)
        client_dt = uk_dt.astimezone(client_tz)
        
        return client_dt.hour
    
    @staticmethod
    def format_hour_for_client(hour: int, client_timezone: str) -> str:
        """
        Format hour for client timezone.
        
        Args:
            hour: Hour in client timezone
            client_timezone: Client timezone
            
        Returns:
            Formatted hour string (HH:00)
        """
        return f"{hour:02d}:00"
    
    @staticmethod
    def get_timezone_offset_hours(client_timezone: str) -> int:
        """
        Get timezone offset from UK in hours.
        
        Args:
            client_timezone: Client timezone
            
        Returns:
            Offset in hours (positive = ahead of UK, negative = behind UK)
        """
        uk_tz = pytz.timezone('Europe/London')
        client_tz = pytz.timezone(client_timezone)
        
        # Get current time in both timezones
        uk_now = datetime.now(uk_tz)
        client_now = uk_now.astimezone(client_tz)
        
        # Calculate offset
        offset = client_now.hour - uk_now.hour
        
        # Handle day boundary
        if offset > 12:
            offset -= 24
        elif offset < -12:
            offset += 24
            
        return offset
    
    @staticmethod
    def get_current_hour_in_timezone(timezone_str: str) -> int:
        """
        Get current hour in the specified timezone.
        
        Args:
            timezone_str: Timezone string (e.g., 'America/New_York')
            
        Returns:
            Current hour (0-23) in the specified timezone
        """
        timezone = pytz.timezone(timezone_str)
        current_time = datetime.now(timezone)
        return current_time.hour
