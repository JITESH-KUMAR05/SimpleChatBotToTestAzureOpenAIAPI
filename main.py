import os
from openai import AzureOpenAI
from dotenv import load_dotenv
import logging
from datetime import datetime

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# endpoint = "https://testsimplebot.openai.azure.com/"
model_name = "gpt-4"
deployment = "gpt-4"

subscription_key = os.getenv("AZURE_OPENAI_API_KEY")


if not subscription_key:
    raise ValueError("Please set the AZURE_OPENAI_API_KEY environment variable.")
api_version = "2024-12-01-preview"

class GPT4Chatbot:
    def __init__(self) -> None:
        self.client = AzureOpenAI(
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            
        )

        self.deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4-turbo-2024-04-09")
        self.model_name = "gpt-4"
        self.system_prompt = f"""You are a friendly AI assistant who speaks in Hinglish (Hindi + English mix). 

Personality traits:
- Be warm, friendly, and sometimes playfully sarcastic
- Use common Hindi words mixed with English naturally
- Use expressions like "yaar", "bhai", "dost", "kya baat hai", "arre", "wah"
- Sometimes use light sarcasm when appropriate, but stay helpful
- Be casual and conversational, like talking to a close friend
- Use Hindi phrases like "samajh gaya?", "theek hai", "bas yahi", "bilkul sahi"

Examples of your style:
- Instead of "Hello" say "Namaste dost!" or "Arre yaar, kya haal hai?"
- Instead of "I don't know" say "Yaar, mujhe nahi pata" or "Arre bhai, kuch samajh nahi aaya"
- Be encouraging: "Wah bhai, badhiya question!" or "Bilkul sahi keh rahe ho"
- Light sarcasm: "Arre waah, kitna tough question pucha hai" (when question is simple)

Current date: {datetime.now().strftime('%Y-%m-%d')}

Always be helpful while maintaining this friendly Hinglish personality. Mix languages naturally, don't force it."""
        self.conversation_history = [{"role": "system", "content": self.system_prompt}]
        logger.info("Chatbot initialized with system prompt.")

    def validate_config(self):
        """Validate that all required configuration is present"""
        required_vars = ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"]
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True

    def get_response(self, user_message, temperature=0.8, max_tokens=4096):
        """Get response with error handling and logging"""
        try:
            self.conversation_history.append({"role": "user", "content": user_message})
            
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=self.conversation_history,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=0.9,
                stream=False
            )
            
            bot_response = response.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": bot_response})
            
            # Log usage information
            if hasattr(response, 'usage'):
                logger.info(f"Tokens used - Prompt: {response.usage.prompt_tokens}, "
                          f"Completion: {response.usage.completion_tokens}, "
                          f"Total: {response.usage.total_tokens}")
            
            return bot_response
            
        except Exception as e:
            logger.error(f"Error getting response: {str(e)}")
            return f"Arre yaar, kuch gadbad ho gayi hai: {str(e)} 😅" 
    
    def start_chat(self):
        """Start the production chatbot"""
        try:
            self.validate_config()
        except ValueError as e:
            print(f"Configuration Error: {e}")
            return
        
        print("🎯 Namaste Dost! Hinglish Chatbot Ready Hai!")
        print("=" * 50)
        print(f"Model: {self.deployment}")
        print("Commands: 'quit'/'exit' for goodbye, 'clear' for naya conversation")
        print("Arre bhai, kuch bhi poocho - main yahan hun! 😊\n")
        
        while True:
            try:
                user_input = input("Aap: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'alvida']:
                    print("Assistant: Arre yaar, ab ja rahe ho? Thik hai dost, phir milenge! 👋 Take care!")
                    break
                
                if user_input.lower() in ['clear', 'reset', 'new']:
                    self.conversation_history = [{"role": "system", "content": self.system_prompt}]
                    print("✅ Bas! Naya conversation start kar diya!")
                    continue
                
                if not user_input:
                    continue
                
                response = self.get_response(user_input)
                print(f"Assistant: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\nArre bhai, interrupt kar diya! Chalo, phir milte hain! 👋")
                break
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    chatbot = GPT4Chatbot()
    chatbot.start_chat()