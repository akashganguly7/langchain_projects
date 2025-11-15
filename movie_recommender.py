from config import AWS_SECRET_ACCESS_KEY, AWS_ACCESS_KEY_ID, AWS_SESSION_TOKEN

import streamlit as st
from langchain_aws import ChatBedrock
from langchain.prompts import PromptTemplate
import os
import re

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

def set_movie_recommendation_prompt_template():
    return PromptTemplate(
        input_variables=["genre"],
        template="Suggest me 5 movies in the genre of {genre}. Just names, no other text."
    )

def set_movie_review_prompt_template():
    return PromptTemplate(
        input_variables=["movie_name"],
        template="Give me a detailed review, rating, and key information about the movie {movie_name}. Include plot summary, cast, director, and critical reception."
    )

def parse_movie_names(response_text):
    """Parse movie names from the LLM response"""
    movies = []
    for line in response_text.split("\n"):
        line = line.strip()
        if line:
            # Remove numbering (1., 2., etc.) and dashes
            line = re.sub(r'^\d+[\.\)]\s*', '', line)  # Remove "1. " or "1) "
            line = re.sub(r'^-\s*', '', line)  # Remove "- "
            line = line.strip()
            if line:
                movies.append(line)
    return movies

def main():
    set_aws_credentials()
    llm = initialize_llm()
    prompt_movie_recommendation = set_movie_recommendation_prompt_template()
    prompt_movie_review = set_movie_review_prompt_template()
    
    # Initialize session state
    if 'selected_movie' not in st.session_state:
        st.session_state.selected_movie = None
    if 'movie_list' not in st.session_state:
        st.session_state.movie_list = []
    if 'current_genre' not in st.session_state:
        st.session_state.current_genre = None
    if 'review_cache' not in st.session_state:
        st.session_state.review_cache = {}
    
    st.title("🎬 Movie Recommender")
    st.write("Enter your favorite movie genre and get personalized movie recommendations")
    
    # Add a dropdown for the movie genres
    genre = st.selectbox("Select a movie genre", ["Action", "Comedy", "Drama", "Horror", "Suspense", "Romance", "Sci-Fi", "Thriller"])

    # Reset movie list if genre changes
    if genre != st.session_state.current_genre:
        st.session_state.movie_list = []
        st.session_state.selected_movie = None
        st.session_state.current_genre = genre

    if genre:
        # Get movie recommendations
        get_recommendations = st.button("Get Recommendations", type="primary")
        
        if get_recommendations or st.session_state.movie_list:
            if not st.session_state.movie_list or get_recommendations:
                with st.spinner("Fetching movie recommendations..."):
                    response = llm.invoke(prompt_movie_recommendation.format(genre=genre))
                    st.session_state.movie_list = parse_movie_names(response.content)
                    st.session_state.selected_movie = None  # Reset selection when getting new recommendations
            
            if st.session_state.movie_list:
                st.subheader("📽️ Recommended Movies")
                st.markdown("---")
                
                # Display movies as clickable buttons
                cols = st.columns(2)
                for idx, movie in enumerate(st.session_state.movie_list):
                    col = cols[idx % 2]
                    if col.button(f"🎥 {movie}", key=f"movie_{idx}", use_container_width=True):
                        st.session_state.selected_movie = movie
                        st.rerun()
                
                st.markdown("---")
                
                # Show review section if a movie is selected
                if st.session_state.selected_movie:
                    st.subheader(f"📝 Review: {st.session_state.selected_movie}")
                    
                    # Check if review is cached
                    if st.session_state.selected_movie in st.session_state.review_cache:
                        st.markdown(st.session_state.review_cache[st.session_state.selected_movie])
                    else:
                        with st.spinner(f"Fetching review for {st.session_state.selected_movie}..."):
                            review_response = llm.invoke(prompt_movie_review.format(movie_name=st.session_state.selected_movie))
                            review_content = review_response.content
                            st.session_state.review_cache[st.session_state.selected_movie] = review_content
                            st.markdown(review_content)
                    
                    # Button to clear selection
                    if st.button("Clear Selection", key="clear_selection"):
                        st.session_state.selected_movie = None
                        st.rerun()


if __name__ == "__main__":
    main()
