import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

# ---------------------------------------------------------------------------
# Chat model setup
#
# Shared model for the EBS Intelligence agent. Importing this module loads
# credentials and builds one chat model that the rest of the project can
# reuse for invoke, stream, batch, tools, and structured output.
# ---------------------------------------------------------------------------

# Read variables from .env into the process environment. override=True makes
# the file win over a value already set in the shell. Groq authentication
# uses GROQ_API_KEY; init_chat_model reads that key for model_provider='groq'.
load_dotenv(override=True)

# Qwen 3.8 27B served by Groq. model_provider selects the Groq client inside
# init_chat_model, so this one call is the provider-specific setup. The
# returned object is the chat model the agent and notebooks call.
model=init_chat_model(
    model='qwen/qwen3.8-27b',
    model_provider='groq'
)

# Manual smoke test. Left commented so importing this module does not send a
# request. Uncomment both lines to confirm the key and model respond.
# #testing
# response=model.invoke("fetch me 5 latest news on AI")
# print(response.content)
