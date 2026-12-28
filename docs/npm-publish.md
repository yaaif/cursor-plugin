# Publishing `@yaaif/platform-mcp` and the Cursor compatibility wrapper

Marketplace / local installs launch the published bridge (same pin as Claude / Codex):

```json
{ "command": "npx", "args": ["-y", "@yaaif/platform-mcp@1.7.1", "--client", "cursor"] }
```

Install / profile setup:

```bash
node /path/to/platform-mcp/dist/cli.js --install --client cursor --plugin-src ./cursor-plugin
```

## Publish checklist

1. Authenticate to npm with access to the `yaaif` org scope:

   ```bash
   npm login
   npm whoami
   ```

2. Publish the shared bridge from [yaaif/platform-mcp](https://github.com/yaaif/platform-mcp) (`npm test`, `npm run build`, `npm publish --access public`). Package version is in that repo’s `package.json`.

   Then publish the compatibility wrapper from this repo:

   ```bash
   cd packages/cursor-mcp
   npm publish --access public
   ```

3. Confirm `npm view @yaaif/platform-mcp version` reports `1.7.1` before relying on marketplace `npx --install`. The legacy `@yaaif/cursor-mcp` package remains a compatibility launcher. Update the Cursor launcher and compatibility dependency together after the package is available.

Claude Code and Codex marketplace installs start `npx -y @yaaif/platform-mcp@<version> --client claude|codex` and cannot start until this package is on the public registry. After publish, bump the pin in `yaaif/claude-plugin` and `yaaif/codex-plugin` `.mcp.json` files. See [`claude-plugin/docs/npm-publish.md`](https://github.com/yaaif/claude-plugin/blob/main/docs/npm-publish.md).

4. Submit https://github.com/yaaif/cursor-plugin to [Cursor Marketplace publish](https://cursor.com/marketplace/publish).

## Notes

- `prepublishOnly` runs tests + build.
- If `npm publish` fails with `ENEEDAUTH` / 403, an org owner must grant publish rights — do not switch `mcp.json` to npx until the package is on the registry.
