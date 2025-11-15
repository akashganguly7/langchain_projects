from config import AWS_SECRET_ACCESS_KEY, AWS_ACCESS_KEY_ID, AWS_SESSION_TOKEN

import streamlit as st
from langchain_aws import ChatBedrock
from langchain.prompts import PromptTemplate
import os
import re
import glob
from pptx import Presentation

def set_aws_credentials():
    os.environ['AWS_ACCESS_KEY_ID'] = AWS_ACCESS_KEY_ID
    os.environ['AWS_SECRET_ACCESS_KEY'] = AWS_SECRET_ACCESS_KEY
    os.environ['AWS_SESSION_TOKEN'] = AWS_SESSION_TOKEN

def initialize_llm():
    return ChatBedrock(
        model_id="anthropic.claude-3-sonnet-20240229-v1:0",
        region_name="eu-west-1",
        credentials_profile_name=None  # Use environment variables instead
    )

def load_pptx_content(file_path):
    """Extract text content from PowerPoint file"""
    try:
        prs = Presentation(file_path)
        content = []
        for i, slide in enumerate(prs.slides, 1):
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text = shape.text.strip()
                    if text:
                        slide_text.append(text)
            if slide_text:
                content.append(f"Slide {i}: " + " | ".join(slide_text))
        return "\n\n".join(content)
    except Exception as e:
        st.error(f"Error loading PowerPoint: {e}")
        return None

def load_all_pptx_from_directory(directory_path):
    """Load all PowerPoint files from a directory and combine their content"""
    all_content = []
    pptx_files = glob.glob(os.path.join(directory_path, "*.pptx"))
    pptx_files.sort()  # Sort alphabetically for consistent ordering
    
    if not pptx_files:
        return None
    
    for file_path in pptx_files:
        file_name = os.path.basename(file_path)
        content = load_pptx_content(file_path)
        if content:
            all_content.append(f"\n\n{'='*80}\n")
            all_content.append(f"FILE: {file_name}\n")
            all_content.append(f"{'='*80}\n\n")
            all_content.append(content)
    
    return "\n".join(all_content) if all_content else None

def set_question_prompt_template():
    return PromptTemplate(
        input_variables=["category", "difficulty"],
        template="""Generate ONE quiz question in the category of {category} with difficulty level: {difficulty}.

Difficulty Guidelines:
- Easy: Basic facts, straightforward questions, common knowledge
- Medium: Requires some understanding, may involve connecting concepts
- Hard: Complex questions, requires deep knowledge, may involve analysis or critical thinking

Format your response EXACTLY as follows:
QUESTION: [the question text]
OPTIONS:
A) [option A]
B) [option B]
C) [option C]
D) [option D]
ANSWER: [the correct answer letter and explanation]

Make sure the question matches the {difficulty} difficulty level!"""
    )

def set_data_alliance_prompt_template():
    return PromptTemplate(
        input_variables=["slide_content", "difficulty"],
        template="""Based on the following content from the Data Alliance AHM (All Hands Meeting) slides, generate ONE quiz question with difficulty level: {difficulty}.

SLIDE CONTENT:
{slide_content}

Difficulty Guidelines:
- Easy: Simple facts, numbers, or basic information directly stated in the slides
- Medium: Requires understanding of concepts, relationships between ideas, or moderate analysis
- Hard: Complex analysis, requires connecting multiple concepts, deep understanding, or critical thinking about implications

Generate a question that tests understanding of the key information, facts, numbers, or concepts mentioned in these slides.

Format your response EXACTLY as follows:
QUESTION: [the question text]
OPTIONS:
A) [option A]
B) [option B]
C) [option C]
D) [option D]
ANSWER: [the correct answer letter and explanation]

Make sure the question is based on actual information from the slides and matches the {difficulty} difficulty level!"""
    )

def parse_question_response(response_text):
    """Parse question and answer from LLM response"""
    question_data = {
        "question": "",
        "options": {},
        "answer": "",
        "full_text": response_text
    }
    
    lines = response_text.split("\n")
    current_section = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith("QUESTION:"):
            question_data["question"] = line.replace("QUESTION:", "").strip()
        elif line.startswith("OPTIONS:"):
            current_section = "options"
        elif line.startswith("ANSWER:"):
            question_data["answer"] = line.replace("ANSWER:", "").strip()
            current_section = "answer"
        elif current_section == "options" and re.match(r'^[A-D]\)', line):
            # Extract option letter and text
            match = re.match(r'^([A-D])\)\s*(.+)', line)
            if match:
                option_letter = match.group(1)
                option_text = match.group(2)
                question_data["options"][option_letter] = option_text
    
    return question_data

def main():
    set_aws_credentials()
    llm = initialize_llm()
    prompt_question = set_question_prompt_template()
    prompt_data_alliance = set_data_alliance_prompt_template()
    
    # Initialize session state
    if 'current_question' not in st.session_state:
        st.session_state.current_question = None
    if 'current_category' not in st.session_state:
        st.session_state.current_category = None
    if 'current_difficulty' not in st.session_state:
        st.session_state.current_difficulty = "Medium"
    if 'show_answer' not in st.session_state:
        st.session_state.show_answer = False
    if 'question_data' not in st.session_state:
        st.session_state.question_data = None
    if 'pptx_content' not in st.session_state:
        st.session_state.pptx_content = None
    
    st.title("🎄 Christmas Quiz with AI")
    st.write("Select a category and difficulty level, then get AI-generated quiz questions, one at a time!")
    
    # Add a dropdown for the quiz categories
    category = st.selectbox(
        "Select a quiz category", 
        ["Christmas", "World Politics", "Sports", "Movies/TV Shows", "Pop Culture", "General Knowledge", "Data Alliance"]
    )
    
    # Add difficulty level selector
    difficulty = st.selectbox(
        "Select difficulty level",
        ["Easy", "Medium", "Hard"],
        index=["Easy", "Medium", "Hard"].index(st.session_state.current_difficulty) if st.session_state.current_difficulty in ["Easy", "Medium", "Hard"] else 1
    )

    # Reset question if category or difficulty changes
    category_changed = category != st.session_state.current_category
    difficulty_changed = difficulty != st.session_state.current_difficulty
    
    if category_changed or difficulty_changed:
        st.session_state.current_question = None
        st.session_state.current_category = category
        st.session_state.current_difficulty = difficulty
        st.session_state.show_answer = False
        st.session_state.question_data = None
        # Only reset PPTX content when category changes, not difficulty
        if category_changed:
            st.session_state.pptx_content = None

    # Load PPTX content for Data Alliance category
    if category == "Data Alliance" and st.session_state.pptx_content is None:
        pptx_directory = "Data Alliance AHM"
        with st.spinner("Loading all Data Alliance slides from directory..."):
            st.session_state.pptx_content = load_all_pptx_from_directory(pptx_directory)
            if st.session_state.pptx_content is None:
                st.error("Could not load Data Alliance slides. Please check the directory path.")
            else:
                # Show how many files were loaded
                file_count = len(glob.glob(os.path.join(pptx_directory, "*.pptx")))
                st.success(f"✅ Loaded {file_count} PowerPoint file(s) from Data Alliance AHM directory")

    if category:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            get_question = st.button("🎯 Get New Question", type="primary", use_container_width=True)
        
        with col2:
            if st.session_state.current_question:
                next_question = st.button("➡️ Next Question", use_container_width=True)
            else:
                next_question = False
        
        # Generate new question
        if get_question or next_question:
            with st.spinner(f"Generating a {difficulty} {category} question..."):
                if category == "Data Alliance":
                    # Use Data Alliance prompt with slide content and difficulty
                    if st.session_state.pptx_content:
                        # Use all content (Claude can handle large contexts)
                        # If needed, we can truncate but let's try full content first
                        content_to_use = st.session_state.pptx_content
                        response = llm.invoke(prompt_data_alliance.format(
                            slide_content=content_to_use,
                            difficulty=difficulty
                        ))
                    else:
                        st.error("Data Alliance slides not loaded. Please try again.")
                        st.stop()
                else:
                    # Use regular prompt for other categories with difficulty
                    response = llm.invoke(prompt_question.format(
                        category=category,
                        difficulty=difficulty
                    ))
                
                st.session_state.question_data = parse_question_response(response.content)
                st.session_state.current_question = True
                st.session_state.show_answer = False
                st.rerun()
        
        # Display current question
        if st.session_state.current_question and st.session_state.question_data:
            st.markdown("---")
            
            # Display question with difficulty indicator
            col_title, col_difficulty = st.columns([3, 1])
            with col_title:
                st.subheader("📝 Question")
            with col_difficulty:
                difficulty_colors = {
                    "Easy": "🟢",
                    "Medium": "🟡", 
                    "Hard": "🔴"
                }
                difficulty_emoji = difficulty_colors.get(difficulty, "⚪")
                st.markdown(f"**{difficulty_emoji} {difficulty}**")
            
            question_text = st.session_state.question_data.get("question", "")
            if question_text:
                st.markdown(f"**{question_text}**")
            else:
                # Fallback: show full text if parsing failed
                st.markdown(st.session_state.question_data.get("full_text", ""))
            
            # Display options
            options = st.session_state.question_data.get("options", {})
            if options:
                st.markdown("\n**Options:**")
                for letter in sorted(options.keys()):
                    st.markdown(f"**{letter})** {options[letter]}")
            else:
                # Fallback: try to extract from full text
                full_text = st.session_state.question_data.get("full_text", "")
                if "OPTIONS:" in full_text or "A)" in full_text:
                    st.markdown("\n**Options:**")
                    # Extract options from full text
                    for line in full_text.split("\n"):
                        if re.match(r'^[A-D]\)', line.strip()):
                            st.markdown(f"**{line.strip()}**")
            
            st.markdown("---")
            
            # Button to show answer
            if not st.session_state.show_answer:
                if st.button("💡 Show Answer", type="secondary", use_container_width=True):
                    st.session_state.show_answer = True
                    st.rerun()
            else:
                # Display answer
                answer = st.session_state.question_data.get("answer", "")
                if answer:
                    st.success(f"**Answer:** {answer}")
                else:
                    # Fallback: try to extract from full text
                    full_text = st.session_state.question_data.get("full_text", "")
                    if "ANSWER:" in full_text:
                        answer_line = [line for line in full_text.split("\n") if "ANSWER:" in line]
                        if answer_line:
                            st.success(f"**Answer:** {answer_line[0].replace('ANSWER:', '').strip()}")
                    else:
                        st.info("Answer not found in response. Full response:")
                        st.markdown(st.session_state.question_data.get("full_text", ""))
                
                # Option to get next question
                st.markdown("---")
                if st.button("🎯 Get Next Question", type="primary", use_container_width=True):
                    st.session_state.show_answer = False
                    st.session_state.current_question = None
                    st.rerun()


if __name__ == "__main__":
    main()
