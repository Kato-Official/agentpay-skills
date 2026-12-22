# Changelog

All notable changes to the AgentPay skill, MCP configuration, plugin manifests, and framework tool definitions in this repository. Packages have their own versions on npm and PyPI.

## 0.4.0

- Pinned the local MCP server to 0.4.0 for the same 19 tools across clients.
- Aligned all skills, MCP server tools, plugin manifests, and framework tool snippets with live developer primitives in `https://api.agentpay.global/openapi.json`.
- Kept owner identity, wallet funding (card/stablecoin top-ups and bank transfers), controlled virtual card lifecycle (issue, list, get, limit, freeze, unfreeze, close), card spend status (`GET /v1/cards/spend`), email notifications/linking, store login handoffs (`/v1/stores/connections`, `/v1/stores/connect`, `/v1/stores/check`, `/v1/stores/disconnect`), developer health/usage endpoints, and account events/webhooks.
- Removed deprecated surfaces from developer skills, MCP tools, and snippets.
- Kept card number and CVV reveal (`POST /v1/cards/reveal`) strictly outside MCP and LLM tool definitions.
- Updated `@agentpay-global/mcp`, `@get-agentpay/mcp`, and Claude/Codex plugin manifests to `0.4.0`.

## 2026-11-25, the API address is api.agentpay.global

- The base URL is `https://api.agentpay.global`.
- Claim and owner handoff pages are served on `https://claim.agentpay.global`.
- Matches `@agentpay-global/sdk` 0.3.1 and PyPI `agentpay-global` 0.3.1.

## 2026-10-31, AgentPay

- Renamed repository to `Kato-Official/agentpay-skills`, skill to `agentpay`, key variable to `AGENTPAY_API_KEY`, and packages to `@agentpay-global/sdk`, `@agentpay-global/mcp`, and `agentpay-global`.
- Matches `@agentpay-global/sdk` 0.3.0, `@agentpay-global/mcp` 0.3.0, and PyPI `agentpay-global` 0.3.0.

## 2026-09-26

- Initial public release of the `agentpay` skill (`SKILL.md`), `AGENTS.md`, MCP config, Anthropic/OpenAI/Gemini/LangChain tool files, and API reference.
