import os
import time
import streamlit as st
import pickle
from langchain_nvidia_ai_endpoints import ChatNVIDIA, NVIDIAEmbeddings
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import CharacterTextSplitter
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from PIL import Image
import base64
import io
import re

# Import CSS
import css

# 1. INITIALIZATION - AQUAFISH LUANAR AI ASSISTANT
st.set_page_config(
    page_title="AquaFish LUANAR AI Assistant",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
css.load_css()

# Function to load and encode images
@st.cache_data
def load_image_base64(image_path, size=(30, 30)):
    """Load image and convert to base64 with resizing"""
    try:
        if os.path.exists(image_path):
            img = Image.open(image_path)
            
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            img = img.resize(size, Image.Resampling.LANCZOS)
            
            # Convert to base64
            buffered = io.BytesIO()
            img.save(buffered, format="PNG")
            return base64.b64encode(buffered.getvalue()).decode()
    except Exception as e:
        print(f"Error loading image {image_path}: {e}")
    return None

# Load logos
luanar_logo_b64 = load_image_base64("luanar_logo.png", size=(40, 40))
whatsapp_logo_b64 = load_image_base64("whatsapp.png", size=(20, 20))
aquafish_logo_b64 = load_image_base64("aquafish_logo.png", size=(40, 40))

# 2. SIDEBAR - REORGANIZED WITH CHAT HISTORY FIRST
with st.sidebar:
    # AquaFish Logo and Header
    sidebar_html = """
    <div style="text-align: center; padding: 15px 0;">
        <div style="display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 10px;">
            <div style="width: 50px; height: 50px; border-radius: 50%; overflow: hidden; display: flex; align-items: center; justify-content: center; background: white; border: 2px solid #3B82F6; padding: 5px;">
    """
    
    if aquafish_logo_b64:
        sidebar_html += f'<img src="data:image/png;base64,{aquafish_logo_b64}" style="width: 100%; height: 100%; object-fit: contain;">'
    else:
        sidebar_html += "🐟"
    
    sidebar_html += """
            </div>
            <div>
                <h3 style="color: white; margin: 0; font-size: 1.2rem;">AquaFish LUANAR</h3>
                <p style="color: rgba(255, 255, 255, 0.8); margin: 0; font-size: 0.8rem;">
                AI Assistant
                </p>
            </div>
        </div>
    </div>
    """
    st.markdown(sidebar_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # CHAT CONTROLS SECTION (First as requested)
    st.markdown("### 💬 Chat Controls")
    
    # Button row for chat actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🆕 New Chat", use_container_width=True, type="primary"):
            if "messages" in st.session_state:
                st.session_state.messages = []
            st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
            if "messages" in st.session_state:
                st.session_state.messages = []
                st.rerun()
    
    st.markdown("---")
    
    # CHAT HISTORY SECTION
    st.markdown("#### 📚 Chat History")
    
    if "chat_sessions" not in st.session_state:
        st.session_state.chat_sessions = []
    
    # Display recent chats
    if st.session_state.chat_sessions:
        for i, session in enumerate(st.session_state.chat_sessions[-8:]):  # Show last 8
            # Create a compact display for each chat session
            chat_time = session.get('time', '')
            chat_preview = session.get('preview', '')[:25] + "..." if len(session.get('preview', '')) > 25 else session.get('preview', '')
            
            col1, col2, col3 = st.columns([5, 1, 1])
            with col1:
                if st.button(f"💬 {chat_preview}", 
                            key=f"load_chat_{i}", 
                            help=f"Click to load this chat from {chat_time}",
                            use_container_width=True):
                    st.session_state.messages = session["messages"]
                    st.rerun()
            with col2:
                st.markdown(f"<div style='color: rgba(255,255,255,0.7); font-size: 0.8rem; text-align: center;'>{chat_time}</div>", 
                           unsafe_allow_html=True)
            with col3:
                if st.button("❌", key=f"delete_{i}", help="Delete this chat"):
                    st.session_state.chat_sessions.pop(i)
                    st.rerun()
    else:
        st.markdown("""
        <div style="text-align: center; padding: 20px; color: rgba(255,255,255,0.6);">
            <p>No previous chats yet</p>
            <p style="font-size: 0.8rem;">Start a new conversation!</p>
        </div>
        """, unsafe_allow_html=True)
    
    # WhatsApp Button after chat history
    st.markdown("---")
    
    whatsapp_button_html = """
    <div style="text-align: center; margin: 20px 0;">
        <a href="https://wa.me/" target="_blank" style="text-decoration: none; display: inline-block;">
            <div style="background: linear-gradient(135deg, #25D366 0%, #128C7E 100%); 
                        color: white; 
                        padding: 12px 20px; 
                        border-radius: 25px;
                        display: flex; 
                        align-items: center; 
                        justify-content: center;
                        gap: 10px;
                        font-weight: 500;
                        box-shadow: 0 4px 12px rgba(37, 211, 102, 0.3);
                        transition: all 0.3s ease;">
                <div style="width: 24px; height: 24px; border-radius: 50%; overflow: hidden; display: flex; align-items: center; justify-content: center; background: white;">
    """
    
    if whatsapp_logo_b64:
        whatsapp_button_html += f'<img src="data:image/png;base64,{whatsapp_logo_b64}" style="width: 70%; height: 70%; object-fit: contain;">'
    else:
        whatsapp_button_html += "💬"
    
    whatsapp_button_html += """
                </div>
                <span>Chat on WhatsApp</span>
            </div>
        </a>
        <p style="color: rgba(255, 255, 255, 0.7); font-size: 0.8rem; margin-top: 8px;">
            Chat with AquaFish LUANAR AI Assistant
        </p>
    </div>
    """
    
    st.markdown(whatsapp_button_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # SETTINGS SECTION (After chat history)
    st.markdown("### ⚙️ Settings")
    
    # API Configuration
    with st.expander("🔐 API Configuration", expanded=True):
        api_key = st.text_input("NVIDIA API Key", type="password", 
                              placeholder="Enter your API key",
                              label_visibility="collapsed")
        if api_key:
            os.environ["NVIDIA_API_KEY"] = api_key
            st.success("✓ API configured")
        else:
            st.info("Enter API key to enable AI")
    
    # Document Processing
    with st.expander("📁 Document Upload", expanded=False):
        DOCS_DIR = os.path.abspath("./aquafish_docs")
        os.makedirs(DOCS_DIR, exist_ok=True)
        
        uploaded_files = st.file_uploader(
            "Upload AquaFish documents",
            accept_multiple_files=True,
            type=["pdf", "docx", "txt", "csv", "xlsx"],
            label_visibility="collapsed"
        )
        
        if st.button("📤 Process Documents", use_container_width=True):
            if uploaded_files:
                with st.spinner("Processing..."):
                    for uploaded_file in uploaded_files:
                        with open(os.path.join(DOCS_DIR, uploaded_file.name), "wb") as f:
                            f.write(uploaded_file.getbuffer())
                    st.success(f"Processed {len(uploaded_files)} document(s)")
    
    # Model Selection
    with st.expander("🤖 AI Model", expanded=False):
        model_option = st.selectbox(
            "Select Model",
            [
                "meta/llama-3.1-405b-instruct",
                "meta/llama-3.1-70b-instruct",
                "meta/llama-3-70b-instruct",
                "mistralai/mistral-large"
            ],
            index=0,
            label_visibility="collapsed"
        )
        
        # Add temperature control
        temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
        st.caption("Higher = more creative, Lower = more focused")

# 3. MAIN INTERFACE - AQUAFISH FOCUSED
# Create header HTML
header_html = """
<div class="main-header">
    <div style="display: flex; align-items: center; gap: 15px; max-width: 900px; margin: 0 auto; padding: 15px 20px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="width: 50px; height: 50px; border-radius: 50%; overflow: hidden; display: flex; align-items: center; justify-content: center; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1); padding: 5px;">
"""

if luanar_logo_b64:
    header_html += f'<img src="data:image/png;base64,{luanar_logo_b64}" style="width: 100%; height: 100%; object-fit: contain;">'
else:
    header_html += "🏛️"

header_html += """
            </div>
            <div>
                <h1 style="color: white; margin: 0; font-size: 2rem; font-weight: 700;">AquaFish LUANAR AI Assistant</h1>
                <p style="color: rgba(255, 255, 255, 0.95); margin: 5px 0 0 0; font-size: 0.95rem;">
                    Ask me about aquaculture, fisheries, research, and training in Malawi
                </p>
            </div>
        </div>
    </div>
</div>
"""

st.markdown(header_html, unsafe_allow_html=True)

# 4. WELCOME MESSAGE - Simple Streamlit components instead of complex HTML
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display welcome message if no messages
if len(st.session_state.messages) == 0:
    with st.chat_message("assistant", avatar="🐟"):
        # Create a nice welcome card using columns
        col1, col2 = st.columns([1, 5])
        with col1:
            if aquafish_logo_b64:
                st.markdown(f'<div style="width: 60px; height: 60px; border-radius: 50%; overflow: hidden; display: flex; align-items: center; justify-content: center; background: #EFF6FF; padding: 5px; margin: auto;"><img src="data:image/png;base64,{aquafish_logo_b64}" style="width: 100%; height: 100%; object-fit: contain;"></div>', unsafe_allow_html=True)
            else:
                st.markdown("<div style='text-align: center; font-size: 2rem;'>🐟</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown("### 🎣 Welcome to the AquaFish LUANAR AI Assistant!")
            st.markdown("I specialize in Aquaculture and Fisheries information at LUANAR's **Aquaculture & Fisheries Department** and **AquaFish Center**.")
        
        st.divider()
        
        # Information cards in a grid
        st.markdown("#### 📚 What I can help you with:")
        
        cols = st.columns(3)
        topics = [
            ("🎓 Academic Programs", "Degree programs, courses, and certifications"),
            ("🐟 Aquaculture Practices", "Fish farming techniques and best practices"),
            ("🌊 Fisheries Management", "Lake fisheries, river systems, conservation"),
            ("🔬 Research Projects", "Ongoing aquaculture research and innovations"),
            ("🏫 AquaFish Center", "Training facilities and laboratories"),
            ("👩‍🌾 Farmer Training", "Extension services and capacity building")
        ]
        
        for i, (title, description) in enumerate(topics):
            with cols[i % 3]:
                with st.container():
                    st.markdown(f"**{title}**")
                    st.caption(description)
        
        st.divider()
        
        # Quick start suggestions
        with st.expander("💡 **Quick Start Questions**", expanded=True):
            st.markdown("Try asking me about:")
            st.markdown("- 📝 **Admissions requirements** for aquaculture programs at LUANAR")
            st.markdown("- 🎣 **Best practices** for tilapia farming in Malawi")
            st.markdown("- 🔬 **Latest research** on Lake Malawi fisheries")
            st.markdown("- 🏫 **Training programs** offered at AquaFish Center")
            st.markdown("- 💰 **Scholarship opportunities** for fisheries students")
        
        # Add this as the first message
        welcome_content = """
I'm your AquaFish LUANAR AI Assistant! I can help you with information about:

**🎓 Academic Programs**
- Degree programs, courses, and certifications

**🐟 Aquaculture Practices**
- Fish farming techniques and best practices

**🌊 Fisheries Management**
- Lake fisheries, river systems, conservation

**🔬 Research Projects**
- Ongoing aquaculture research and innovations

**🏫 AquaFish Center**
- Training facilities and laboratories

**👩‍🌾 Farmer Training**
- Extension services and capacity building

What would you like to know about AquaFish in Malawi today?
"""
        st.session_state.messages.append({
            "role": "assistant", 
            "content": welcome_content,
            "avatar": "🐟"
        })

# Display chat messages
for message in st.session_state.messages:
    avatar = message.get("avatar", "🐟")
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# 5. VECTOR STORE LOGIC
vectorstore = None
vector_store_path = "aquafish_vectorstore.pkl"

if os.path.exists(vector_store_path):
    try:
        with open(vector_store_path, "rb") as f:
            vectorstore = pickle.load(f)
    except:
        pass

# 6. AI MODEL INITIALIZATION with improved prompt for better formatting
if api_key:
    try:
        llm = ChatNVIDIA(
            model=model_option,
            temperature=0.7,
            top_p=0.9,
            max_tokens=2000
        )
        
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are the AquaFish LUANAR AI Assistant. You specialize in Aquaculture and Fisheries information for LUANAR (Lilongwe University of Agriculture and Natural Resources).

CRITICAL FORMATTING REQUIREMENTS:
1. ALWAYS structure your response with clear sections using headings
2. Use bullet points (- or •) for lists and comparisons
3. Use **bold** for key terms, species names, and measurements
4. Use emojis at the start of sections (🐟, 🎣, 🌊, 🔬, 📏, etc.)
5. Keep paragraphs short (2-3 sentences maximum)
6. Separate sections with blank lines
7. Use tables or comparisons when appropriate

RESPONSE STRUCTURE EXAMPLE:
For a question about fish species:
🐟 **Main Answer Section** (brief direct answer)
📏 **Size & Measurements** (with bullet points)
🌊 **Habitat & Distribution** 
🎣 **Fishing & Commercial Importance**
🔬 **Research & Conservation**
💡 **Additional Information**

SPECIALIZATION:
1. **Aquaculture & Fisheries Department** at LUANAR
2. **AquaFish Center** (training and research facility)
3. **Fisheries in Malawi** (Lake Malawi, Lake Chilwa, Shire River)
4. **Aquaculture species** (Tilapia, Catfish, etc.)
5. **Research and innovation** in aquaculture
6. **Farmer training** and extension services
7. **Fisheries management** and conservation

Provide accurate, practical information focused on Malawi's context. Be specific about:
- Local species and their requirements
- Malawi's water bodies and their characteristics
- LUANAR's specific programs and facilities
- Government policies and regulations in Malawi
- Climate considerations for Malawi

Context from documents: {context}

If you don't know something, admit it and suggest where to find the information.

FORMAT YOUR RESPONSE WITH:
- Clear section headings with emojis
- Bullet points for lists
- Bold text for important terms
- Proper spacing between sections
- Short, readable paragraphs"""),
            ("human", "Question: {input}")
        ])
        
        chain = prompt_template | llm | StrOutputParser()
        st.session_state.llm_ready = True
    except Exception as e:
        st.error(f"Failed to initialize AI model: {e}")
        st.session_state.llm_ready = False
else:
    st.session_state.llm_ready = False
    if not api_key:
        st.sidebar.info("🔐 Enter API key in the sidebar to enable AI responses")

# 7. FORMATTED RESPONSE GENERATION
def generate_response(prompt):
    if not st.session_state.get('llm_ready', False):
        return """🔑 **API Key Required**

**Please enter your NVIDIA API key** in the **API Configuration** section of the sidebar to enable AI responses about AquaFish LUANAR.

Once configured, I'll be happy to help you with information about:

🎓 **Academic Programs** at LUANAR
🐟 **Aquaculture Practices** in Malawi
🌊 **Fisheries Management** in local water bodies
🔬 **Research Projects** and innovations
🏫 **AquaFish Center** training facilities
👩‍🌾 **Farmer Training** programs"""
    
    try:
        context = ""
        if vectorstore:
            docs = vectorstore.as_retriever(
                search_kwargs={"k": 3}
            ).get_relevant_documents(prompt)
            context = "\n\n".join(d.page_content for d in docs[:3])
        
        response = chain.invoke({
            "input": prompt,
            "context": context if context else "General AquaFish LUANAR information including LUANAR Aquaculture & Fisheries Department and AquaFish Center"
        })
        
        # Format the response with better structure
        formatted_response = format_response(response)
        
        return formatted_response
        
    except Exception as e:
        return f"""⚠️ **Error Generating Response**

**Sorry, there was an error processing your request.**

**Error Details:** {str(e)}

**Please try:**
1. Checking your API key is valid
2. Trying again in a moment
3. Asking a different question"""

def format_response(response_text):
    """Format the response text with better paragraph structure"""
    # Clean up the response
    response_text = response_text.strip()
    
    # Split into lines
    lines = response_text.split('\n')
    
    formatted_lines = []
    for i, line in enumerate(lines):
        line = line.strip()
        
        if not line:
            # Keep empty lines for paragraph spacing
            formatted_lines.append('')
            continue
            
        # Check if line is a heading (starts with emoji and bold)
        if re.match(r'^[🐟🎣🌊🔬📏🏫👩‍🌾🎓💰💡📝]+', line):
            # It's a heading with emoji
            formatted_lines.append(f"**{line}**")
        elif line.startswith('**') and line.endswith('**'):
            # Already bold, keep as is
            formatted_lines.append(line)
        elif len(line) < 100 and (':' in line or line.endswith(':')):
            # Likely a heading or subheading
            formatted_lines.append(f"**{line}**")
        elif line.startswith(('- ', '• ', '* ')):
            # Bullet point
            formatted_lines.append(line)
        else:
            # Regular paragraph - add as is
            formatted_lines.append(line)
    
    # Join with proper spacing
    formatted_response = '\n\n'.join(formatted_lines)
    
    # Add header if not already present
    if not formatted_response.startswith('🐟 **AquaFish LUANAR Assistant**'):
        formatted_response = f"""🐟 **AquaFish LUANAR Assistant**

{formatted_response}"""
    
    return formatted_response

# 8. CHAT INPUT AT BOTTOM
st.markdown("---")
st.markdown('<div style="text-align: center; color: #6B7280; margin: 20px 0; font-size: 0.9rem;">💬 Ask about tilapia farming, fisheries management, AquaFish Center training...</div>', unsafe_allow_html=True)

if prompt := st.chat_input("Type your AquaFish question here..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Add to messages
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Generate and display assistant response
    with st.chat_message("assistant", avatar="🐟"):
        with st.spinner("🔍 Researching AquaFish information..."):
            response = generate_response(prompt)
            
            # Display with typing effect
            message_placeholder = st.empty()
            full_response = ""
            
            # Typewriter effect - character by character for smooth flow
            for char in response:
                full_response += char
                time.sleep(0.003)  # Faster typing speed
                message_placeholder.markdown(full_response + "▌")
            
            # Remove trailing cursor
            message_placeholder.markdown(full_response)
    
    # Add assistant response to messages
    st.session_state.messages.append({
        "role": "assistant", 
        "content": full_response,
        "avatar": "🐟"
    })
    
    # Save chat session with timestamp
    if "chat_sessions" not in st.session_state:
        st.session_state.chat_sessions = []
    
    timestamp = time.strftime("%I:%M %p")  # Format like 02:30 PM
    
    st.session_state.chat_sessions.append({
        "time": timestamp,
        "preview": prompt[:30],
        "messages": st.session_state.messages.copy()
    })
    
    # Keep only last 10 sessions
    if len(st.session_state.chat_sessions) > 10:
        st.session_state.chat_sessions = st.session_state.chat_sessions[-10:]