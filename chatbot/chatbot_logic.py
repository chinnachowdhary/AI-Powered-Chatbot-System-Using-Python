import g4f

def get_chatbot_response(user_message):
    try:
        # ✅ Detect if the user is asking for code in any programming language
        if any(lang in user_message.lower() for lang in ["python", "java", "c++", "javascript", "html", "css", "c#", "ruby", "php", "go", "swift", "kotlin", "r"]):
            response = g4f.ChatCompletion.create(
                model=g4f.models.gpt_4,
                messages=[
                    {"role": "system", "content": "You are an expert programming assistant."},
                    {"role": "user", "content": f"Write a complete solution for: {user_message}"}
                ]
            )
            
            if isinstance(response, str):
                formatted_response = f"""
                ```{user_message.split()[0]}
                {response.strip()}
                ```
                """
                return formatted_response + "\n\n**Explanation:**\n" + "Here is a detailed explanation of the program..."
            
            return str(response)

        # ✅ If it's not a coding question, process normally
        response = g4f.ChatCompletion.create(
            model=g4f.models.gpt_4,
            messages=[{"role": "user", "content": user_message}]
        )

        return response if isinstance(response, str) else str(response)
    
    except Exception as e:
        print("Chatbot Error:", e)
        return "Sorry, the chatbot is temporarily unavailable."
