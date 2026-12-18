# Configure a project

Run `wdd init` in the directory where you run `wdd check`, or create
`.wdd.toml` there. For example, a project that needs Node.js, Python and
a local database might use this file:

```toml
[wdd]
checks = ["tools", "ports", "excluded-ports"]
ignore = ["excluded-ports"]
dev_ports = [3000, 5432]

[wdd.tool_versions]
node = "24"
python = "3.13"
```

To keep these settings in `pyproject.toml` instead, use the following tables:

```toml
[tool.win-dev-doctor]
checks = ["tools", "ports", "excluded-ports"]
ignore = ["excluded-ports"]
dev_ports = [3000, 5432]

[tool.win-dev-doctor.tool_versions]
node = "24"
python = "3.13"
```

## Settings

| Key | Accepted values | Effect |
| --- | --- | --- |
| `checks` | Array of nonempty check IDs | Select which checks to run. Omit for the default selection. Use `wdd list` or the [checks reference](CHECKS.md) to find IDs. |
| `ignore` | Array of nonempty check IDs | Remove these checks from the selection. In the example, only `tools` and `ports` run. |
| `dev_ports` | Array of integers from 1 to 65535 | Replace the default development ports for `ports`, `excluded-ports` and the unfiltered `wdd ports` command. |
| `tool_versions` | Table of tool names and quoted numeric versions | The `tools` check compares a full version or a dot-separated prefix. For example, `"3.13"` accepts `3.13.5` and rejects `3.130.0`. |

Check IDs are trimmed, lowercased and deduplicated. For version keys, use
the names probed by `tools`: `git`, `python`, `uv`, `node`, `npm`, `rustc`,
`go`, `docker`, `winget` and `pwsh`. Version ranges such as `">=3.13"`
are invalid.

## Which settings win?

1. User settings load first. If `WDD_CONFIG` is set to a file path, it is
   the only user file considered. Otherwise the loader reads
   `%APPDATA%\wdd\config.toml` when `APPDATA` is set, followed by
   `$XDG_CONFIG_HOME/wdd/config.toml` (default `~/.config/wdd/config.toml`).
   User files use the same format as `.wdd.toml`.
2. The current directory supplies one project file. If `.wdd.toml` exists,
   it takes precedence over the entire `[tool.win-dev-doctor]` table in
   `pyproject.toml`. Settings omitted from the project file inherit user
   defaults. Each later file replaces `checks` and `dev_ports` when specified,
   adds to `ignore`, and overrides `tool_versions` by tool name.
3. `wdd check --only excluded-ports` bypasses both `checks` and `ignore`.
   Port and version settings still apply to the selected checks.
   `wdd ports --all`, `--port` and `--process` bypass `dev_ports`.

The [`wdd schema` command](../README.md#project-configuration) exports the
JSON Schema for saved reports. The CLI validates the TOML settings when it
loads them.
