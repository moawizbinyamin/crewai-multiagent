#!/usr/bin/env python3
"""
Basic testing framework for CrewAI project
Tests core functionality, error handling, and validation
"""

import unittest
import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock
from config import Config
from utils import InputValidator, ErrorHandler, FileManager, ValidationError

class TestInputValidator(unittest.TestCase):
    """Test input validation functionality"""
    
    def test_validate_topic_valid(self):
        """Test valid topic validation"""
        valid_topics = [
            "Artificial Intelligence",
            "Climate Change",
            "Python Programming",
            "Machine Learning in Healthcare"
        ]
        
        for topic in valid_topics:
            with self.subTest(topic=topic):
                result = InputValidator.validate_topic(topic)
                self.assertEqual(result, topic.strip())
    
    def test_validate_topic_invalid(self):
        """Test invalid topic validation"""
        invalid_topics = [
            "",  # Empty
            "  ",  # Whitespace only
            "ab",  # Too short
            "a" * 201,  # Too long
        ]
        
        for topic in invalid_topics:
            with self.subTest(topic=topic):
                with self.assertRaises(ValidationError):
                    InputValidator.validate_topic(topic)
    
    def test_validate_topic_sanitization(self):
        """Test topic sanitization"""
        test_cases = [
            ("  AI & ML  ", "AI & ML"),
            ("Python<script>", "Pythonscript"),
            ("Data Science'", "Data Science"),
        ]
        
        for input_topic, expected in test_cases:
            with self.subTest(input=input_topic):
                result = InputValidator.validate_topic(input_topic)
                self.assertEqual(result, expected)
    
    def test_sanitize_filename(self):
        """Test filename sanitization"""
        test_cases = [
            ("test file.txt", "test_file.txt"),
            ("file<>name", "file__name"),
            ("", "output_20240101_120000"),  # Will use timestamp
        ]
        
        for input_name, expected_pattern in test_cases:
            with self.subTest(input=input_name):
                result = InputValidator.sanitize_filename(input_name)
                if expected_pattern == "output_20240101_120000":
                    # Check if it starts with output_ and has timestamp format
                    self.assertTrue(result.startswith("output_"))
                    self.assertTrue(len(result) > 10)
                else:
                    self.assertEqual(result, expected_pattern)

class TestErrorHandler(unittest.TestCase):
    """Test error handling functionality"""
    
    def test_handle_api_error_authentication(self):
        """Test API error handling for authentication issues"""
        error = Exception("Invalid API key")
        result = ErrorHandler.handle_api_error(error, "test context")
        self.assertIn("Authentication failed", result)
    
    def test_handle_api_error_rate_limit(self):
        """Test API error handling for rate limiting"""
        error = Exception("Rate limit exceeded")
        result = ErrorHandler.handle_api_error(error, "test context")
        self.assertIn("Rate limit exceeded", result)
    
    def test_handle_validation_error(self):
        """Test validation error handling"""
        error = ValidationError("Invalid input")
        result = ErrorHandler.handle_validation_error(error, "test context")
        self.assertIn("Input validation failed", result)
    
    def test_handle_general_error(self):
        """Test general error handling"""
        error = Exception("Something went wrong")
        result = ErrorHandler.handle_general_error(error, "test context")
        self.assertIn("unexpected error", result)

class TestFileManager(unittest.TestCase):
    """Test file management functionality"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_ensure_output_directory(self):
        """Test directory creation"""
        new_dir = os.path.join(self.test_dir, "new_directory")
        
        # Directory should not exist initially
        self.assertFalse(os.path.exists(new_dir))
        
        # Create directory
        result = FileManager.ensure_output_directory(new_dir)
        self.assertTrue(result)
        self.assertTrue(os.path.exists(new_dir))
    
    def test_save_output_success(self):
        """Test successful file saving"""
        content = "Test content"
        filename = "test_output"
        
        result = FileManager.save_output(content, filename, self.test_dir)
        
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(result))
        
        # Verify content
        with open(result, 'r', encoding='utf-8') as f:
            saved_content = f.read()
        self.assertEqual(saved_content, content)
    
    def test_save_output_invalid_directory(self):
        """Test file saving with invalid directory"""
        content = "Test content"
        filename = "test_output"
        # Use a path that will definitely fail on Windows
        invalid_dir = "C:\\invalid\\path\\that\\does\\not\\exist\\and\\has\\very\\long\\path"
        
        # Mock the ensure_output_directory to return False
        with patch.object(FileManager, 'ensure_output_directory', return_value=False):
            result = FileManager.save_output(content, filename, invalid_dir)
            self.assertIsNone(result)

class TestConfig(unittest.TestCase):
    """Test configuration management"""
    
    @patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'})
    def test_config_initialization_valid(self):
        """Test config initialization with valid environment"""
        config = Config()
        self.assertEqual(config.gemini_api_key, 'test_key')
    
    @patch.dict(os.environ, {}, clear=True)
    def test_config_initialization_missing_key(self):
        """Test config initialization with missing API key"""
        with self.assertRaises(ValueError):
            Config()
    
    @patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'})
    def test_crew_config_defaults(self):
        """Test crew configuration defaults"""
        config = Config()
        crew_config = config.crew_config
        
        self.assertIn('verbose', crew_config)
        self.assertIn('memory', crew_config)
        self.assertIn('max_rpm', crew_config)
        self.assertIn('max_execution_time', crew_config)
    
    @patch.dict(os.environ, {
        'GEMINI_API_KEY': 'test_key',
        'CREW_MAX_RPM': '20',
        'GEMINI_TEMPERATURE': '0.5'
    })
    def test_config_environment_override(self):
        """Test environment variable overrides"""
        config = Config()
        
        self.assertEqual(config.crew_config['max_rpm'], 20)
        self.assertEqual(config.gemini_model_config['temperature'], 0.5)

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete workflow"""
    
    @patch.dict(os.environ, {'GEMINI_API_KEY': 'test_key'})
    def test_config_and_validation_integration(self):
        """Test integration between config and validation"""
        config = Config()
        validator = InputValidator()
        
        # Test that config loads properly
        self.assertIsNotNone(config.gemini_api_key)
        
        # Test that validation works with config
        valid_topic = "Test Topic"
        validated = validator.validate_topic(valid_topic)
        self.assertEqual(validated, valid_topic)
    
    def test_error_handling_chain(self):
        """Test error handling chain"""
        # Simulate a validation error
        try:
            InputValidator.validate_topic("")
        except ValidationError as e:
            error_msg = ErrorHandler.handle_validation_error(e, "test")
            self.assertIn("validation failed", error_msg.lower())

def run_tests():
    """Run all tests with detailed output"""
    print("🧪 Running CrewAI Project Tests")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestInputValidator,
        TestErrorHandler,
        TestFileManager,
        TestConfig,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print(f"❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        for failure in result.failures:
            print(f"FAIL: {failure[0]}")
        for error in result.errors:
            print(f"ERROR: {error[0]}")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
