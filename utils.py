"""
Utility functions for input validation, error handling, and data processing
"""

import re
import os
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

class InputValidator:
    """Input validation utilities"""
    
    @staticmethod
    def validate_topic(topic: str) -> str:
        """
        Validate and sanitize research topic input
        
        Args:
            topic: The research topic string
            
        Returns:
            Cleaned and validated topic string
            
        Raises:
            ValidationError: If topic is invalid
        """
        if not topic:
            raise ValidationError("Topic cannot be empty")
        
        # Remove extra whitespace and normalize
        cleaned_topic = re.sub(r'\s+', ' ', topic.strip())
        
        if len(cleaned_topic) < 3:
            raise ValidationError("Topic must be at least 3 characters long")
        
        if len(cleaned_topic) > 200:
            raise ValidationError("Topic must be less than 200 characters")
        
        # Check for potentially harmful content
        if re.search(r'[<>"\']', cleaned_topic):
            logger.warning(f"Topic contains special characters: {cleaned_topic}")
            # Remove potentially harmful characters
            cleaned_topic = re.sub(r'[<>"\']', '', cleaned_topic)
            # Clean up any double spaces that might result
            cleaned_topic = re.sub(r'\s+', ' ', cleaned_topic).strip()
        
        logger.info(f"Topic validated: '{cleaned_topic}'")
        return cleaned_topic
    
    @staticmethod
    def validate_output_data(data: Any) -> bool:
        """
        Validate output data from agents
        
        Args:
            data: Output data to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not data:
            logger.error("Output data is empty")
            return False
        
        if isinstance(data, str) and len(data.strip()) < 10:
            logger.error("Output data is too short")
            return False
        
        return True
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Sanitize filename for safe file operations
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Remove or replace invalid characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        sanitized = re.sub(r'\s+', '_', sanitized)
        sanitized = sanitized.strip('._')
        
        # Ensure filename is not empty
        if not sanitized:
            sanitized = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return sanitized

class ErrorHandler:
    """Centralized error handling utilities"""
    
    @staticmethod
    def handle_api_error(error: Exception, context: str = "") -> str:
        """
        Handle API-related errors with appropriate logging and user messages
        
        Args:
            error: The exception that occurred
            context: Additional context about where the error occurred
            
        Returns:
            User-friendly error message
        """
        error_type = type(error).__name__
        error_msg = str(error)
        
        logger.error(f"API Error in {context}: {error_type} - {error_msg}")
        
        # Provide user-friendly error messages
        if "api key" in error_msg.lower() or "authentication" in error_msg.lower():
            return "Authentication failed. Please check your API key in the .env file."
        elif "rate limit" in error_msg.lower():
            return "Rate limit exceeded. Please wait a moment and try again."
        elif "quota" in error_msg.lower():
            return "API quota exceeded. Please check your usage limits."
        elif "network" in error_msg.lower() or "connection" in error_msg.lower():
            return "Network error. Please check your internet connection and try again."
        else:
            return f"An error occurred while processing your request: {error_msg}"
    
    @staticmethod
    def handle_validation_error(error: ValidationError, context: str = "") -> str:
        """
        Handle validation errors with appropriate logging
        
        Args:
            error: The validation error
            context: Additional context
            
        Returns:
            User-friendly error message
        """
        logger.warning(f"Validation Error in {context}: {str(error)}")
        return f"Input validation failed: {str(error)}"
    
    @staticmethod
    def handle_general_error(error: Exception, context: str = "") -> str:
        """
        Handle general errors with appropriate logging
        
        Args:
            error: The exception
            context: Additional context
            
        Returns:
            User-friendly error message
        """
        error_type = type(error).__name__
        error_msg = str(error)
        
        logger.error(f"General Error in {context}: {error_type} - {error_msg}")
        return f"An unexpected error occurred: {error_msg}"

class FileManager:
    """File management utilities with error handling"""
    
    @staticmethod
    def ensure_output_directory(directory: str) -> bool:
        """
        Ensure output directory exists, create if necessary
        
        Args:
            directory: Directory path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                logger.info(f"Created output directory: {directory}")
            return True
        except (OSError, PermissionError) as e:
            logger.error(f"Failed to create output directory {directory}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error creating output directory {directory}: {str(e)}")
            return False
    
    @staticmethod
    def save_output(content: str, filename: str, directory: str = "outputs") -> Optional[str]:
        """
        Save output content to file with error handling
        
        Args:
            content: Content to save
            filename: Output filename
            directory: Output directory
            
        Returns:
            Full file path if successful, None otherwise
        """
        try:
            # Ensure directory exists
            if not FileManager.ensure_output_directory(directory):
                return None
            
            # Sanitize filename
            safe_filename = InputValidator.sanitize_filename(filename)
            
            # Add timestamp if configured
            from config import config
            if config.output_config["include_timestamp"]:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                name, ext = os.path.splitext(safe_filename)
                safe_filename = f"{name}_{timestamp}{ext}"
            
            # Ensure .txt extension
            if not safe_filename.endswith('.txt'):
                safe_filename += '.txt'
            
            filepath = os.path.join(directory, safe_filename)
            
            # Write content to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Output saved to: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to save output to {filename}: {str(e)}")
            return None

class RetryHandler:
    """Retry mechanism for API calls"""
    
    @staticmethod
    def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
        """
        Decorator for retrying functions on failure
        
        Args:
            max_retries: Maximum number of retry attempts
            delay: Delay between retries in seconds
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except Exception as e:
                        last_exception = e
                        if attempt < max_retries:
                            logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay}s: {str(e)}")
                            import time
                            time.sleep(delay)
                        else:
                            logger.error(f"All {max_retries + 1} attempts failed")
                
                raise last_exception
            return wrapper
        return decorator
