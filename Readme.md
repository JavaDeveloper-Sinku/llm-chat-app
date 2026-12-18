# Chat AI



A simple LLM chat app built with Python, Streamlit, and SQLite.

<img width="1680" height="1050" alt="Basic_LLM_Chat_Ai_1" src="https://github.com/user-attachments/assets/9db90510-fc96-4b31-a660-3f3ea3a01865" />
<img width="1680" height="1050" alt="Basic_LLM_Chat_Ai" src="https://github.com/user-attachments/assets/32c75d6f-735a-4d1d-bc9a-bce55197ffb3" />



## Features
- Streaming replies
- Multiple chats saved in SQLite
- OpenAI-compatible API (FreeAI)

## Setup
1. `python3 -m venv venv && source venv/bin/activate`
2. `pip install -r requirements.txt`
3. Create `.env` with `FREEAI_API_KEY=your-token`
4. `streamlit run app.py`
