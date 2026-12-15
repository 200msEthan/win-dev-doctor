# Interactive Fixes and Rollback Workflow

`wdd fix` applies safe remediation for user `PATH` duplicates/dead entries, Git Windows configuration (`core.longpaths`, `core.autocrlf`, etc.), and optional `.wslconfig` defaults—always creating a timestamped backup before modifying anything.

## 1. Preview changes first (`--dry-run`)

Before modifying your machine, preview the planned changes without writing anything:

```bash
wdd fix --dry-run
```

You can scope the preview or fix to a single area with `--no-path` or `--no-git`:

```bash
wdd fix --dry-run --no-git
wdd fix --dry-run --no-path
```

## 2. Step-by-step confirmation (`--interactive` / `-i`)

Use `--interactive` (or `-i`) to review and approve each fix step individually instead of applying everything at once:

```bash
wdd fix --interactive
```

For each proposed step (such as cleaning up user `PATH` entries or updating global Git settings), `wdd` displays what will change and prompts you to confirm or skip it. Only confirmed steps are applied, and a backup is saved beforehand.

### Non-interactive / scripted runs (`--yes` / `-y`)

If you already reviewed the `--dry-run` output and want to apply all safe fixes without prompts:

```bash
wdd fix --yes
```

## 3. Listing saved backups (`--list-backups`)

Every write performed by `wdd fix` (including PATH, Git config, and `.wslconfig` changes) saves a backup snapshot. List all saved backups, newest first:

```bash
wdd fix --list-backups
```

Each entry prints its backup name and timestamp so you can pick a specific restore point.

## 4. Rolling back changes (`--rollback` and `--restore`)

### Restore the most recent backup

To immediately undo the latest `wdd fix` run:

```bash
wdd fix --rollback
```

### Restore a specific earlier backup

If you ran `wdd fix` multiple times and want to return to an earlier snapshot, pass its name from `--list-backups` to `--restore`:

```bash
wdd fix --restore <BACKUP_NAME>
```

> **Tip:** After rolling back `PATH` changes on Windows, open a new terminal window so the restored user environment variables take effect.

## 5. Additional opt-in fixes

| Command | Behavior |
| --- | --- |
| `wdd fix --wslconfig --dry-run` | Preview missing WSL2 defaults (`memory`, `swap`, `autoMemoryReclaim`, `sparseVhd`) for `%USERPROFILE%\.wslconfig` without overwriting existing keys; re-run with `--yes` to apply (backed up automatically). |
| `wdd fix --long-paths --dry-run` | Preview enabling `HKLM` `LongPathsEnabled=1` (requires an elevated terminal to apply, or prints the exact PowerShell command). |
| `wdd fix --defender --dry-run` | Print copy-paste `Add-MpPreference` PowerShell commands for common dev folder exclusions. |
| `wdd fix --symlinks` | Show guided steps to enable Windows Developer Mode for symlinks. |
