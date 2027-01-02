# YAA\F Cursor Plugin

**Publisher:** BeezLabs US Inc · **Author:** Karthikeyan Venkatesan (kn@beezlabs.com)

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Official Cursor plugin for **customers and partner developers** to build on [YAA\F](https://yaaif.com):

1. Authenticate to a YAA\F environment (Keycloak OIDC + PKCE)
2. Create skills and load them into the tenant catalog
3. Scaffold / deploy MCP servers and register tools
4. Create ambient workflows and test-trigger them
5. Create and maintain Scenarios (Agent Specs) — including Admin UI **Open in Cursor**

**Repository:** https://github.com/yaaif/cursor-plugin  
**Marketplace name:** `yaaif`

## Install

Requires **Node.js ≥ 20**. Marketplace installs launch the published `@yaaif/platform-mcp@1.7.1` bridge. For a local installation, build a platform-mcp checkout with `npm ci && npm run build` and use its installer.

```bash
cd ~
node /path/to/platform-mcp/dist/cli.js --install --client cursor
```

The installer downloads the matching `v1.7.1` source and stages a stable bridge
under `~/.yaaif/cursor/bridge/` (no temporary npx path). It asks you to choose
hosted `https://platform.yaaif.ai` or another YAAIF URL (`--yaaif-url` /
`--profile` for scripts). Use `--plugin-src ./cursor-plugin` for a local
checkout, `--plugin-ref` for another source ref, `--plugin-sha256` for archive
verification, or `--plugin-source-base-url` for an enterprise mirror.

Then in Cursor: **Plugins → + Add → Add local plugin** → select
`~/.cursor/plugins/local/yaaif`. Reload the window and run `/yaaif-login` then
`/yaaif-doctor`.

Air-gap: `npm install -g ./yaaif-platform-mcp-1.7.1.tgz` then
`yaaif-platform-mcp --install --client cursor --plugin-src ./cursor-plugin --offline`.

`--setup detect|profile|login|whoami|all` remains available after install.

### Cursor Marketplace / Team Marketplace

Install **yaaif**, then configure plugin variables (Customize → Plugins → Configure). Defaults point at hosted YAA\F:

```bash
export YAAIF_OIDC_AUTHORITY=https://platform.yaaif.ai/auth/realms/yaaif
export YAAIF_OIDC_CLIENT_ID=yaaif-cursor
export YAAIF_API_BASE_URL=https://platform.yaaif.ai
export YAAIF_AGENT_BASE_URL=https://platform.yaaif.ai/agent-service
export YAAIF_CONTROL_PLANE_BASE_URL=https://platform.yaaif.ai/control-plane-service
export YAAIF_APPROVAL_BASE_URL=https://platform.yaaif.ai/approval-service
export YAAIF_DEFAULT_TENANT_ID=<tenant-uuid>   # optional
```

| Variable | Default |
|----------|---------|
| `YAAIF_PLATFORM_PROFILE` | `hosted` (`local-hybrid` / `local` / custom id) |
| `YAAIF_OIDC_AUTHORITY` | `https://platform.yaaif.ai/auth/realms/yaaif` |
| `YAAIF_API_BASE_URL` | `https://platform.yaaif.ai` |
| `YAAIF_AGENT_BASE_URL` | `https://platform.yaaif.ai/agent-service` |
| `YAAIF_CONTROL_PLANE_BASE_URL` | `https://platform.yaaif.ai/control-plane-service` |
| `YAAIF_APPROVAL_BASE_URL` | `https://platform.yaaif.ai/approval-service` |
| `YAAIF_DEFAULT_TENANT_ID` | optional UUID |
| `YAAIF_OIDC_CLIENT_ID` | `yaaif-cursor` |

Prefer **`yaaif_platform_use`** + **`yaaif_ensure_session`** over hand-editing every URL.

Your YAA\F operator must enable the public Keycloak client `yaaif-cursor` (PKCE, no client secret).

### Local Traefik (`platform.yaaif.local`)

Match OIDC to Keycloak `KC_HOSTNAME`. Hybrid stacks (tunnel issuer `.com`, APIs `.local`) should use:

```bash
export YAAIF_OIDC_AUTHORITY=https://platform.yaaif.com/auth/realms/yaaif
export YAAIF_OIDC_CLIENT_ID=yaaif-cursor
export YAAIF_API_BASE_URL=https://platform.yaaif.local
export YAAIF_AGENT_BASE_URL=https://platform.yaaif.local/agent-service
export YAAIF_DEFAULT_TENANT_ID=<tenant-uuid>   # optional
```

Do not point OIDC at `.local` if Keycloak’s hostname is `.com` — that breaks the login cookie (`Restart login cookie not found`). See [configure-environment.md](docs/configure-environment.md).

### Local install (developers)

`--install` copies a real directory (Cursor can ignore/break on
symlinks/junctions for logos + plugin discovery).

```bash
cd ~
git clone https://github.com/yaaif/cursor-plugin.git
node /path/to/platform-mcp/dist/cli.js --install --client cursor --plugin-src ./cursor-plugin --no-login
```

Then **Plugins → + Add → Add local plugin** → `~/.cursor/plugins/local/yaaif`.

Logo: `assets/logo.png`. Relative path in `plugin.json` — do not rely on a GitHub raw URL for local installs.

For local platform stacks, see [configure-environment.md](docs/configure-environment.md) (`local-hybrid` + ClickHouse for ops telemetry).

## Update (already installed PCs)

### Marketplace / Team Marketplace

1. Cursor → **Plugins → yaaif** → Update (or remove + reinstall **yaaif**)
2. **Developer: Reload Window**
3. Run `/yaaif-doctor`

Marketplace PCs only receive a new version after that release is **published** to the Cursor marketplace. Local git changes in this repo do not auto-reach them.

### Local plugin install

```bash
cd /path/to/cursor-plugin
git pull
node /path/to/platform-mcp/dist/cli.js --install --client cursor --plugin-src . --no-login
```

Then **Developer: Reload Window** and run `/yaaif-doctor`. Profiles under
`~/.yaaif/cursor/` are kept. Successful updates remove superseded staging files
and move them to `~/.yaaif/cursor/plugin-backups/`; use `--keep-old-versions`
to opt out. Failed installation or verification restores the previous plugin and launcher configuration before returning the error.

### After any update

- Prefer `yaaif_platform_use` + `yaaif_ensure_session` over hand-editing every URL.
- Local Traefik (`*.yaaif.local`): use profile `local-hybrid` (or `local`). The bridge auto-loads mkcert `rootCA.pem` when possible; otherwise set plugin var `YAAIF_EXTRA_CA_FILE` to the CA PEM:
  - macOS: `~/Library/Application Support/mkcert/rootCA.pem` (or copy to `~/.yaaif/cursor/mkcert-rootCA.pem`)
  - Ubuntu/Linux: `~/.local/share/mkcert/rootCA.pem` (after `mkcert -install`)
  - Windows: `C:\Users\<you>\.yaaif\cursor\mkcert-rootCA.pem` (or your mkcert `CAROOT`)
- Confirm with `/yaaif-doctor` until `ready: true`.

## Runtime

The MCP bridge is [`@yaaif/platform-mcp`](https://github.com/yaaif/platform-mcp), launched via:

```json
{ "command": "npx", "args": ["-y", "@yaaif/platform-mcp@1.7.1", "--client", "cursor"] }
```

To start the marketplace bridge directly:

```bash
npx -y @yaaif/platform-mcp@1.7.1 --client cursor
```

Requires **Node.js ≥ 20**. No Go toolchain.

## Skills and commands

| Skill / command | Purpose |
|-----------------|--------|
| `yaaif-auth` / `/yaaif-login` | Platform profile + login + tenant |
| `yaaif-doctor` / `/yaaif-doctor` | Connectivity / TLS / auth diagnostics |
| `yaaif-wiki` / `/yaaif-wiki` | Read-only tenant/Common Wiki, proposal and rebuild inspection |
| `yaaif-platform-updates` / `/yaaif-updates` | Read-only platform version and release-job inspection |
| `yaaif-plan-usecase` / `/yaaif-plan` | Use-case plan → approve → create Scenario + agents/skills/workflows |
| `yaaif-scenario` / `/yaaif-scenario` | Create or maintain a Scenario (Agent Spec); Admin UI Open in Cursor |
| `yaaif-create-skill` / `/yaaif-new-skill` | Author + load skill (prefers platform local lifecycle tools) |
| `yaaif-platform-tools` / `/yaaif-platform-tools` | Discover/call agent-service built-in local tools |
| `yaaif-ops-support` / `/yaaif-ops` | Read-only incident triage (session/ambient/desktop) |
| `yaaif-create-mcp` / `/yaaif-new-mcp` | Scaffold + deploy HTTP MCP, or publish command/stdio MCP to the desktop Package Registry |
| `yaaif-create-ambient` / `/yaaif-new-workflow` | Ambient workflows |

### Read / browse tools

| Tool | Purpose |
|------|--------|
| `yaaif_catalog_overview` | Snapshot of agents, skills, MCPs, ambient, local tools |
| `yaaif_local_tools_list` / `yaaif_local_tool_get` / `yaaif_local_tool_call` | Agent-service built-in local tools (skill lifecycle, files, ambient, …) |
| `yaaif_dev_session_ensure` | Cursor authoring session (auto default skills agent) |
| `yaaif_skill_tools_check` | Verify skill tools against local + MCP catalogs |
| `yaaif_skill_validate_module` / `yaaif_skill_develop` / `yaaif_skill_guided_draft` / `yaaif_skill_update_module_files` / `yaaif_skill_edit_section` | Skill lifecycle locals |
| `yaaif_list_ambient_workflows` / `yaaif_trigger_ambient_workflow` | Ambient locals |
| `yaaif_files_list` / `yaaif_files_search` / `yaaif_file_load_context` / `yaaif_load_artifacts` / `yaaif_file_share_link` / `yaaif_generate_file` | File local tools (ADK artifact name + version) |
| `yaaif_session_files_list` / `yaaif_file_artifact_versions` / `yaaif_file_get_extracted` / `yaaif_file_artifact_delete` | File REST helpers (`/api/files…`) |
| `yaaif_ops_analyze` / `yaaif_ops_correlate` / `yaaif_ops_*_get` | Read-only ops incident correlation + failures |
| `yaaif_doctor` | Profile + OIDC + health + session + catalog + local tools + file registry/artifacts + ops_api + ops_telemetry |
| `yaaif_plan_verify` / `yaaif_plan_dry_run` / `yaaif_plan_execution_*` | Plan verify / dry-run / resume |
| `yaaif_agent_spec_create` / `get` / `list` / `update` / `delete` / `update_segment` / `upsert_slots` / `bind` / `coverage` / `processing` / `metrics` / `sync_workflow_design` / `sync_from_objects` / `sync_to_objects` / `adopt` / `publish` | Scenarios (Agent Specs) |
| `yaaif_platform_export` | Shell exports + Cursor variables JSON |
| `yaaif_agent_list` / `yaaif_agent_get` / `yaaif_agent_create` / `yaaif_agent_update` | Agents |
| `yaaif_skill_map_agents_merge` | Safe skill↔agent mapping (union) |
| `yaaif_skill_list` / `yaaif_skill_get` / `yaaif_skill_read_file` / `yaaif_skill_file_tree` | Skills + files |
| `yaaif_mcp_tools_list` / `yaaif_mcp_tool_get` / `yaaif_mcp_servers_list` / `yaaif_mcp_server_get` / `yaaif_mcp_deployments_list` | MCP catalog + deployments |
| `yaaif_mcp_deployment_create` / `deploy` / `update` / `redeploy` / `stop` / `delete` / `status` / `logs` / `k8s_status` / `register` | MCP deploy lifecycle (compose + kubernetes_gitops) |
| `yaaif_deployment_settings_get` / `yaaif_deployment_settings_status` | Deployment-service preflight (read-only) |
| `yaaif_api_key_list` / `yaaif_api_key_create` / `yaaif_api_key_bind_deployment` / `yaaif_api_key_*` | Scoped API keys for MCP → platform APIs (not S2S) |
| `yaaif_ambient_agent_list` / `yaaif_ambient_agent_get` / `yaaif_ambient_workflow_list` / `yaaif_ambient_workflow_get` / `yaaif_ambient_runs_list` | Ambient |
| `yaaif_approval_strategies_list` / `yaaif_approval_strategy_create` / `yaaif_approval_strategy_publish` | HITL strategies |
| `yaaif_desktop_workers_list` / `yaaif_desktop_skill_mapping_set` | Desktop workers + skill maps |
| `yaaif_desktop_tool_packages_list` / `yaaif_desktop_tool_package_inspect` / `yaaif_desktop_tool_package_publish` / `yaaif_desktop_tool_package_update` / `yaaif_desktop_tool_package_delete` | Command/stdio MCP Package Registry (add/update/remove catalog entry from a local codebase) |
| `yaaif_desktop_tool_package_install` / `yaaif_desktop_tool_package_upgrade` / `yaaif_desktop_tool_package_uninstall` / `yaaif_desktop_tool_package_worker_status` | Install, upgrade, or remove a package on desktop worker(s) |
| `yaaif_roles_list` / `yaaif_user_list` / `yaaif_user_get` / `yaaif_user_create` / `yaaif_user_role_set` | Tenant users + create/role change (`users:write`; ADMIN grant needs `confirm_admin_grant`) |

## Docs

- [Getting started](docs/getting-started.md)
- [Configure environment](docs/configure-environment.md)
- [Partner workflows](docs/partner-workflows.md)
- [Platform local tools](docs/platform-local-tools.md)
- [File artifacts](docs/file-artifacts.md)
- [Ops support (read-only)](docs/ops-support.md)
- [Threat model](docs/threat-model.md)
- [SECURITY.md](SECURITY.md)

## License

Apache-2.0 — see [LICENSE](LICENSE).

## Tenant governance

`yaaif-governance` gathers authorized tenant business context, interviews for missing requirements, diagnoses failures, and prepares guardrail/harness policy changes. It starts with effective permissions and uses a preview → explicit confirmation → apply workflow. It never grants permissions or treats tenant documents as authorization. Retention is inspection only; infrastructure, data purges and run controls are excluded.

OpenCode: `/yaaif-governance`. Cursor/Claude Code: the `yaaif-governance` command or skill. Codex: `$yaaif-governance`. VS Code/JetBrains: **YAAIF: Governance Agent** (JetBrains copies the bundled instructions for AI Assistant).

Requires a bridge and backend containing the governance tools, validation routes and conditional-write middleware. Prepare and test the packages together before publishing; do not point a live install at an unpublished version. A saved configuration does not by itself prove runtime enforcement.
