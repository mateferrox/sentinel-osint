from openai import AsyncOpenAI, OpenAIError
from app.ai.providers.base import (BaseAIProvider, AIProviderError)
from app.ai.context_builder import (ContextBuilder, IntelligenceContext)
from app.ai.prompts import (SYSTEM_PROMPT, build_user_prompt)
from app.core.ai_config import AISettings
from app.models.intelligence import (IntelligenceOutput, AIProviderResult, TokenUsage)


class OpenAIProvider(BaseAIProvider):
    
    def __init__(self, settings: AISettings):
        if (settings.openai_api_key is None or not settings.openai_api_key.get_secret_value()):
            raise ValueError("OpenAI API key is missing")
        
        self.settings = settings
    
    @property
    def name(self) -> str:
        return "openai"

    async def generate(self, context: IntelligenceContext) -> AIProviderResult:
        serialized_context = (ContextBuilder.serialize(context))

        try:
            async with AsyncOpenAI(
                api_key = (self.settings.openai_api_key.get_secret_value()),
                timeout = (self.settings.ai_timeout_seconds),
                max_retries = 1
            ) as client:
                response = await client.responses.parse(
                    model = self.settings.openai_model,
                    input = [
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        },
                        {
                            "role": "user",
                            "content": build_user_prompt(serialized_context)
                        }
                    ],
                    text_format = IntelligenceOutput,
                    max_output_tokens = (self.settings.ai_max_output_tokens),
                    store = False
                )
        
        except OpenAIError as exc:
            raise AIProviderError("OpenAI request failed") from exc
        
        if response.status != "completed":
            raise AIProviderError("AI response was not completed")
        
        output = response.output_parsed

        if output is None:
            raise AIProviderError("No structured AI output returned")

        usage = response.usage

        return AIProviderResult(
            output = output,
            provider = self.name,
            model = response.model,
            usage = TokenUsage(
                input_tokens = (
                    usage.input_tokens
                    if usage else None
                ),
                output_tokens = (
                    usage.output_tokens
                    if usage else None
                ),

                total_tokens = (
                    usage.total_tokens
                    if usage else None
                )
            )
        )