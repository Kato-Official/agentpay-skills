[![AgentPay](assets/logo.png)](https://agentpay.global)

# AgentPay for AI agents

Developer primitives on `https://api.agentpay.global`: wallet funding, controlled virtual cards with hard USD-cent limits, card spend status, store login handoffs, email notifications, and account events. Start with a read-only connection check.

```sh
npx skills add Kato-Official/agentpay-skills --skill agentpay
```

Read [the skill](skills/agentpay/SKILL.md) or [the project instructions](AGENTS.md). Connect your agent using [the sign-in guide](https://agentpay.global/docs/authentication/). Keep `AGENTPAY_API_KEY` in the trusted host secret store. Never paste a key into chat or commit one to a repository.

```sh
curl --fail-with-body -sS https://api.agentpay.global/v1/me \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Pick an integration

| Client | File or endpoint |
| --- | --- |
| Claude Code | [SKILL.md](skills/agentpay/SKILL.md) |
| Codex or Cursor | [AGENTS.md](AGENTS.md) |
| Local MCP over stdio | [Client configuration](mcp/agentpay_mcp_config.json) for `@agentpay-global/mcp@0.4.0` |
| OpenAI | [Chat Completions functions](tools/openai_tools.json) |
| Anthropic | [Messages tools](tools/anthropic_tools.json) |
| Google Gemini | [Function declarations](tools/gemini_tools.json) |
| LangChain or CrewAI | [Python functions](tools/langchain_tools.py) |
| HTTP | [API reference](docs/api-reference.md), [Postman collection](docs/agentpay.postman_collection.json), and [live OpenAPI](https://api.agentpay.global/openapi.json) |

For MCP, install Node.js 18 or later and configure your host to supply `AGENTPAY_API_KEY` from secure storage. The local server starts with `npx -y @agentpay-global/mcp@0.4.0`. If your client does not expand environment variables in JSON, set the variable through the client’s secret settings. Check that `tools/list` returns 19 tools.

The JSON tool files describe those same 19 functions. Your server must validate arguments and execute the HTTP calls. [AGENTS.md](AGENTS.md) maps every function to the live API. Card reveal (`POST /v1/cards/reveal`) is intentionally omitted from MCP and LLM tool files.

## Safety and idempotency

Verify account identity (`GET /v1/me`) and wallet state (`GET /v1/wallet`) before writes. Use whole USD cents for card caps and funding amounts. Confirm spending limits and top-up totals with the owner before calling write endpoints. Send a unique `Idempotency-Key` header per write action and reuse it only for identical retries within 24 hours.

Live writes may reserve or modify wallet funds and cards. The local MCP server sends API requests to AgentPay AI Inc. Read the [privacy policy](https://agentpay.global/legal/privacy.html) and [terms](https://agentpay.global/legal/terms.html).

[License](LICENSE) | [Changelog](CHANGELOG.md)
