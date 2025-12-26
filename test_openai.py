import openai

# Replace this with your actual OpenAI API key
openai.api_key = "your_new_api_key"

try:
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello"}]
    )
    print("Chatbot Response:", response['choices'][0]['message']['content'])
except Exception as e:
    print("Error:", e)