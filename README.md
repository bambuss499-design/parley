# Claude — original UI + new model selector

The live app is **`claude-site/`** — the untouched Lovable build of
`claudencd.lovable.app`, with a single change: the model selector.

```bash
cd claude-site && python3 serve.py     # http://localhost:8000
```

## What changed (and nothing else)

| File | Change |
|---|---|
| `index.html` | + one `<link>` and one `<script>` for the overlay |
| `overlay/model-picker.css` | new — the Claude-style picker, scoped to `.cui-*` |
| `overlay/model-picker.js` | new — picker logic, reads the app's store |
| `assets/AdminPanelV2-*.js` | persona table patched + provider routing (Groq / CraxGPT) |
| `assets/index-CTyhAi1e.js` | chip tooltip `"Change model"` + CraxGPT provider card |
| `serve.py` | `/api/crax/*` → `https://gpt.crax.lol/*` proxy (SSE streamed) |

Backups next to the originals: `*.js.bak`, `index.html.bak`. To revert, copy
those back and delete `overlay/`.

### Bundle edits (3)

1. **Mythos** — the restricted `mythos-v1` entry (with `axioOnly:!0` and the
   "too strong for anyone but AXIO researchers" warning) is replaced by an
   ordinary, unrestricted `mythos-5-2`.
2. **"Claude " prefix removed** from all 7 model names, which also fixes the
   Settings → Impersonate / Voice selects.
3. **`window.__cui = {personas, settings}`** exposed right after the persisted
   store is created, so the overlay can read the persona table and write
   `personaId` through the app's own store (no reload, no duplicate state).

## The selector

A 1:1 rebuild of claude.ai's composer menu (opening upward from the chip on
**left click or right click**), filled with the **real December 2026 lineup**:

```
Fable 5.2    For your toughest challenges        ↕ scrolls
Fable 5.1    Previous flagship
Fable 5      First Mythos-class release
Opus 5.5     For complex tasks
Opus 5       Previous Opus generation
Opus 4.8     Earlier Opus release
Opus 4.7     Earlier Opus release
Opus 4.6     Earlier Opus release
Opus 4.5     Retires Jan 22, 2027
Sonnet 5.5   Most efficient for everyday tasks       ✓
Sonnet 5     Previous Sonnet generation
Sonnet 4.6   Left the picker Dec 8, 2026
Haiku 5.5    Fastest for quick answers
Haiku 4.5    Left the picker Oct 29, 2026
──────────────────────────────────────────
Effort                                       High  ›
──────────────────────────────────────────
More models                                        ›   → Mythos 5.2  CVP: Defense Access
```

Every model sits in the normal list (14 rows, one flat list, no tiers folded
away). 14 rows no longer fit above the composer, so the row area alone scrolls
(thin scrollbar, opening snapped to a row boundary) while `Effort` and
`More models` stay pinned.

**Mythos 5.2 is the one exception**: it keeps its own entry inside the
`More models` flyout and carries the badge **`CVP: Defense Access`**.

### Where the lineup comes from

As of December 2026 Anthropic ships four current models, one per tier
([models overview](https://platform.claude.com/docs/en/models/overview),
[lineup summary](https://dev.to/nilesharma0108/claude-models-in-2026-fable-52-vs-opus-55-vs-sonnet-55-vs-haiku-55-prices-context-which-to-3lhi)):

| Model | API ID | Released |
|---|---|---|
| Fable 5.2 | `claude-fable-5-2` | 9 Nov 2026 |
| Opus 5.5 | `claude-opus-5-5` | 22 Sep 2026 |
| Sonnet 5.5 | `claude-sonnet-5-5` | 28 Sep 2026 |
| Haiku 5.5 | `claude-haiku-5-5` | 7 Oct 2026 |

Mythos 5.2 is a real model — the same underlying model as Fable 5.2 under
Anthropic's verification programmes. Sonnet 4.6 left the app picker on 8 Dec
2026 and Haiku 4.5 on 29 Oct 2026; both are kept in `More models` because the
API still serves them.

### Behaviour

* Rows: 44px pitch, 16px name, 13.5px grey description, 18px blue tick on the
  selected row, hairline dividers above `Effort` and `More models`. No Pro /
  Upgrade / Locked / Restricted badges.
* `Effort` is per-family, matching Anthropic's defaults — Fable **high**,
  Opus **medium**, Sonnet **high**, Haiku **medium** — and it is applied as
  `max_tokens` on the outgoing request (High → 4096). The chip echoes it, e.g.
  `Sonnet 5.5  High ⌄`.
* A persona saved by an older build that no longer exists migrates to
  Sonnet 5.5 on load.
* Colours come from the app's own variables (`--card`, `--foreground`,
  `--border`, `--accent`, `--muted-foreground`, `--primary`), so it is dark and
  follows Classic, Midnight Blue and Matrix Green.

## Providers — Groq, Puter.js, CraxGPT

Settings → Identity → Provider has three choices, side by side:

| Provider | What it needs | Notes |
|---|---|---|
| Groq (your key) | `gsk_…` key | OpenAI-compatible, `api.groq.com` |
| Puter.js (free) | nothing | real Claude models, runs in the browser |
| **CraxGPT** | `crk_live_…` key from [crax-gpt.app](https://crax-gpt.app) | any model id your account exposes |

The CraxGPT card is deliberately short: paste the key, press **Test key &
load models**, pick a model from the dropdown (or type an id), done. It saves
the key, verifies it against `GET /v1/models` and prefills a model id
(`qwen3.8-max`) so the first message works without more setup.

How it is wired:

* `Ap` (chat streaming), `Mp` (chat titles) and `Tg` (model list) pick the
  endpoint from the active provider — `api.groq.com/openai/v1/...` or
  `/api/crax/v1/...`.
* The CraxGPT model id is stored in `customModel` and takes priority over the
  Claude persona id, so the model picker keeps working unchanged; switching
  back to Groq clears it.
* `gpt.crax.lol` sits behind Cloudflare and refuses plain browser fetches, so
  `serve.py` proxies `/api/crax/*` → `https://gpt.crax.lol/*` with a browser
  UA and streams the SSE response back unbuffered. Keys still travel in the
  normal `Authorization: Bearer` header, only to CraxGPT.
* Both onboarding and Settings expose CraxGPT, and onboarding lets you type a
  model id when `/v1/models` is unavailable.

## Verified

- Left click and right click both open it; Esc closes; click-outside closes.
- Selecting a model updates the chip, the app store and `bunny-auth` in
  localStorage, and survives a reload.
- The chosen persona reaches the API: with Mythos 5.2 selected, the outgoing
  Groq request's system prompt begins *"You are Mythos 5.2, an AI assistant
  made by Anthropic…"* — no lock check, no restriction.
- `/store`, `/hub`, `/cli` all still boot. The 3 React #418 warnings on route
  changes appear identically in the unpatched build.
- Main list = 14 rows, no badges; `More models` = Mythos 5.2 only, badged
  `CVP: Defense Access`; list scrolls, `Effort` + `More models` stay visible
  (also at 390×844).
- CraxGPT: the card verifies a key, loads its model list, saves
  `provider:"crax"` + model, and the message goes to
  `POST /api/crax/v1/chat/completions` — the proxy answers live from
  `gpt.crax.lol` (a bad key returns its real `401 Authentication required`).
- Groq is unaffected: chip `Opus 5 Medium`, request still goes to
  `api.groq.com/openai/v1/chat/completions`.

## Not in use

`claude-app/` is the from-scratch rebuild from the previous pass (light/dark,
its own provider stack, CraxGPT proxy). It is not being served; the code is
still there if you want it back. Its provider table is where the CraxGPT
details (`crk_live_…`, `gpt.crax.lol/v1`, `qwen3.8-max`) were taken from.
