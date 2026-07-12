import requests

url = "http://127.0.0.1:5000/api/chat"

# We are acting as a user asking to book an appointment
payload = {
    "message": "Hi, I want to book an appointment for tomorrow.",
    "thread_id": "user_123"
}

print("Sending request to LangGraph Agent...")
try:
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("\nAgent's Reply:")
        print(response.json().get("response"))
    else:
        print(f"\nError: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"\nConnection Error: {e}")