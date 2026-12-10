# REL documentation website

The public guides in this directory are the canonical source for the repository
and [docs.rel.me](https://docs.rel.me):

- `CLI.md` → `/cli/`
- `APP.md` → `/app/`
- `PROXIES.md` → `/proxies/`
- `ACTIONS.md` → `/actions/`
- `CODEX_PLUGIN.md` → `/codex-plugin/`
- `CLAUDE_CODE_PLUGIN.md` → `/claude-code-plugin/`
- `MCP.md` → `/mcp/`
- `BROWSER_DIAGNOSTICS.md` → `/browser-diagnostics/`
- `SESSIONS.md` → `/sessions/`
- `RPC.md` → `/rpc/`
- `SDK.md` → `/sdk/`
- `RUBY.md` → `/ruby/`
- `CRAWLER.md` → `/crawler/`
- `CRAWLEE.md` → `/crawlee/`
- `PLAYWRIGHT.md` → `/playwright/`

Edit those source files, not the generated guide files under
`src/content/docs/`. `scripts/sync-docs.mjs` prepares the Markdown for
Starlight before each build.

## Local development

```sh
npm ci
npm run dev
```

When developing these guides through REL's `make docs-dev`, generated outputs
and dependency checkouts live in the checkout's isolated tree under
`Machine/REL/worktrees/` under `BUILDS_ROOT` (default `$HOME/Builds`). Documented links keep `docs/node_modules`, `docs/dist`,
and `docs/.astro` usable at their usual paths. REL installs npm dependencies at
the physical build path so `npm ci` cannot replace the storage link.

Validate the production build and internal links with:

```sh
npm run check
```

CI validates every documentation change. Production deployment is managed by
the proprietary product repository so Cloudflare credentials remain private;
it builds this repository's `main` branch as the canonical source.
