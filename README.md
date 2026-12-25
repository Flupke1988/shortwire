# Shortwire

One compact-output instruction for every cloud LLM.

Output compression usually lives as a plugin inside one specific tool. Shortwire
travels with the request instead: a fixed instruction appended to the system
prompt that tells the model to answer short, dense and without frills, as far
as the work allows. Because it is just a string, it works the same on every
provider that speaks a system prompt — and on anything else.

## Why

Verbose answers cost twice: tokens to generate them, then attention to read
them. A fixed instruction beats per-request nagging: identical wording every
time, so behaviour stays predictable and the prompt stays cacheable. The
instruction constrains only form, never content — it explicitly forbids
dropping anything the answer needs.

Measured on a routine coding task (one system prompt, one short answer): the
instruction costs ~100 input tokens per request and cut the answer by ~12%.
On longer answers the savings grow; on short ones you are mainly buying
consistency — no more packaging you did not ask for.

## Use

```python
from shortwire import system

sys = system("You are a code assistant. Reply with code only.")  # compact ON
sys = system("You are a code assistant.", on=False)              # full prose
```

Switch per task: ON for routine work, OFF when you want the model's full,
worked-out text. That `on=` switch is the whole API.

No dependencies, no network, no state. Vendor the single file, or copy the
`SHORTWIRE` string into your own prompt and keep only the wording.

## Where the string goes per provider

Shortwire is provider-agnostic; the only difference between providers is the
field that carries the system prompt.

| Provider | Request field |
|---|---|
| OpenRouter | `messages[0]` as the system message |
| Groq | `messages[0]` as the system message (OpenAI shape) |
| Gemini | `systemInstruction.parts[0].text` |
| Cloudflare Workers AI | `messages[0]` as the system message |
| Z.ai (Anthropic shape) | `system` |

Run the self-check:

    python -m shortwire

## License

MIT — see [LICENSE](LICENSE).
