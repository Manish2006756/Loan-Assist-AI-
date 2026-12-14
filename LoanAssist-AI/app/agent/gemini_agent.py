from google import genai
from google.genai import types, errors
import httpx
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tool_registry import declarations
from app.core.config import settings
from app.core.exceptions import AgentUnavailable


class GeminiAgent:
    def generate(self, contents, loan_ids):
        cfg = settings()
        if not cfg.gemini_api_key or not cfg.gemini_api_key.get_secret_value():
            raise AgentUnavailable()
        instruction = SYSTEM_PROMPT + "\nAuthenticated loan references: " + ", ".join(loan_ids)
        options = types.GenerateContentConfig(
            system_instruction=instruction, tools=[types.Tool(function_declarations=declarations())],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
        try:
            with genai.Client(api_key=cfg.gemini_api_key.get_secret_value(),
                              http_options=types.HttpOptions(timeout=cfg.gemini_timeout_seconds * 1000)) as client:
                reply = client.models.generate_content(model=cfg.gemini_model, contents=contents, config=options)
        except (errors.APIError, httpx.HTTPError, TimeoutError, ValueError) as exc:
            raise AgentUnavailable() from exc
        if not reply.candidates or not reply.candidates[0].content:
            raise AgentUnavailable()
        return reply.candidates[0].content
