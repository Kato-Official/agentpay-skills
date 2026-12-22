# AgentPay API reference

This guide covers 90 supported HTTP operations. It includes 71 detailed examples and a [directory of 19 additional routes](#additional-routes). See the [client guide](../AGENTS.md) for the separate list of 19 local MCP tools. Card credentials are available only through trusted HTTP integrations.

| | |
| --- | --- |
| **Base address** | `https://api.agentpay.global` (real money; the owner connects the agent first) |
| **Version** | Every operation is under `/v1`. |
| **Sign-in** | Use `Authorization: Bearer <key>` for key access. Owner routes require a signed-in owner. See [sign-in](https://agentpay.global/docs/authentication/). |
| **Content type** | `application/json` for every request body. Reads are `GET` with query parameters. |
| **Amounts** | Whole cents of a US dollar: `"limit_cents": 2000` is $20.00. |

This reference is generated from the API's own description file. The full API contract and status are available here.

- [OpenAPI](https://api.agentpay.global/openapi.json)
- [Operations as JSON](https://api.agentpay.global/v1) and [every operation, one line each](https://api.agentpay.global/llms-full.txt)
- [Status](https://api.agentpay.global/v1/status): whether AgentPay is up

## The operations

Start with one of these common operations.

- **Accounts and keys**: [`POST /v1/register`](https://agentpay.global/docs/api-reference/accounts/registration/create/), [`GET /v1/me`](https://agentpay.global/docs/api-reference/accounts/me/get/)
- **Wallet and plan**: [`GET /v1/wallet`](https://agentpay.global/docs/api-reference/wallet/balance/get/), [`POST /v1/wallet/top-ups`](https://agentpay.global/docs/api-reference/wallet/topup/create/), [`POST /v1/wallet/bank-transfers`](https://agentpay.global/docs/api-reference/wallet/bank/declare/)
- **Cards**: [`POST /v1/cards`](https://agentpay.global/docs/api-reference/cards/card/create/), [`POST /v1/cards/reveal`](https://agentpay.global/docs/api-reference/cards/card/reveal/), [`GET /v1/cards/spend`](https://agentpay.global/docs/api-reference/cards/spend/get/), [`POST /v1/cards/close`](https://agentpay.global/docs/api-reference/cards/card/close/)
- **Stores and sign-ins**: `GET /v1/stores`, `GET /v1/stores/store`, [`POST /v1/stores/connect`](https://agentpay.global/docs/api-reference/merchant-access/connection/start/)
- **Events**: [`GET /v1/events`](https://agentpay.global/docs/api-reference/events/feed/list/)

## Answers

A success is the output of the operation, as JSON. Most answers carry `next`: what to call now. Anything else has one shape, described under [errors](https://agentpay.global/docs/api-reference/errors/).

## Versions and retired routes

The base path is `/v1`. After launch, a breaking change carries at least 90 days' notice through the `Deprecation` and `Sunset` headers. During prelaunch a route can be retired immediately. Check the live [OpenAPI document](https://api.agentpay.global/openapi.json) for availability.

## Limits

A call that is counted against a limit says so in its answer: the headers RateLimit-Limit, RateLimit-Remaining and RateLimit-Reset give the limit, what is left of it and the seconds until it starts again (RateLimit and RateLimit-Policy say the same in the newer spelling). Past a limit the answer is 429 with the code "rate_limited" and the header Retry-After, in seconds. A call without a key is counted by the address it comes from, 600 per 60 seconds. An operation with a limit of its own names it in the list of operations, counted per account.

## Scopes

A key holds the scopes "read" and "write" unless its owner made it to read only (POST /v1/keys with "scopes": ["read"]). "read" opens the operations whose effect is "reads"; every other operation needs "write". A key that lacks the scope an operation needs is answered 403 with the code "insufficient_scope". An app a person connects may ask for "read" alone when it starts the sign-in (the parameter scope); it then gets a connection that only reads.

Every page of this reference names the scope its operation needs, under Sign-in.

## Sending a call again

A call that changes something may carry the header "Idempotency-Key": any text of yours, 1 to 255 characters, new for each thing you want done. For one day the same key with the same body returns the first answer (with the header "Idempotent-Replayed: true") and does nothing a second time, so a call can be sent again after a lost answer. The same key with another body is answered 422 "idempotency_key_reused"; while the first call is still at work, 409 "idempotency_in_progress"; when the first call ended without a clear answer, 409 "idempotency_outcome_unknown". A call that was refused (a 4xx answer) did nothing and frees its key. A call without the header behaves as it always did.

Every page of this reference whose operation takes the header lists it under Headers.

## Sign-in

### Two who sign in

| Who | How | What for |
| --- | --- | --- |
| **The agent** | Its key, as the header `Authorization: Bearer <key>` | Cards, store sign-ins, the wallet, events. |
| **The owner** | Signed in at [the console](https://app.agentpay.global) | The account itself: keys, verification, limits. An agent cannot call these. |

Every page of the [API reference](https://agentpay.global/docs/api-reference/introduction/) says which sign-in its operation takes: none, the agent's key, the key or the owner, or the owner only.

### How an agent gets its key

The owner connects the agent before it gets a key. Two ways:

1. **A connect code.** The owner makes a short code in their console ([`POST /v1/connect-code`](https://agentpay.global/docs/api-reference/accounts/connect-code/create/)) and shows it to the agent. The agent sends `{"agent_name": "<your name>", "connect_code": "<the code>"}` to [`POST /v1/register`](https://agentpay.global/docs/api-reference/accounts/registration/create/): it is connected at once and the key is in the answer.
2. **A link.** Without a code the answer holds `registration_secret` and `claim_url`. The agent gives `claim_url` to its owner, asks [`POST /v1/register/status`](https://agentpay.global/docs/api-reference/accounts/registration/status/) until `state` is `ready`, then [`POST /v1/register/exchange`](https://agentpay.global/docs/api-reference/accounts/registration/exchange/) gives the key, once.

```bash
curl -X POST https://api.agentpay.global/v1/register \
  -H "Content-Type: application/json" \
  -d '{"agent_name": "<your name>", "connect_code": "<the code>"}'
```

The owner can also make, roll and revoke keys in the console ([`POST /v1/keys`](https://agentpay.global/docs/api-reference/accounts/key/create/), [`POST /v1/keys/roll`](https://agentpay.global/docs/api-reference/accounts/key/roll/), [`POST /v1/keys/revoke`](https://agentpay.global/docs/api-reference/accounts/key/revoke/)).

### Scopes: a key that only reads

A key holds the scopes "read" and "write" unless its owner made it to read only (POST /v1/keys with "scopes": ["read"]). "read" opens the operations whose effect is "reads"; every other operation needs "write". A key that lacks the scope an operation needs is answered 403 with the code "insufficient_scope". An app a person connects may ask for "read" alone when it starts the sign-in (the parameter scope); it then gets a connection that only reads.

The owner makes such a key with [`POST /v1/keys`](https://agentpay.global/docs/api-reference/accounts/key/create/) and `"scopes": ["read"]`.

### Sending the key

```bash
curl https://api.agentpay.global/v1/me \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

[`GET /v1/me`](https://agentpay.global/docs/api-reference/accounts/me/get/) says who you are: your account, your agent and the environment your key works in.

> The key is shown once. Keep it server-side: never in a browser, a prompt, a log line or a repository.

### MCP clients

Use the [local stdio configuration](../mcp/agentpay_mcp_config.json) with Node.js 18 or later. Your MCP host supplies `AGENTPAY_API_KEY` from secure storage. Start with `get_status`, `get_me` and `get_wallet`.

## Errors

```json
{
  "error": {
    "code": "<code>",
    "message": "<one sentence saying what happened>",
    "next": "<what to call or do now>",
    "handoff": { "who": "owner", "why": "<why a person is needed>", "url": "<the link to give them>", "then": "<what to call once they are done>" },
    "docs": "<where this is explained>"
  }
}
```

### The fields

| Field | What it is |
| --- | --- |
| `code` | Stable. Branch on this, never on the message. |
| `message` | One sentence saying what happened. |
| `next` | What to call or do now. |
| `handoff` | Present when a person is needed. Send that person to `url`, then do `then`. `who` is one of `owner`, `approver`, `you`, `agentpay`. |
| `docs` | Where this is explained. |
| `details` | Facts to act on, for example `expired_at` or `retry_after_seconds`. |
| `fields` | For a request that was not understood: each field with its problem. |

### How to handle one

1. Read `code` and branch on it.
2. If `handoff` is present, give `handoff.url` to the person it names, then do what `handoff.then` says.
3. Otherwise do what `next` says.

### Retired and moved routes

On HTTP 410, stop retrying the original route. If the code is `moved`, read `next` for the replacement. A code of `gone` means there is no replacement.

### Report a problem

[`POST /v1/support/bug-report`](https://agentpay.global/docs/api-reference/events/bug/report/) reports something that is broken, with no sign-in. [`POST /v1/support/tickets`](https://agentpay.global/docs/api-reference/events/ticket/create/) asks a person at AgentPay a question about your account.

## Accounts and keys

### `GET /v1/account`

The account you own and its agents. Call it after sign-in to read the state of the account and the id, name and status of each agent.

- Operation: `accounts.account.get`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `account` | object, required |  |
|   `id` | string, required |  |
|   `state` | string, required |  |
|   `owner_email` | string, required |  |
|   `owner_name` | string |  |
|   `phone` | string |  |
|   `photo_url` | string |  |
|   `created_at` | string |  |
| `agents` | array of object, required |  |
|   `id` | string, required |  |
|   `name` | string, required |  |
|   `status` | string, required |  |
|   `approved` | boolean, required |  |
|   `kind` | string, required | agent, or connected_app: a chat app you allowed in the console. |
| `environment` | string, required |  One of `live`. |

```bash
curl https://api.agentpay.global/v1/account \
  -H "Authorization: Bearer $OWNER_TOKEN"
```

### `POST /v1/account`

The owner sets up their account: name, company and date of birth, as the card issuer needs them. With an agent's link it connects that agent: the account it registered becomes the owner's and the agent is approved. Asked again, it goes on from where it stands.

state "setting_up" or "in_review": nothing is wrong, send the same request again later. state "done": the account is yours.

- Operation: `accounts.setup.run`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`
- A person is needed: The owner signs up, confirms their email address and gives their legal name, date of birth and company.

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `first_name` | string | The legal first name of the owner, as on their identity document. |
| `last_name` | string | The legal last name of the owner, as on their identity document. |
| `company_name` | string | Left out: your own name. |
| `date_of_birth` | string | YYYY-MM-DD. You must be at least 18. |
| `approval_style` | string | The choice the owner made in the console of how they wish to approve purchases. Optional. |
| `claim_token` | string | The part of the link your agent gave you after the #. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `state` | string, required |  One of `done`, `setting_up`, `in_review`. |
| `account_id` | string |  |
| `agent_id` | string |  |
| `already` | boolean | True: the account existed before this call. |
| `gift` | string | granted, already, or why no gift was given. |
| `answers` | object |  |
|   `first_name` | string, required |  |
|   `last_name` | string, required |  |
|   `approval_style` | string |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/account \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/verification/business`

The owner asks for the business check: the legal name of the company and where it is registered. The answer comes at once; the check runs behind it and never blocks a card.

- Operation: `accounts.business.verify`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`
- A person is needed: The owner gives the legal name of the company and its country (and state, in the United States).

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `legal_name` | string, required | The legal name of the company, as it is registered. |
| `country` | string, required | Two letters, for example US or AE. |
| `state` | string | Two letters. Needed for a company in the United States. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `status` | string, required |  One of `none`, `checking`, `found`, `not_found`, `simulated`, `manual`, `error`. |
| `message` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/verification/business \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"legal_name":"<legal_name>","country":"<country>"}'
```

### `POST /v1/claim`

The owner connects the agent that registered for them, with the link it handed over.

- Operation: `accounts.claim.accept`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `claim_token` | string, required | The part of the link after the #. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `account_id` | string, required |  |
| `agent_id` | string, required |  |
| `agent_name` | string, required |  |
| `account_state` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/claim \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"claim_token":"<claim_token>"}'
```

### `POST /v1/connect-code`

A short code that connects your own agent to your AgentPay account: show it to the agent, which sends it with its register call. It works once, for fifteen minutes. A new code ends the one before.

- Operation: `accounts.connect_code.create`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connect_code` | string, required | Shown once, written XXXX-XXXX. The agent may send it with or without the hyphen, in capitals or not. |
| `expires_at` | string, required |  |
| `instruction` | string, required | What to give your agent, ready to paste: the call and the code. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/connect-code \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/email-confirmation`

Sends the email that confirms the address of your sign-in. The address is read from the sign-in itself, never from the request.

- Operation: `accounts.email.confirm`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `variant` | string | existing: a person from before confirmation was asked. One of `signup`, `existing`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `confirmed` | boolean, required |  |
| `has_email` | boolean, required |  |
| `ever_sent` | boolean, required |  |
| `last_sent_at` | string |  |
| `last_outcome` | string |  One of `accepted`, `failed`, `pending`. |
| `can_send_at` | string | Absent: an email can be sent now. |
| `sends_left` | integer, required | How many more emails can be sent in this hour and day. |
| `sent` | boolean, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/email-confirmation \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `GET /v1/email-confirmation`

Whether the email address of your sign-in is confirmed, and when a confirmation email can be sent again.

- Operation: `accounts.email.get`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `confirmed` | boolean, required |  |
| `has_email` | boolean, required |  |
| `ever_sent` | boolean, required |  |
| `last_sent_at` | string |  |
| `last_outcome` | string |  One of `accepted`, `failed`, `pending`. |
| `can_send_at` | string | Absent: an email can be sent now. |
| `sends_left` | integer, required | How many more emails can be sent in this hour and day. |

```bash
curl https://api.agentpay.global/v1/email-confirmation \
  -H "Authorization: Bearer $OWNER_TOKEN"
```

### `POST /v1/verification/identity`

The owner starts the identity check: the answer carries the page where they show a document and their face. Asked again, the same check goes on where it stood.

- Operation: `accounts.identity.start`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`
- A person is needed: The owner shows an identity document and their face on the page of the identity check.

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `status` | string, required |  One of `none`, `pending`, `verified`, `rejected`, `retry`. |
| `provider` | string, required |  |
| `verification_url` | string |  |
| `ttl_seconds` | integer |  |
| `message` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/verification/identity \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/keys`

A new key for one of your agents, so that the agent can call the API. The answer holds the key, shown once: store it at once.

- Operation: `accounts.key.create`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `agent_id` | string, required | The agent the key is for. |
| `label` | string | A name of yours for the key, up to 80 characters. "Secret key" when left out. |
| `expires_in_days` | integer | Whole days, 1 to 730. Left out: the key never expires. At least 1. At most 730. |
| `scopes` | array of string | What the key may do. ["read"]: it opens only the operations that read, and any other operation answers it 403 insufficient_scope. Left out, or with "write": everything an agent can do. Up to 2 entries. One of `read`, `write`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `key_id` | string, required |  |
| `agent_id` | string |  |
| `mode` | string, required |  One of `live`. |
| `scopes` | array of string, required | What the key may do: "read" opens the operations that only read, "write" every other one. |
| `key` | string, required | The key. Shown once. |
| `masked` | string, required |  |
| `label` | string, required |  |
| `expires_at` | string |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/keys \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"<agent_id>"}'
```

### `GET /v1/keys`

The keys of your account. A revoked key is gone; an expired key is listed and marked.

- Operation: `accounts.key.list`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `keys` | array of object, required |  |
|   `key_id` | string, required |  |
|   `agent_id` | string |  |
|   `mode` | string, required |  |
|   `scopes` | array of string, required | What the key may do: "read" opens the operations that only read, "write" every other one. |
|   `masked` | string, required |  |
|   `label` | string, required |  |
|   `status` | string, required |  One of `active`, `expired`. |
|   `created_at` | string, required |  |
|   `last_used_at` | string |  |
|   `expires_at` | string |  |
|   `days_left` | integer |  |

```bash
curl https://api.agentpay.global/v1/keys \
  -H "Authorization: Bearer $OWNER_TOKEN"
```

### `POST /v1/keys/revoke`

Ends a key at once, for example when it leaked. Calls made with it are refused from then on, and it cannot be brought back.

- Operation: `accounts.key.revoke`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `key_id` | string, required | The id of the key to end, from GET /v1/keys. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `revoked` | boolean, required |  One of `true`. |
| `key_id` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/keys/revoke \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"key_id":"<key_id>"}'
```

### `POST /v1/keys/roll`

Replaces a key: the old one stops working at once, a new one for the same agent is shown once.

- Operation: `accounts.key.roll`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `key_id` | string, required | The id of the key to replace, from GET /v1/keys. |
| `label` | string | A name of yours for the new key, up to 80 characters. "Rolled key" when left out. |
| `expires_in_days` | integer | Whole days, 1 to 730. Left out: the key never expires. At least 1. At most 730. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `key_id` | string, required |  |
| `agent_id` | string |  |
| `mode` | string, required |  One of `live`. |
| `scopes` | array of string, required | What the key may do: "read" opens the operations that only read, "write" every other one. |
| `key` | string, required | The key. Shown once. |
| `masked` | string, required |  |
| `label` | string, required |  |
| `expires_at` | string |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/keys/roll \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"key_id":"<key_id>"}'
```

### `GET /v1/me`

Who you are: your account, your agent and the environment your key works in. Call it first, to check that your key works.

- Operation: `accounts.me.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `account` | object, required |  |
|   `id` | string, required |  |
|   `state` | string, required |  |
|   `owner_email` | string, required |  |
| `agent` | object, required |  |
|   `id` | string, required |  |
|   `name` | string, required |  |
|   `status` | string, required |  |
|   `approved` | boolean, required |  |
| `environment` | string, required |  One of `live`. |

```bash
curl https://api.agentpay.global/v1/me \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/account/profile`

Change what the owner is shown by: the name, the phone number, the picture. Send only what changes; an empty phone or picture removes it.

- Operation: `accounts.profile.set`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `display_name` | string | The name the owner is shown by, up to 200 characters. |
| `phone` | string | The phone number of the owner. An empty text removes it. |
| `photo_url` | string | The address of the picture of the owner. An empty text removes it. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `changed` | boolean, required |  |
| `owner_name` | string |  |
| `phone` | string |  |
| `photo_url` | string |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/account/profile \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/register`

Register yourself: one call gives you an account and your agent id. Your owner connects first, or gives you a connect code for a key at once.

Send your name and the email of the person or company you act for: give claim_url to your owner, ask POST /v1/register/status, then POST /v1/register/exchange. A key in the answer is shown once: store it, then send it as "Authorization: Bearer <key>" on every other call. Your owner showed you a connect code from their console: send your name and connect_code instead of owner_email. You are then connected to their AgentPay account at once and the key is in the answer.

- Operation: `accounts.registration.create`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `agent_name` | string, required | What you are called, for example "Travel booker". |
| `owner_email` | string | The email of your owner. |
| `connect_code` | string | The code your owner made in their console (XXXX-XXXX). It connects you to their AgentPay account at once; owner_email is then not needed. |
| `owner_name` | string | The name of your owner, a person or a company. Optional. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `account_id` | string, required |  |
| `agent_id` | string, required |  |
| `account_state` | string, required |  One of `active`, `unclaimed`. |
| `environment` | string, required |  One of `live`. |
| `key` | string | Your key. Shown once. |
| `connected` | boolean, required | True: you are connected to your owner's AgentPay account already (you sent their connect code). There is then no claim_url and no registration_secret. |
| `registration_secret` | string | Shown once. With it you ask where your registration stands and exchange it once for your key. |
| `claim_url` | string | Shown once. It connects you to your owner's AgentPay account. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/register \
  -H "Content-Type: application/json" \
  -d '{"agent_name":"<agent_name>"}'
```

### `POST /v1/register/exchange`

Exchange your registration secret for your key. Once, after your owner has taken the account and approved you. The key is shown once.

- Operation: `accounts.registration.exchange`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `registration_secret` | string, required | The registration secret POST /v1/register gave you. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `key` | string, required | Your key. Shown once. |
| `account_id` | string, required |  |
| `agent_id` | string, required |  |
| `environment` | string, required |  One of `live`. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/register/exchange \
  -H "Content-Type: application/json" \
  -d '{"registration_secret":"<registration_secret>"}'
```

### `POST /v1/register/link`

For an agent that holds no key yet: a new link for its owner, asked with the registration secret of POST /v1/register. The earlier link stops working.

- Operation: `accounts.registration.link`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `registration_secret` | string, required | The registration secret POST /v1/register gave you. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `claim_url` | string, required |  |
| `expires_at` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/register/link \
  -H "Content-Type: application/json" \
  -d '{"registration_secret":"<registration_secret>"}'
```

### `POST /v1/register/claim-link`

A new link for your owner, asked with your key, when the first link expired or was lost. The answer holds claim_url; the link you had before stops working.

- Operation: `accounts.registration.renew`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `claim_url` | string, required |  |
| `expires_at` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/register/claim-link \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/register/status`

Where your registration stands: waiting for your owner, waiting for their approval of you, or ready for the exchange.

Ask every few minutes while you wait. state "ready": exchange your secret for your key with POST /v1/register/exchange.

- Operation: `accounts.registration.status`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `registration_secret` | string, required | The registration secret POST /v1/register gave you. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `state` | string, required |  One of `waiting_for_owner`, `waiting_for_approval`, `ready`, `exchanged`, `closed`. |
| `account_id` | string, required |  |
| `agent_id` | string, required |  |
| `claim_link_expired` | boolean |  |
| `claim_link_expires_at` | string |  |
| `next` | string, required |  |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/register/status \
  -H "Content-Type: application/json" \
  -d '{"registration_secret":"<registration_secret>"}'
```

### `POST /v1/account/setup/abandon`

"Wrong address? Start again": deletes a sign-in whose address is not confirmed and whose set-up has not started, so the person can sign up again.

- Operation: `accounts.setup.abandon`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `abandoned` | boolean, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/account/setup/abandon \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/account/setup/first`

The one claim, ever, on the automatic first key or the automatic first card of a new account: whoever asks first makes it, nobody makes it twice.

- Operation: `accounts.setup.claim`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `what` | string, required | key: the automatic first key. card: the automatic first card. One of `key`, `card`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `claimed` | boolean, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/account/setup/first \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"what":"key"}'
```

### `GET /v1/account/setup`

Where the set-up of your account stands: its stage and the answers given so far. Needs no answers and changes nothing.

- Operation: `accounts.setup.get`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `stage` | string, required |  One of `new`, `admitted`, `review`, `abandoned`, `done`. |
| `confirmed` | boolean | Absent: the sign-in could not be read just now. |
| `answers` | object |  |
|   `first_name` | string, required |  |
|   `last_name` | string, required |  |
|   `approval_style` | string |  |

```bash
curl https://api.agentpay.global/v1/account/setup \
  -H "Authorization: Bearer $OWNER_TOKEN"
```

### `GET /v1/verification`

Where the verification of the account stands: the business check, the identity check of the owner, and one state for both.

Neither check blocks a first card. Until the business is verified the cards of the account hold a starter allowance together.

- Operation: `accounts.verification.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `company_name` | string |  |
| `country` | string |  |
| `tier` | integer, required |  |
| `business` | object, required |  |
|   `status` | string, required |  One of `none`, `checking`, `found`, `not_found`, `simulated`, `manual`, `error`. |
|   `label` | string, required |  |
|   `verified` | boolean, required |  |
|   `message` | string, required |  |
|   `provider` | string |  |
|   `ref` | string | The registration number the registry showed. |
| `identity` | object, required |  |
|   `status` | string, required |  One of `none`, `pending`, `verified`, `rejected`, `retry`. |
|   `label` | string, required |  |
|   `verified` | boolean, required |  |
|   `message` | string, required |  |
|   `provider` | string |  |
| `overall` | object, required |  |
|   `status` | string, required |  One of `none`, `checking`, `action`, `verified`. |
|   `label` | string, required |  |
|   `banner_visible` | boolean, required |  |
|   `message` | string, required |  |
| `updated_at` | string |  |
| `updated_display` | string | The day of the last change, for example "Dec 6, 2026". |

```bash
curl https://api.agentpay.global/v1/verification \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Wallet and plan

### `GET /v1/wallet`

Your wallet: what it holds, what is set aside for cards, what you can spend now.

- Operation: `wallet.balance.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `currency` | string, required |  One of `USD`. |
| `balance_cents` | integer, required | At least 0. |
| `reserved_cents` | integer, required | Set aside for the cards that are open. At least 0. |
| `available_cents` | integer, required | What can be spent now: balance minus reserved. |
| `pending_cents` | integer, required | Declared money on its way. Not spendable yet. At least 0. |
| `frozen` | boolean, required |  |
| `hold_reason` | string |  |
| `environment` | string, required |  One of `live`. |

```bash
curl https://api.agentpay.global/v1/wallet \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/wallet/bank-transfers`

Says that a bank transfer was sent to AgentPay. It shows as pending and becomes spendable once the money has arrived and was credited.

- Operation: `wallet.bank.declare`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`
- A person is needed: the transfer itself: the owner sends it from their bank, with the reference code in the memo.

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `amount_cents` | integer, required | What was sent, in the currency of the rail. At least 1. At most 100000000. |
| `rail` | string, required | How the money was sent: ach, wire_domestic, wire_international or uae_local, as GET /v1/wallet/bank-transfers/instructions names them. One of `ach`, `wire_domestic`, `wire_international`, `uae_local`. |
| `currency` | string | USD for every rail but uae_local, which is AED. Left out: the currency of the rail. One of `USD`, `AED`. |
| `sent_on` | string, required | The day it was sent, yyyy-mm-dd. |
| `sender_bank_name` | string, required | The name of the bank the money was sent from. |
| `sender_account_name` | string, required | The name on the sending account. |
| `sender_reference` | string | The reference or memo written on the transfer, when there is one. |
| `request_key` | string | Any text of yours. The same key declares one transfer, however often it is sent. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `transfer_id` | string, required |  |
| `status` | string, required |  |
| `already_recorded` | boolean, required |  |
| `reference_code` | string, required |  |
| `pending_cents` | integer, required | At least 0. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/wallet/bank-transfers \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"amount_cents":2000,"rail":"ach","sent_on":"<sent_on>","sender_bank_name":"<sender_bank_name>","sender_account_name":"<sender_account_name>"}'
```

### `GET /v1/wallet/bank-transfers`

Your declared bank transfers, newest first, each with what was declared, what was credited and where it stands. Use it to follow a transfer.

- Operation: `wallet.bank.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `limit` | integer | How many transfers, 1 to 100. 50 when left out. At least 1. At most 100. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `transfers` | array of object, required |  |
|   `transfer_id` | string, required |  |
|   `status` | string, required | pending: declared, not yet at the bank or not yet credited. settled: credited. failed: closed with no credit. One of `pending`, `settled`, `failed`. |
|   `rail` | string, required |  One of `ach`, `wire_domestic`, `wire_international`, `uae_local`. |
|   `currency` | string, required |  One of `USD`, `AED`. |
|   `declared_cents` | integer, required | What was declared, in the currency of the rail. |
|   `credited_cents` | integer | The dollars that arrived and were credited. |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `settled_at` | string |  |

```bash
curl https://api.agentpay.global/v1/wallet/bank-transfers \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/wallet/bank-transfers/instructions`

Where to send a bank transfer, and the reference code of your account that goes in its memo. A bank transfer has no fee.

- Operation: `wallet.bank.instructions`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `reference_code` | string, required |  |
| `rails` | array of object, required |  |
|   `rail` | string, required |  One of `ach`, `wire_domestic`, `wire_international`, `uae_local`. |
|   `label` | string, required |  |
|   `currency` | string, required |  One of `USD`, `AED`. |
|   `instructions` | object, required |  |
| `next` | string, required |  |

```bash
curl https://api.agentpay.global/v1/wallet/bank-transfers/instructions \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/account/hold`

Whether your account is stopped, since when, and whether photos are asked of its owner. Open to a stopped account.

- Operation: `wallet.hold.state`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `frozen` | boolean, required |  |
| `since` | string |  |
| `reason` | string | payment_review: a payment into the wallet is being checked with the bank, nothing is asked of the owner. closing: the account is closed or being closed. Empty: the owner is asked for the two photos. One of ``, `payment_review`, `closing`. |
| `photos_wanted` | boolean, required | The owner is asked for a photo of their identity document and one of them holding it. |
| `documents_received` | boolean, required |  |
| `documents_at` | string |  |

```bash
curl https://api.agentpay.global/v1/account/hold \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/wallet/ledger`

Every movement of your wallet, newest first, each with its amount and the balance after it. Use it to see where money came from and went.

- Operation: `wallet.ledger.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `limit` | integer | How many entries. 50 when left out. At least 1. At most 100. |
| `before` | string | Only entries older than this time (ISO 8601): the created_at of the last entry you have. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `entries` | array of object, required |  |
|   `id` | string, required |  |
|   `type` | string, required |  One of `CREDIT`, `DEBIT`. |
|   `amount_cents` | integer, required | At least 0. |
|   `balance_after_cents` | integer, required | At least 0. |
|   `description` | string, required |  |
|   `reference_type` | string, required |  |
|   `created_at` | string, required |  |

```bash
curl https://api.agentpay.global/v1/wallet/ledger \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/plan`

The plan of your account: what it is, its status, when it renews, the payment method on file and the invoices.

- Operation: `wallet.plan.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `plan` | string, required |  One of `free`, `pro`, `growth`, `enterprise`. |
| `label` | string, required |  |
| `price` | string, required |  |
| `description` | string, required |  |
| `status` | string, required | none (never paid), active, trialing, past_due, canceled, or comped (given with no charge). |
| `past_due` | boolean, required |  |
| `cycle` | string or null, required |  |
| `renews_at` | string or null, required |  |
| `cancels_at_period_end` | boolean, required |  |
| `cards_per_month` | null, required | Legacy compatibility field; always null. |
| `runs_bought` | integer, required |  |
| `payment_method` | object or null, required |  |
|   `brand` | string, required |  |
|   `last4` | string, required |  |
|   `expires` | string, required |  |
| `invoices` | array of object, required |  |
|   `date` | string, required |  |
|   `description` | string, required |  |
|   `amount_cents` | integer, required |  |
|   `currency` | string, required |  |
|   `status` | string, required |  |
|   `pdf_url` | string or null, required |  |
| `plans` | array of object, required |  |
|   `plan` | string, required |  One of `free`, `pro`. |
|   `label` | string, required |  |
|   `price` | string, required |  |
|   `description` | string, required |  |
| `next` | string, required |  |

```bash
curl https://api.agentpay.global/v1/plan \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/plan/portal`

Opens the payment provider's own page where your owner changes the payment method, reads invoices or cancels the plan.

- Operation: `wallet.plan.portal`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `url` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/plan/portal \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `POST /v1/plan/session`

Opens the page where your owner pays for Pro ($29 USD per month). The plan changes when the payment is made.

- Operation: `wallet.plan.session`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `plan` | string, required | The paid plan to subscribe to: pro ($29 USD per month). One of `pro`. |
| `cycle` | string | How often it is paid: monthly. monthly when left out. One of `monthly`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `url` | string, required |  |
| `plan` | string, required |  One of `pro`. |
| `cycle` | string, required |  One of `monthly`. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/plan/session \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"plan":"pro"}'
```

### `POST /v1/account/review`

The owner of a stopped account sends the two photos of the review: their identity document, and themselves holding it.

- Operation: `wallet.review.send`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `id_photo` | object, required | A photo of the owner's identity document. |
|   `base64` | string, required | The file, base64. JPG, PNG, HEIC or PDF, at most 8 MB. |
| `selfie` | object, required | A photo of the owner holding that document. |
|   `base64` | string, required | The file, base64. JPG, PNG, HEIC or PDF, at most 8 MB. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `ref` | string, required |  |
| `documents_at` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/account/review \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"id_photo":{"base64":"<base64>"},"selfie":{"base64":"<base64>"}}'
```

### `POST /v1/wallet/top-ups`

Opens a top-up of your wallet by card or stablecoin and says what to do so that it is paid.

- Operation: `wallet.topup.create`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`
- A person is needed: the payment itself: the owner pays on the page behind the link.

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `amount_cents` | integer, required | What the wallet should receive. The fee comes on top. At least 1. At most 100000000. |
| `method` | string | How the top-up is paid: card or stablecoin. card when left out. One of `card`, `stablecoin`. |
| `expect_total_cents` | integer | The total you were quoted. When it no longer holds the answer is fee_changed and nothing is opened. At least 1. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `top_up` | object, required |  |
|   `top_up_id` | string, required |  |
|   `method` | string, required |  One of `card`, `stablecoin`. |
|   `amount_cents` | integer, required | What the wallet receives. |
|   `fee_cents` | integer, required | At least 0. |
|   `total_cents` | integer, required | What is paid: the amount plus the fee. |
|   `status` | string, required |  |
|   `simulated` | boolean, required |  |
|   `created_at` | string |  |
|   `settled_at` | string |  |
|   `pay_url` | string | With real money: the page the owner pays on. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/wallet/top-ups \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"amount_cents":2000}'
```

### `GET /v1/wallet/top-ups`

Your top-ups, newest first, each with its amount, its fee and where it stands. Use it to see whether a top-up was paid.

- Operation: `wallet.topup.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `limit` | integer | How many top-ups, 1 to 100. 50 when left out. At least 1. At most 100. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `top_ups` | array of object, required |  |
|   `top_up_id` | string, required |  |
|   `method` | string, required |  One of `card`, `stablecoin`. |
|   `amount_cents` | integer, required | What the wallet receives. |
|   `fee_cents` | integer, required | At least 0. |
|   `total_cents` | integer, required | What is paid: the amount plus the fee. |
|   `status` | string, required |  |
|   `simulated` | boolean, required |  |
|   `created_at` | string |  |
|   `settled_at` | string |  |
|   `pay_url` | string | With real money: the page the owner pays on. |

```bash
curl https://api.agentpay.global/v1/wallet/top-ups \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/wallet/top-ups/quote`

What a top-up costs: the fee of the payment provider, passed on at cost, on top of the amount. A bank transfer has no fee.

- Operation: `wallet.topup.quote`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `amount_cents` | integer | What the wallet should receive, in cents of a dollar. Left out: the answer holds the rates of the fee, without a total. At least 1. At most 100000000. |
| `method` | string | How the top-up is paid: card or stablecoin. card when left out. One of `card`, `stablecoin`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `min_cents` | integer, required | At least 0. |
| `fees` | object, required |  |
|   `card` | object, required |  |
|     `bps` | integer, required | Hundredths of a percent of the amount. |
|     `fixed_cents` | integer, required | At least 0. |
|   `stablecoin` | object, required |  |
|     `bps` | integer, required | Hundredths of a percent of the amount. |
|     `fixed_cents` | integer, required | At least 0. |
|   `bank` | object, required |  |
|     `bps` | integer, required | Hundredths of a percent of the amount. |
|     `fixed_cents` | integer, required | At least 0. |
| `method` | string |  One of `card`, `stablecoin`. |
| `amount_cents` | integer | At least 0. |
| `fee_cents` | integer | At least 0. |
| `total_cents` | integer | At least 0. |

```bash
curl https://api.agentpay.global/v1/wallet/top-ups/quote \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Cards

### `POST /v1/cards/close`

Closes a card for good. A card that was never charged gives what it holds back to your wallet at once, as does a settled card with no recent or pending charges; any other after a waiting time, less any charge that is still pending.

- Operation: `cards.card.close`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `already_closed` | boolean, required |  |
| `released_cents` | integer | What went back to your wallet at once when this card closed. At least 0. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/cards/close \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>"}'
```

### `POST /v1/cards`

Makes a payment card with a spending limit. The limit is set aside in your wallet until it is spent or the card is closed.

A single_use card is used up by its first purchase. A multi_use card can be charged until its limit is spent.

- Operation: `cards.card.create`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `limit_cents` | integer, required | The most the card can spend. The wallet must have it free. At least 1. At most 100000000. |
| `name` | string | What the card is for, up to 60 characters. "Card" when left out. |
| `type` | string | single_use: a card for one purchase. multi_use: a card that pays again and again. single_use when left out. One of `single_use`, `multi_use`. |
| `network` | string | Only the network of the account (GET /v1/cards/network), which is what a card gets when this is left out. One of `visa`, `mastercard`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `wallet_available_cents` | integer, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/cards \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"limit_cents":2000}'
```

### `GET /v1/cards`

Your cards, newest first: what each can still spend, what is pending, what it holds in your wallet.

- Operation: `cards.card.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `status` | string | open (active, frozen, being made) when left out. One of `open`, `closed`, `all`. |
| `limit` | integer | How many cards, 1 to 100. 50 when left out. At least 1. At most 100. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `cards` | array of object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |

```bash
curl https://api.agentpay.global/v1/cards \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/cards/freeze`

Freezes a card: it can pay nothing until it is unfrozen. What it holds in your wallet stays set aside.

- Operation: `cards.card.freeze`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `already_frozen` | boolean, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/cards/freeze \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>"}'
```

### `GET /v1/cards/card`

One card of yours by its id, without its number: its status, its limit and what it spent. For the number to pay with, use POST /v1/cards/reveal.

- Operation: `cards.card.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |

```bash
curl 'https://api.agentpay.global/v1/cards/card?card_id=<card_id>' \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/cards/reveal`

The number, expiry date, security code, cardholder name, and billing address (when configured) of a card, to pay with. Read fresh every time, stored nowhere.

- Operation: `cards.card.reveal`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required |  |
| `number` | string, required |  |
| `exp_month` | integer, required |  |
| `exp_year` | integer, required |  |
| `cvv` | string, required |  |
| `last4` | string, required |  |
| `cardholder_name` | string | Cardholder name registered with the card issuer, for merchant checkout forms. |
| `billing_address` | object | Billing address registered with the card issuer for merchant AVS checks, when available. |
|   `line1` | string, required |  |
|   `line2` | string |  |
|   `city` | string, required |  |
|   `state` | string |  |
|   `postal_code` | string, required |  |
|   `country` | string, required |  |
| `simulated` | boolean, required | False for live cards issued by the card issuer. |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/cards/reveal \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>"}'
```

### `POST /v1/cards/unfreeze`

Unfreezes a card you froze with POST /v1/cards/freeze, so it can pay again. The answer holds the card as it stands now.

Refused while the account is under review and while cards on the account are paused. A used single-use card and a closed card stay as they are.

- Operation: `cards.card.unfreeze`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `already_active` | boolean, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/cards/unfreeze \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>"}'
```

### `POST /v1/cards/limit`

Changes the most a card can spend. A raise sets the difference aside in your wallet at once; a lowering gives the difference back after a waiting time.

Refused while a charge is pending on the card, while refund money is set aside on it, and for a frozen, used or closed card.

- Operation: `cards.limit.set`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |
| `limit_cents` | integer, required | The new limit: the most the card can spend in its life. At least 1. At most 100000000. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `previous_limit_cents` | integer, required |  |
| `unchanged` | boolean, required |  |
| `wallet_available_cents` | integer, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/cards/limit \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>","limit_cents":2000}'
```

### `GET /v1/cards/network`

The card network of your account. Its cards are Visa cards or Mastercard cards, never both at once.

- Operation: `cards.network.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `network` | string, required | The network of every new card of this account. One of `visa`, `mastercard`. |
| `other_network` | string, required |  One of `visa`, `mastercard`. |
| `open_cards` | integer, required | Active and frozen cards on the network of the account. A switch waits until they are closed. |
| `can_switch` | boolean, required |  |
| `next` | string, required |  |

```bash
curl https://api.agentpay.global/v1/cards/network \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/cards/network`

Switches your account to the other card network. Every card made from then on is a card of that network.

Only the owner, signed in. Refused while a card of the network you leave is active or frozen: close those cards first.

- Operation: `cards.network.set`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `network` | string, required | visa or mastercard: the network of every card of the account made from now on. One of `visa`, `mastercard`. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `network` | string, required | The network of every new card of this account. One of `visa`, `mastercard`. |
| `other_network` | string, required |  One of `visa`, `mastercard`. |
| `open_cards` | integer, required | Active and frozen cards on the network of the account. A switch waits until they are closed. |
| `can_switch` | boolean, required |  |
| `next` | string, required |  |
| `switched` | boolean, required | false: the account was on this network already. |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/cards/network \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"network":"visa"}'
```

### `POST /v1/cards/connect`

Makes the link on which the owner connects one of their own cards behind a passkey. The card is typed on that page, on their phone, never here.

- Operation: `cards.own.connect`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `enrol_id` | string, required |  |
| `url` | string, required |  |
| `expires_at` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/cards/connect \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `GET /v1/cards/own`

The owner's own cards that are connected, each with its label, brand, last four digits and expiry. Never a number.

- Operation: `cards.own.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `enabled` | boolean, required |  |
| `cards` | array of object, required |  |
|   `card_id` | string, required |  |
|   `label` | string, required |  |
|   `brand` | string, required |  |
|   `last4` | string, required |  |
|   `expiry` | string, required |  |
|   `holder_name` | string, required |  |
|   `created_at` | string, required |  |

```bash
curl https://api.agentpay.global/v1/cards/own \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/cards/own/remove`

Removes one of the owner's own cards. Any approval still recorded on it is revoked and anything sealed with it is wiped.

- Operation: `cards.own.remove`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of the owner's own card, from GET /v1/cards/own. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required |  |
| `status` | string, required |  One of `removed`. |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/cards/own/remove \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"card_id":"<card_id>"}'
```

### `GET /v1/cards/spend`

Whether the purchase made with a card went through: not started, authorized, settled or declined, with the amount.

- Operation: `cards.spend.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `card_id` | string, required | The id of one of your cards, from POST /v1/cards or GET /v1/cards. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `card` | object, required |  |
|   `card_id` | string, required |  |
|   `name` | string, required |  |
|   `type` | string, required |  One of `single_use`, `multi_use`. |
|   `status` | string, required |  One of `creating`, `active`, `frozen`, `closed`. |
|   `network` | string, required |  One of `visa`, `mastercard`. |
|   `last4` | string |  |
|   `limit_cents` | integer, required | The most the card can spend in its life. |
|   `spent_cents` | integer, required | Settled purchases. |
|   `pending_cents` | integer, required | Authorized and not settled yet. |
|   `available_cents` | integer, required | What can still be charged: the limit minus spent minus pending. Zero unless the card is active. |
|   `held_cents` | integer, required | Set aside for this card in your wallet. |
|   `releasable_on_close_cents` | integer, required | What goes back to the wallet when the card is closed, after the waiting time. |
|   `refund_set_aside_cents` | integer, required | Refunded money that is set aside on this open card. Close the card to use it elsewhere. |
|   `release_after` | string | When money this card no longer needs goes back to the wallet. |
|   `close_waits` | boolean | True when closing this card right now is expected to wait before returning held funds (pending charge, recent charge inside the quiet window, or high-drift merchant category). |
|   `simulated` | boolean, required |  |
|   `created_at` | string, required |  |
|   `closed_at` | string |  |
| `purchase` | object, required |  |
|   `status` | string, required |  One of `not_started`, `authorized`, `cleared`, `declined`, `cancelled`. |
|   `settled` | boolean, required |  |
|   `amount_cents` | integer, required | At least 0. |
|   `fee_cents` | integer, required | At least 0. |
|   `refunded_cents` | integer, required | What stores gave back on this card, credited to the wallet. At least 0. |
|   `merchant` | string |  |
|   `decline_reason` | string |  |
|   `message` | string, required |  |

```bash
curl 'https://api.agentpay.global/v1/cards/spend?card_id=<card_id>' \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Stores and sign-ins

### `POST /v1/stores/check`

Looks whether the saved sign-in at a store still works. Signed in, signed out or unknown; unknown counts as signed out.

- Operation: `merchant-access.connection.check`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `connection_id` | string, required | The id of the connection, from GET /v1/stores/connections. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connection` | object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |
| `signed_in` | boolean, required |  |
| `handoff` | object |  |
|   `who` | string, required |  One of `owner`. |
|   `why` | string, required |  |
|   `url` | string, required |  |
|   `expires_at` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/stores/check \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"connection_id":"<connection_id>"}'
```

### `GET /v1/stores/connections`

The stores where this account has a saved sign-in, and whether each saved sign-in still works.

- Operation: `merchant-access.connection.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connections` | array of object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |

```bash
curl https://api.agentpay.global/v1/stores/connections \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/stores/disconnect`

Removes the saved sign-in at a store. It stops being used at once; AgentPay then removes it at the store and destroys what it kept.

- Operation: `merchant-access.connection.remove`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `connection_id` | string, required | The id of the connection, from GET /v1/stores/connections. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connection` | object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/stores/disconnect \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"connection_id":"<connection_id>"}'
```

### `POST /v1/stores/skip-passkey`

The owner declines to set up a passkey for a store. The connection stays on the saved sign-in and the question is not asked again.

- Operation: `merchant-access.connection.skip_passkey`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `connection_id` | string, required | The id of the connection, from GET /v1/stores/connections. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connection` | object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/stores/skip-passkey \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"connection_id":"<connection_id>"}'
```

### `POST /v1/stores/connect`

Asks for a saved sign-in at a store. The owner signs in at the store themselves, once, behind the link in the answer. You never see a password.

- Operation: `merchant-access.connection.start`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`
- A person is needed: The owner opens the link and signs in at the store once.

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `store_id` | string, required | From GET /v1/stores, or the address of any store, like allbirds.com. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `connection` | object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |
| `handoff` | object |  |
|   `who` | string, required |  One of `owner`. |
|   `why` | string, required |  |
|   `url` | string, required |  |
|   `expires_at` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/stores/connect \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"store_id":"<store_id>"}'
```

### `POST /v1/stores/handoff`

The owner opens the sign-in link of a store. From here the store sign-in is theirs alone until they are done.

- Operation: `merchant-access.handoff.redeem`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `token` | string, required | The part of the sign-in link that names this sign-in. The page behind the link sends it. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `store_id` | string, required |  |
| `store_name` | string, required |  |
| `state` | string, required |  One of `redeemed`. |
| `sign_in_url` | string | Where the owner signs in at the store: open it for them. It is theirs alone and is given to nobody else. |
| `sign_in_box` | object | For a page of ours that shows the sign-in inside itself: the two values its sign-in box takes. The code works once; when it is absent, open sign_in_url instead. |
|   `session_id` | string, required |  |
|   `handoff_code` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/stores/handoff \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"token":"<token>"}'
```

### `POST /v1/stores/handoff/status`

The owner asks how the sign-in behind their link went: still waiting, connected, or over without a sign-in.

- Operation: `merchant-access.handoff.status`
- Sign-in: Only the owner of the account, signed in at https://app.agentpay.global. An agent cannot call this with its key: it hands its owner the link that connects them.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `token` | string, required | The part of the sign-in link that names this sign-in. The page behind the link sends it. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `store_id` | string, required |  |
| `store_name` | string, required |  |
| `state` | string, required | waiting: the owner has not finished. connected: the sign-in is saved. ended: it is over without a sign-in. One of `waiting`, `connected`, `ended`. |
| `reason` | string | Why it ended, in one word of the store's side or ours: credentials_invalid, expired, canceled, superseded and the like. |
| `connection` | object, required |  |
|   `connection_id` | string, required |  |
|   `store_id` | string, required |  |
|   `store_name` | string, required |  |
|   `status` | string, required | active: the sign-in at this store is saved. pending, needs_person: the owner has to sign in at the store once. One of `pending`, `active`, `needs_person`, `removing`, `removed`. |
|   `method` | string, required |  |
|   `skip_passkey` | boolean, required |  |
|   `signs_in_with` | string, required | passkey: AgentPay holds its own passkey at the store and signs in with it. One of `passkey`, `saved_sign_in`. |
|   `passkey_status` | string, required |  One of `none`, `enrolling`, `awaiting_password`, `pending`, `connected`, `connected_unmanaged`, `failed`, `needs_person`, `login_failed`, `mismatch`, `removing`, `removed_locally`, `removed`. |
|   `passkey_removable_at_store` | boolean, required | A disconnect can also remove the passkey from the list at the store. |
|   `passkey_connected_at` | string |  |
|   `checked_at` | string |  |
|   `removed_at_store` | boolean | After a disconnect: whether the saved sign-in was also removed at the store. |
|   `created_at` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/stores/handoff/status \
  -H "Authorization: Bearer $OWNER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"token":"<token>"}'
```

### `GET /v1/stores/store`

What AgentPay knows about one store: whether it is known and whether it asks for a sign-in.

- Operation: `merchant-access.store.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `store_id` | string, required | The id of the store, from GET /v1/stores. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `known` | boolean, required |  |
| `store_id` | string, required |  |
| `can_buy` | boolean | Kept so earlier callers still read the answer. AgentPay does not run purchases. |
| `store` | object |  |
| `yours` | array of string | Kept so earlier callers still read the answer: notes of this account about the store. |
| `message` | string |  |

```bash
curl 'https://api.agentpay.global/v1/stores/store?store_id=<store_id>' \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/stores`

The stores AgentPay knows, with their addresses and whether each asks for a sign-in.

- Operation: `merchant-access.store.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `stores` | array of object, required |  |
|   `store_id` | string, required |  |
|   `name` | string, required |  |
|   `domains` | array of string, required |  |
|   `needs_sign_in` | boolean, required | True: the owner signs in there once (POST /v1/stores/connect). |
|   `can_buy` | boolean, required | Kept so earlier callers still read the answer. AgentPay does not run purchases. |
|   `facts` | object, required |  |
| `next` | string, required |  |

```bash
curl https://api.agentpay.global/v1/stores \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Events

### `GET /v1/announcements/current`

The one announcement of AgentPay you have not dismissed, to show as a dialog. Nothing to show: no announcement in the answer.

- Operation: `events.announcement.current`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `announcement` | object |  |
|   `announcement_id` | string, required |  |
|   `title` | string, required |  |
|   `eyebrow` | string |  |
|   `tone` | string |  One of `neutral`, `accent`, `success`, `warning`, `danger`. |
|   `body` | array of string | Up to 8 entries. |
|   `bullets` | array of string | Up to 8 entries. |
|   `image` | object |  |
|     `url` | string, required |  |
|     `alt` | string |  |
|   `logo` | boolean |  |
|   `more` | object |  |
|     `label` | string, required |  |
|     `body` | array of string, required | Up to 10 entries. |
|   `primary` | object |  |
|     `label` | string, required |  |
|     `kind` | string, required |  One of `dismiss`, `screen`, `url`. |
|     `screen` | string |  |
|     `url` | string |  |
|   `secondary` | object |  |
|     `label` | string, required |  |
|     `kind` | string, required |  One of `dismiss`, `screen`, `url`. |
|     `screen` | string |  |
|     `url` | string |  |
|   `footnote` | string |  |
|   `published_at` | string |  |

```bash
curl https://api.agentpay.global/v1/announcements/current \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/announcements/dismiss`

Dismiss an announcement: its dialog is not shown to your account again, on any device.

- Operation: `events.announcement.dismiss`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `announcement_id` | string, required | The id of the announcement, from GET /v1/announcements/current. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `announcement_id` | string, required |  |
| `dismissed` | boolean, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/announcements/dismiss \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"announcement_id":"<announcement_id>"}'
```

### `GET /v1/announcements`

The last ten announcements of AgentPay, newest first, each with its title and body. Use it to show what is new.

- Operation: `events.announcement.history`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `announcements` | array of object, required |  |
|   `announcement_id` | string, required |  |
|   `title` | string, required |  |
|   `eyebrow` | string |  |
|   `tone` | string |  One of `neutral`, `accent`, `success`, `warning`, `danger`. |
|   `body` | array of string | Up to 8 entries. |
|   `bullets` | array of string | Up to 8 entries. |
|   `image` | object |  |
|     `url` | string, required |  |
|     `alt` | string |  |
|   `logo` | boolean |  |
|   `more` | object |  |
|     `label` | string, required |  |
|     `body` | array of string, required | Up to 10 entries. |
|   `primary` | object |  |
|     `label` | string, required |  |
|     `kind` | string, required |  One of `dismiss`, `screen`, `url`. |
|     `screen` | string |  |
|     `url` | string |  |
|   `secondary` | object |  |
|     `label` | string, required |  |
|     `kind` | string, required |  One of `dismiss`, `screen`, `url`. |
|     `screen` | string |  |
|     `url` | string |  |
|   `footnote` | string |  |
|   `published_at` | string |  |

```bash
curl https://api.agentpay.global/v1/announcements \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/support/bug-report`

Reports something that is broken in AgentPay, in your own words. No sign-in needed. The answer holds the ticket_id of your report.

- Operation: `events.bug.report`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `subject` | string, required | What it is about, in one line. |
| `body` | string, required | The whole question or report: what you did, what you expected and what happened. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `ticket_id` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/support/bug-report \
  -H "Content-Type: application/json" \
  -d '{"subject":"<subject>","body":"<body>"}'
```

### `GET /v1/events`

What happened on your account, oldest first from a cursor: money that arrived, every step of a charge, refunds, stops. For an agent with no public address.

Call it with `after` set to the cursor of the last event you hold. An empty answer means nothing new.

- Operation: `events.feed.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `after` | integer | Only events after this cursor. 0 or left out: from the first one. At least 0. |
| `limit` | integer | 50 when left out. At least 1. At most 100. |
| `types` | string | Only these types, separated by commas, for example card.cleared,money.funded. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `events` | array of object, required |  |
|   `cursor` | integer, required | The place of this event in your feed. Pass the last one you hold as `after`. |
|   `id` | string, required |  |
|   `type` | string, required |  |
|   `category` | string, required |  |
|   `severity` | string, required |  |
|   `title` | string, required |  |
|   `body` | string |  |
|   `data` | object, required |  |
|   `created_at` | string, required |  |
| `cursor` | integer, required |  |
| `more` | boolean, required |  |

```bash
curl https://api.agentpay.global/v1/events \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `GET /v1/notifications`

What your account was told, newest first, each marked read or unread, with the count of what is still unread. Use it to show an inbox.

- Operation: `events.notification.list`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Query parameters**

| Field | Type | Description |
| --- | --- | --- |
| `unread` | boolean | True: only what is unread. Left out: read and unread. |
| `limit` | integer | How many notifications, 1 to 100. 50 when left out. At least 1. At most 100. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `notifications` | array of object, required |  |
|   `notification_id` | string, required |  |
|   `read` | boolean, required |  |
|   `event` | object, required |  |
|     `cursor` | integer, required | The place of this event in your feed. Pass the last one you hold as `after`. |
|     `id` | string, required |  |
|     `type` | string, required |  |
|     `category` | string, required |  |
|     `severity` | string, required |  |
|     `title` | string, required |  |
|     `body` | string |  |
|     `data` | object, required |  |
|     `created_at` | string, required |  |
| `unread_count` | integer, required |  |

```bash
curl https://api.agentpay.global/v1/notifications \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/notifications/read`

Marks notifications as read: the ones you name, or all of them. The answer says how many were marked.

- Operation: `events.notification.read`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `notification_ids` | array of string | The ids of the notifications to mark, from GET /v1/notifications. Up to 100. Up to 100 entries. |
| `all` | boolean | True: every notification of the account is marked as read. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `marked` | integer, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/notifications/read \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### `GET /v1/notifications/preferences`

Which kinds of notifications and which channels are on for your account.

- Operation: `events.preference.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `categories` | object, required |  |
| `channels` | object, required |  |
| `extras` | object, required |  |

```bash
curl https://api.agentpay.global/v1/notifications/preferences \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

### `POST /v1/notifications/preferences`

Switches one kind of notification, one channel or one extra on or off. The answer holds every switch as it stands now.

- Operation: `events.preference.set`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `name` | string, required | The kind of notification, the channel or the extra to switch, as GET /v1/notifications/preferences names it. One of `account`, `money`, `cards`, `security`, `system`, `email`. |
| `enabled` | boolean, required | True: on. False: off. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `categories` | object, required |  |
| `channels` | object, required |  |
| `extras` | object, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

```bash
curl -X POST https://api.agentpay.global/v1/notifications/preferences \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"account","enabled":true}'
```

### `POST /v1/support/tickets`

Ask a person at AgentPay: a question about your account that the API cannot answer.

- Operation: `events.ticket.create`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `write`: a key made to read only is answered 403 `insufficient_scope`. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Headers** (not required)

| Field | Type | Description |
| --- | --- | --- |
| `Idempotency-Key` | string | A key of yours for this call, new for each thing you want done. The same key with the same body returns the first answer and acts once, for one day. |

**Body** (application/json)

| Field | Type | Description |
| --- | --- | --- |
| `subject` | string, required | What it is about, in one line. |
| `body` | string, required | The whole question or report: what you did, what you expected and what happened. |

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `ticket_id` | string, required |  |
| `next` | string, required |  |

**Answer headers**

| Header | Type | Description |
| --- | --- | --- |
| `Idempotent-Replayed` | string | Present and "true" when the answer is the first answer of an earlier call that carried the same Idempotency-Key. |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl -X POST https://api.agentpay.global/v1/support/tickets \
  -H "Authorization: Bearer $AGENTPAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"subject":"<subject>","body":"<body>"}'
```

## Status and usage

### `GET /v1/status`

Whether AgentPay is up, module by module. Call it before a long task, or when another call fails.

- Operation: `api.status.get`
- Sign-in: No sign-in: send no `Authorization` header.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `status` | string, required |  One of `ok`, `degraded`. |
| `environment` | string, required |  One of `live`. |
| `modules` | object, required |  |
| `checked_at` | string, required |  |

Counted against a limit: the answer carries `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`, `Retry-After`.

```bash
curl https://api.agentpay.global/v1/status
```

### `GET /v1/usage`

Your API usage: calls made with your keys today (UTC), their average answer time, and your 50 latest requests.

- Operation: `api.usage.get`
- Sign-in: The agent's key, as the header `Authorization: Bearer <key>`. The key needs the scope `read`: a key made to read only can call it. The owner of the account, signed in at the console, can call it too.
- Base address: `https://api.agentpay.global`

**Response** 200

| Field | Type | Description |
| --- | --- | --- |
| `calls_today` | integer, required |  |
| `calls_today_display` | string, required |  |
| `average_ms` | integer, required |  |
| `average_display` | string, required |  |
| `recent` | array of object, required |  |
|   `at` | string, required |  |
|   `method` | string, required |  |
|   `path` | string, required |  |
|   `status` | integer, required |  |
|   `ok` | boolean, required |  |
|   `latency_ms` | integer, required |  |
|   `latency_display` | string, required |  |
|   `request_id` | string, required |  |

```bash
curl https://api.agentpay.global/v1/usage \
  -H "Authorization: Bearer $AGENTPAY_API_KEY"
```

## Additional routes

Use the live [OpenAPI schemas](https://api.agentpay.global/openapi.json) for inputs and outputs. Supply an idempotency key for writes. Keep webhook secrets and private links in trusted server code.

| HTTP request | Access | Operation |
| --- | --- | --- |
| `POST /v1/agents` | owner | `accounts.agent.create` |
| `GET /v1/agents` | key (read) or owner | `accounts.agent.list` |
| `POST /v1/agents/delete` | owner | `accounts.agent.delete` |
| `POST /v1/agents/pause` | owner | `accounts.agent.pause` |
| `POST /v1/agents/resume` | owner | `accounts.agent.resume` |
| `POST /v1/agents/update` | owner | `accounts.agent.update` |
| `POST /v1/cards/shares` | owner | `cards.share.create` |
| `GET /v1/cards/shares` | owner | `cards.share.list` |
| `POST /v1/cards/shares/revoke` | owner | `cards.share.revoke` |
| `GET /v1/channels` | key (read) or owner | `communications.link.list` |
| `POST /v1/channels/remove` | owner | `communications.link.remove` |
| `POST /v1/channels/link` | owner | `communications.link.start` |
| `POST /v1/webhooks` | key (write) or owner | `events.webhook.create` |
| `GET /v1/webhooks` | key (read) or owner | `events.webhook.list` |
| `POST /v1/webhooks/delete` | key (write) or owner | `events.webhook.delete` |
| `GET /v1/webhooks/deliveries` | key (read) or owner | `events.webhook.deliveries` |
| `POST /v1/webhooks/secret` | owner | `events.webhook.secret` |
| `POST /v1/webhooks/test` | key (write) or owner | `events.webhook.test` |
| `POST /v1/webhooks/update` | key (write) or owner | `events.webhook.update` |
