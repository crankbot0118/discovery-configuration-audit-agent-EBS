import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv(override=True)

model=init_chat_model(
    model='qwen/qwen3.8-27b',
    model_provider='groq'
)

# #testing
# response=model.invoke("fetch me 5 latest news on AI")
# print(response.content)