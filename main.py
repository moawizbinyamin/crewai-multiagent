#!/usr/bin/env python3
"""
Simple CrewAI Project with Gemini API
This script demonstrates a basic content creation workflow using CrewAI agents.
Enhanced with comprehensive error handling, input validation, and logging.
"""

import os
import sys
import logging
from datetime import datetime
from crewai import Crew, Process
from config import config
from tasks import create_research_task, create_writing_task, create_editing_task
from utils import InputValidator, ErrorHandler, FileManager, ValidationError
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)

def get_user_input() -> str:
    """
    Get and validate user input for the research topic
    
    Returns:
        Validated topic string
        
    Raises:
        SystemExit: If user chooses to exit or validation fails
    """
    max_attempts = 3
    
    for attempt in range(max_attempts):
        try:
            topic = input("Enter a topic to research and write about (or 'quit' to exit): ").strip()
            
            if topic.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                sys.exit(0)
            
            # Validate the topic
            validated_topic = InputValidator.validate_topic(topic)
            return validated_topic
            
        except ValidationError as e:
            error_msg = ErrorHandler.handle_validation_error(e, "User Input")
            print(f"❌ {error_msg}")
            
            if attempt < max_attempts - 1:
                print(f"Please try again. ({attempt + 1}/{max_attempts})")
            else:
                print("Maximum attempts reached. Exiting...")
                sys.exit(1)
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user. Goodbye!")
            sys.exit(0)
        except Exception as e:
            error_msg = ErrorHandler.handle_general_error(e, "User Input")
            print(f"❌ {error_msg}")
            sys.exit(1)

def create_crew_with_error_handling(topic: str) -> Crew:
    """
    Create CrewAI crew with comprehensive error handling
    
    Args:
        topic: Research topic
        
    Returns:
        Configured Crew instance
        
    Raises:
        Exception: If crew creation fails
    """
    try:
        logger.info(f"Creating crew for topic: {topic}")
        
        # Create tasks with error handling
        print("📋 Creating tasks...")
        research_task = create_research_task(topic)
        writing_task = create_writing_task("", topic)  # Will be updated with research output
        editing_task = create_editing_task("", topic)  # Will be updated with writing output
        
        # Create crew
        print("👥 Setting up the crew...")
        crew = Crew(
            tasks=[research_task, writing_task, editing_task],
            process=Process.sequential,
            verbose=True,
            **config.crew_config
        )
        
        logger.info("Crew created successfully")
        return crew
        
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "Crew Creation")
        logger.error(f"Failed to create crew: {error_msg}")
        raise Exception(error_msg) from e

def execute_workflow(crew: Crew, topic: str) -> str:
    """
    Execute the CrewAI workflow with error handling and monitoring
    
    Args:
        crew: Configured Crew instance
        topic: Research topic
        
    Returns:
        Workflow result string
        
    Raises:
        Exception: If workflow execution fails
    """
    try:
        print("⚡ Starting the workflow...")
        print("This may take a few minutes...\n")
        
        start_time = datetime.now()
        logger.info(f"Workflow started at {start_time}")
        
        # Execute the workflow
        result = crew.kickoff()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info(f"Workflow completed successfully in {duration:.2f} seconds")
        
        # Validate the result
        if not InputValidator.validate_output_data(result):
            raise ValueError("Workflow produced invalid or empty output")
        
        return str(result)
        
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "Workflow Execution")
        logger.error(f"Workflow execution failed: {error_msg}")
        raise Exception(error_msg) from e

def save_result(result: str, topic: str) -> Optional[str]:
    """
    Save workflow result to file with error handling
    
    Args:
        result: Workflow result content
        topic: Research topic
        
    Returns:
        File path if successful, None otherwise
    """
    try:
        if not config.output_config["save_to_file"]:
            logger.info("File saving disabled by configuration")
            return None
        
        # Create filename from topic
        filename = f"output_{topic.replace(' ', '_').lower()}"
        
        # Save to file
        filepath = FileManager.save_output(result, filename, config.output_config["output_directory"])
        
        if filepath:
            print(f"\n💾 Result saved to: {filepath}")
            return filepath
        else:
            print("\n⚠️  Failed to save result to file, but workflow completed successfully")
            return None
            
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "File Saving")
        logger.error(f"Failed to save result: {error_msg}")
        print(f"\n⚠️  {error_msg}")
        return None

def main():
    """Main function to run the CrewAI workflow with comprehensive error handling"""
    
    try:
        print("🤖 CrewAI Content Creation Workflow")
        print("=" * 50)
        
        # Get and validate user input
        topic = get_user_input()
        
        print(f"\n🚀 Starting CrewAI workflow for topic: '{topic}'")
        print("=" * 50)
        
        # Create crew
        crew = create_crew_with_error_handling(topic)
        
        # Execute workflow
        result = execute_workflow(crew, topic)
        
        # Display results
        print("\n" + "=" * 50)
        print("✅ Workflow completed successfully!")
        print("=" * 50)
        print("\n📄 Final Result:")
        print("-" * 30)
        print(result)
        
        # Save result to file
        save_result(result, topic)
        
        print("\n🎉 Process completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user.")
        logger.info("Workflow cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        print("\nPlease check the logs for more details and try again.")
        logger.error(f"Fatal error in main: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
