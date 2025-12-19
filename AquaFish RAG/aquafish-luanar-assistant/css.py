import streamlit as st

def load_css():
    """Load CSS styles for AquaFish Malawi theme"""
    css_styles = """
    <style>
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1E3A8A 0%, #1E40AF 100%) !important;
        }
        
        [data-testid="stSidebar"] * {
            color: white !important;
        }
        
        /* Header styling */
        .main-header {
            background: linear-gradient(135deg, #0891B2 0%, #1E3A8A 100%);
            padding: 10px 0;
            margin-bottom: 20px;
            border-radius: 0 0 12px 12px;
        }
        
        /* Chat messages */
        .stChatMessage {
            border-radius: 15px !important;
            padding: 15px 20px !important;
            margin-bottom: 15px !important;
        }
        
        .stChatMessage[data-testid="user"] {
            background-color: #F0F9FF !important;
            margin-left: auto !important;
            max-width: 80% !important;
        }
        
        .stChatMessage[data-testid="assistant"] {
            background-color: #F0FDFA !important;
            margin-right: auto !important;
            max-width: 80% !important;
        }
        
        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #0891B2 0%, #0D9488 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(8, 145, 178, 0.3);
        }
        
        .stButton > button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.1) !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
        }
        
        .stButton > button[kind="secondary"]:hover {
            background: rgba(255, 255, 255, 0.2) !important;
        }
        
        /* Expander */
        .streamlit-expanderHeader {
            background-color: rgba(255, 255, 255, 0.1) !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            margin: 5px 0 !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
        }
        
        .streamlit-expanderHeader:hover {
            background-color: rgba(255, 255, 255, 0.15) !important;
        }
        
        /* Input fields */
        .stTextInput input, .stTextArea textarea {
            border-radius: 8px !important;
            border: 1px solid #D1D5DB !important;
        }
        
        /* Chat input */
        .stChatInput input {
            border-radius: 25px !important;
            border: 2px solid #0891B2 !important;
            padding: 12px 20px !important;
        }
        
        .stChatInput input:focus {
            border-color: #0D9488 !important;
            box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.2) !important;
        }
        
        /* Custom container styling */
        [data-testid="stExpander"] {
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 8px !important;
            margin: 10px 0 !important;
        }
        
        /* Make avatars circular */
        .stAvatar {
            border-radius: 50% !important;
            border: 2px solid white !important;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2) !important;
        }
        
        /* Better file uploader */
        [data-testid="stFileUploader"] {
            border: 2px dashed #0891B2 !important;
            border-radius: 10px !important;
            padding: 20px !important;
            background: rgba(8, 145, 178, 0.05) !important;
        }
        
        /* Divider */
        hr {
            border: none !important;
            height: 1px !important;
            background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.2), transparent) !important;
            margin: 20px 0 !important;
        }
        
        /* Chat history buttons */
        [data-testid="stButton"] button {
            text-align: left !important;
            justify-content: flex-start !important;
        }
        
        /* Slider styling */
        .stSlider [data-baseweb="slider"] {
            color: #0891B2 !important;
        }
        
        /* Responsive design */
        @media (max-width: 768px) {
            .stChatMessage {
                max-width: 90% !important;
            }
            
            [data-testid="stSidebar"] {
                min-width: 250px !important;
            }
        }
    </style>
    """
    st.markdown(css_styles, unsafe_allow_html=True)