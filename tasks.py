from crewai import Task
from agents import create_researcher_agent, create_writer_agent, create_editor_agent

def create_research_task(topic: str):
    """Create a research task"""
    researcher = create_researcher_agent()
    
    return Task(
        description=f"""
        Conduct comprehensive research on the topic: {topic}
        
        Your research should include:
        1. Key concepts and definitions
        2. Current trends and developments
        3. Important statistics or data points
        4. Expert opinions and insights
        5. Potential challenges or opportunities
        
        Provide a detailed research report with clear sections and actionable insights.
        """,
        expected_output="A comprehensive research report with key findings, insights, and recommendations",
        agent=researcher
    )

def create_writing_task(research_output: str, topic: str):
    """Create a content writing task"""
    writer = create_writer_agent()
    
    return Task(
        description=f"""
        Based on the research findings, create engaging content about: {topic}
        
        Use the following research data:
        {research_output}
        
        Your content should:
        1. Be engaging and accessible to a general audience
        2. Include a compelling introduction
        3. Present key findings in a logical structure
        4. Include relevant examples or case studies
        5. End with actionable takeaways or conclusions
        
        Write in a clear, professional tone that maintains reader interest.
        """,
        expected_output="A well-structured, engaging article or blog post based on the research findings",
        agent=writer
    )

def create_editing_task(content_output: str, topic: str):
    """Create an editing task"""
    editor = create_editor_agent()
    
    return Task(
        description=f"""
        Review and edit the following content about: {topic}
        
        Content to review:
        {content_output}
        
        Your editing should focus on:
        1. Grammar and spelling corrections
        2. Clarity and readability improvements
        3. Structure and flow optimization
        4. Fact-checking and accuracy verification
        5. Tone and style consistency
        
        Provide the final polished version of the content.
        """,
        expected_output="A polished, error-free final version of the content ready for publication",
        agent=editor
    )
