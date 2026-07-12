import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv


load_dotenv()

from agent import graph


app = Flask(__name__)


CORS(app)

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    API endpoint to handle incoming chat messages.
    Expects a JSON payload with 'message' and 'thread_id'.
    """
    data = request.json
    user_message = data.get("message")
    
    # Thread ID is crucial for LangGraph's SQLite memory to track different users/sessions
    thread_id = data.get("thread_id", "default_session_1") 
    
    if not user_message:
        return jsonify({"error": "Message is required."}), 400

    try:
        # Pass the thread_id configuration for state persistence
        config = {"configurable": {"thread_id": thread_id}}
        
        # Format the input as a LangChain HumanMessage
        input_message = HumanMessage(content=user_message)
        
        # Execute the agent graph
        result = graph.invoke({"messages": [input_message]}, config=config)
        
        # Extract the messages list from the final state
        messages = result.get("messages", [])
        
        # Retrieve the last AI message, ignoring any internal 'TRANSFER' routing messages
        final_response = "I encountered an error processing your request."
        for msg in reversed(messages):
            if msg.type == "ai" and msg.content and msg.content != "TRANSFER":
                final_response = msg.content
                break
                
        return jsonify({"response": final_response})
        
    except Exception as e:
        print(f"Backend Error: {e}")
        return jsonify({"error": "An internal server error occurred."}), 500


if __name__ == '__main__':
    # Run the server on port 5000
    app.run(debug=True, port=5000)