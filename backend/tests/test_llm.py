from app.llm import MockLLMProvider, OllamaProvider


async def test_mock_llm_provider():
    provider = MockLLMProvider()
    result = await provider.generate([{"role": "user", "content": "hello"}])
    assert result == "This is a mock response from the AI clone."


async def test_ollama_provider_init():
    provider = OllamaProvider(
        base_url="http://localhost:11434/", model="qwen2.5:7b"
    )
    assert provider.base_url == "http://localhost:11434"
    assert provider.model == "qwen2.5:7b"
