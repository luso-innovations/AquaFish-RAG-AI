# 🐟 AquaFish LUANAR AI Assistant

An intelligent assistant specializing in Aquaculture and Fisheries information for LUANAR (Lilongwe University of Agriculture and Natural Resources).

## Features
- 🤖 AI-powered responses about aquaculture and fisheries
- 📚 Document upload and processing
- 💬 Chat history management
- 🔐 Secure API key storage
- 📱 WhatsApp integration ready

## Deployment to Streamlit Cloud

1. **Get NVIDIA API Key**: Register at [build.nvidia.com](https://build.nvidia.com/)
2. **Create Streamlit Secrets**: Add your API key to `.streamlit/secrets.toml`
3. **Deploy**: Connect your GitHub repo to [Streamlit Cloud](https://streamlit.io/cloud)

## Local Development
```bash
pip install -r requirements.txt
streamlit run rag4.py