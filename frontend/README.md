# AI Scheduling Assistant (Multi-Agent)

## 🌐 Live Hosted App URL
**Frontend (Vercel):** (https://ai-scheduling-efkj5h3kp-wardabatool1411-1107s-projects.vercel.app)

## 🏗️ Architecture & Technical Implementation
This project demonstrates a decoupled full-stack application. The user interface is hosted securely on Vercel, while the backend orchestration (Python Flask, LangGraph agents, and SQLite memory/DB) is designed to run locally. 

### How to Test Locally:
1. Clone this repository.
2. Navigate to the `backend` folder and install dependencies: `pip install -r requirements.txt`
3. Create a `.env` file in the backend folder and add your API key: `GROQ_API_KEY=your_key_here`
4. Start the server: `python app.py` (Runs on http://127.0.0.1:5000)
5. Open the **Live Vercel URL** provided above. The React UI will automatically route requests to the local Python API.