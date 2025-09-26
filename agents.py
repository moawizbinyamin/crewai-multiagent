from crewai import Agent
from config import config
from utils import ErrorHandler, RetryHandler
import logging

logger = logging.getLogger(__name__)

# Define the Gemini LLM with error handling
@RetryHandler.retry_on_failure(max_retries=3, delay=2.0)
def get_gemini_llm():
    """
    Configure Gemini LLM for CrewAI with error handling and retry logic
    
    Returns:
        Configured ChatGoogleGenerativeAI instance
        
    Raises:
        Exception: If LLM configuration fails after retries
    """
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        model_config = config.gemini_model_config
        
        llm = ChatGoogleGenerativeAI(
            model=model_config["model"],
            google_api_key=config.gemini_api_key,
            temperature=model_config["temperature"],
            max_tokens=model_config["max_tokens"]
        )
        
        logger.info(f"Gemini LLM configured successfully with model: {model_config['model']}")
        return llm
        
    except ImportError as e:
        error_msg = "Failed to import langchain_google_genai. Please install it with: pip install langchain-google-genai"
        logger.error(error_msg)
        raise ImportError(error_msg) from e
    except Exception as e:
        error_msg = ErrorHandler.handle_api_error(e, "LLM Configuration")
        logger.error(f"Failed to configure Gemini LLM: {error_msg}")
        raise Exception(error_msg) from e

# Create agents with error handling
def create_researcher_agent():
    """
    Create a research agent with error handling
    
    Returns:
        Configured Agent instance
        
    Raises:
        Exception: If agent creation fails
    """
    try:
        agent = Agent(
            role="Senior Research Analyst",
            goal="Conduct thorough research on given topics and provide comprehensive insights",
            backstory="""You are an experienced research analyst with a keen eye for detail. 
            You excel at gathering information from various sources and synthesizing it into 
            actionable insights. Your research is always thorough, accurate, and well-structured.""",
            verbose=True,
            allow_delegation=False,
            llm=get_gemini_llm()
        )
        logger.info("Researcher agent created successfully")
        return agent
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "Researcher Agent Creation")
        logger.error(f"Failed to create researcher agent: {error_msg}")
        raise Exception(error_msg) from e

def create_writer_agent():
    """
    Create a content writer agent with error handling
    
    Returns:
        Configured Agent instance
        
    Raises:
        Exception: If agent creation fails
    """
    try:
        agent = Agent(
            role="Content Writer",
            goal="Create engaging, well-structured content based on research findings",
            backstory="""You are a skilled content writer with expertise in creating 
            compelling narratives. You have a talent for transforming complex information 
            into accessible, engaging content that resonates with your audience.""",
            verbose=True,
            allow_delegation=False,
            llm=get_gemini_llm()
        )
        logger.info("Writer agent created successfully")
        return agent
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "Writer Agent Creation")
        logger.error(f"Failed to create writer agent: {error_msg}")
        raise Exception(error_msg) from e

def create_editor_agent():
    """
    Create an editor agent with error handling
    
    Returns:
        Configured Agent instance
        
    Raises:
        Exception: If agent creation fails
    """
    try:
        agent = Agent(
            role="Editor",
            goal="Review and refine content to ensure quality, clarity, and accuracy",
            backstory="""You are a meticulous editor with years of experience in 
            content review and refinement. You have an excellent command of language 
            and a sharp eye for detail, ensuring that all content meets high standards 
            of quality and clarity.""",
            verbose=True,
            allow_delegation=False,
            llm=get_gemini_llm()
        )
        logger.info("Editor agent created successfully")
        return agent
    except Exception as e:
        error_msg = ErrorHandler.handle_general_error(e, "Editor Agent Creation")
        logger.error(f"Failed to create editor agent: {error_msg}")
        raise Exception(error_msg) from e
