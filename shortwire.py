"""Shortwire -- one compact-output instruction for every cloud LLM.

Output compression usually lives in a plugin for one specific tool. Shortwire
instead travels with the request itself: a fixed instruction appended to the
system prompt that tells the model to answer short, dense and without frills,
as far as the work allows. Because it is just a string, it works the same on
every provider -- OpenRouter (Nemotron), Groq, Gemini, Cloudflare Workers AI,
Z.ai (GLM) -- and on anything else that speaks a system prompt.

Switch it per task: ON for routine work (the default), OFF when you want the
model's full, worked-out prose.

No dependencies, no network, no state: vendor this single file.

    from shortwire import system

    sys = system("You are a code assistant. Reply with code only.")
    # -> that sentence + the compact instruction
    sys = system("You are a code assistant.", on=False)
    # -> that sentence, untouched

Run the self-check:  python -m shortwire
"""

from __future__ import annotations

__all__ = ["SHORTWIRE", "instruction", "system", "PROVIDERS"]
__version__ = "1.0.0"

# The one instruction. Written to survive translation into any chat API:
# it constrains form, never content -- the model may not drop anything the
# answer needs, only the packaging around it.
SHORTWIRE = (
    " Answer compact: short, dense, no frills, as far as the work allows. "
    "No introduction, no conclusion, no restating the task, no apologies. "
    "For code: only what was asked, comments only where the code cannot "
    "speak for itself, no unrequested examples, alternatives or "
    "explanations. Leave out nothing the answer needs."
)


def instruction(on: bool = True) -> str:
    """The raw instruction, or an empty string when switched off."""
    return SHORTWIRE if on else ""


def system(base: str = "", on: bool = True) -> str:
    """Your system prompt with the instruction appended (space-separated).

    `on=False` returns `base` untouched, so the same call site works for both
    modes -- that switch is the whole library."""
    if not on or not base:
        return base + instruction(on)
    return base + SHORTWIRE


# Where the string goes per provider. Shortwire is provider-agnostic; the only
# difference between brains is the field that carries the system prompt.
PROVIDERS = {
    "openrouter": "POST /chat/completions -> messages[0] = "
                  "{'role': 'system', 'content': system(yours)}",
    "groq": "POST /openai/v1/chat/completions -> same OpenAI shape: "
            "messages[0] as the system message",
    "gemini": "POST .../models/{model}:generateContent -> "
              "body['systemInstruction'] = {'parts': [{'text': system(yours)}]}",
    "cloudflare": "POST /accounts/{id}/ai/run/{model} -> "
                  "messages[0] = {'role': 'system', 'content': system(yours)}",
    "zai": "POST /api/anthropic/v1/messages -> body['system'] = system(yours)",
}


if __name__ == "__main__":
    assert instruction() == SHORTWIRE
    assert instruction(False) == ""
    assert system("A.") == "A." + SHORTWIRE
    assert system("A.", on=False) == "A."
    assert system() == SHORTWIRE
    assert system(on=False) == ""
    assert set(PROVIDERS) == {"openrouter", "groq", "gemini", "cloudflare", "zai"}
    assert "leave out nothing" in SHORTWIRE.lower()
    print("shortwire", __version__, "-- self-check OK")
