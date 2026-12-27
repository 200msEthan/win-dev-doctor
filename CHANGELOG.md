# Changelog

All notable changes to `win-dev-doctor` are documented in this file.

## [Unreleased]

## [1.2.0] - 2026-12-27

### Added
- **15 New Diagnostics:**
  - **AI & MCP:** `claude` (Claude Code CLI version & `settings.json` validation, `#665`), `codex` (OpenAI Codex CLI version & `config.toml` validation, `#666`), `mcp-servers` (missing commands across registered MCP client configs, `#677`), `local_llm` (`llama-server`, `vLLM`, `Jan` default port conflicts, `#673`), and `gh copilot` (`#482`, `#633`).
  - **Developer Toolchains & Languages:** `mypy` (`#538`, `#629`), `kotlin` (`kotlinc`, `#635`), `scala`/`sbt` (`#545`, `#634`), `meson` (`#670`), and `nginx` (`#668`).
  - **Windows & Workspace Hygiene:** `workspace-deps` (bloated `node_modules`/`.venv`/`target`, `#674`), `user-bin-links` (broken symlinks & zero-byte shims, `#675`), `~/.ssh/config` permissions & syntax (`#579`, `#639`), Windows paging file status (`#636`), and `TEMP`/`TMP` writability & free space (`#637`).
- **CLI & Workflows:**
  - `wdd check --format html` standalone visual report (`#669`).
  - `wdd check --quick` fast mode skipping slow network/VM checks, plus `wdd doctor` alias (`#671`).
  - `wdd check --changed` and `--failed` using the last check snapshot (`#672`).
  - `wdd check --watch` retry failing checks until recovery (`#640`).
  - `wdd fix --only <check_id>` to safely apply a single check fix (`#663`).
  - `wdd init --preset python|node|rust|ai|docker` templates (`#664`).
  - `wdd profile export` and `wdd profile import` (`#632`).
  - `wdd diff --baseline` (`#631`).
  - Zsh completion output and installation (`#638`).
  - **Continue** MCP client support in `wdd setup` (`#642`).
- **Documentation:**
  - Auto-generated full check table in `README.md` via `scripts/generate_checks_table.py` (`#453`, `#667`).
  - Expanded `SECURITY.md` with threat model for `fix`, `kill`, `clean`, and MCP (`#461`, `#627`).
  - Added `docs/MCP.md` reference for MCP tools, resources, prompts, and client configs (`#456`, `#625`, `#628`).

### Fixed
- Warn when `.wslconfig` memory or swap exceeds host RAM (`#676`).
- Show Windows optional feature states when WSL or Docker probes fail (`#678`).
- Suggest existing commands in `wdd explain` (`#641`).
- Log plugin load failures in `registry.py` instead of swallowing errors silently (`207e97c`).
- Escape `|` and newlines in `--markdown` / `--clipboard` table cells (`207e97c`).

## [1.1.0] - 2026-12-18

### Added
- **21+ New Diagnostics:** `ansible`, `atuin`, `bazel`/`bazelisk`, `chezmoi`, `dua`/`ncdu`, `fastfetch`/`neofetch`, `fx`, `graphviz` (`dot`), `lm_studio`, `mongosh`, `mosh`, `ninja`, `oha`, `pandoc`, `playwright`, `podman`, `pyright`, `tesseract`, `torch_cuda` (PyTorch CUDA vs NVIDIA driver), `typst`, and `yazi` (`#463`, `#464`, `#503`, `#511`, `#515`–`#529`, `#622`, `#624`, `#630`).
- **CLI & Reporting:**
  - `wdd watch --only` to re-run checks on an interval with change highlighting (`#446`, `#512`).
  - `wdd explain <check-id>` command (`#465`).
  - `wdd report --share` with username, hostname, and token sanitizing (`#447`, `#510`).
  - `wdd check --format junit` JUnit XML output (`#469`), `--clipboard` to copy the Markdown report (`#440`, `#473`), `--timeout` / `WDD_CHECK_TIMEOUT` (`#467`), `--tag` / `-t` (`#621`), `--exclude` (`#613`), and `--ascii` (`#623`).
  - `wdd ports --process` name filter (`#608`).
  - `wdd clean --dry-run` per-category size breakdown (`#619`).
  - `wdd fix --yes` / `--non-interactive` alias (`#618`).
  - `wdd completion --install` shell completion installer (`#471`).
  - User-level config support so checks can be disabled once across all projects (`#450`, `#513`).
- **MCP Server & Setup:**
  - Added **Gemini CLI** (`#514`) and **Roo Code** (`#472`) support to `wdd setup`.
  - Added `wdd setup --list` to inspect supported MCP clients (`#617`).
- **Documentation & Tests:**
  - Added `docs/CHECKS.md` with auto-generation script, `docs/CI.md`, `docs/CONFIGURATION.md`, `docs/FIX_AND_ROLLBACK.md`, expanded `CONTRIBUTING.md` tutorial, and `README.md` FAQ (`#610`, `#615`, `#616`, `#620`, `#626`).
  - Added fuzz/property tests for `.wdd.toml`, `wdd init` smoke tests, and MCP stdio JSON report tests (`#609`, `#611`, `#614`).

### Fixed
- Automatically use `wdd check --plain` output on non-UTF-8 streams, including legacy Windows cp866/cp1251 consoles (`#427`, `#462`).
- Honor `NO_COLOR` and `--no-color` across command output (`#612`).
- Kill the Docker process tree on timeout so a stopped Docker Desktop cannot stall checks (`#425`, `#509`).
- Default MCP HTTP server `--host` to loopback with explicit exposure warning (`#435`, `#468`).
- Preserve `%VARIABLES%` in user `PATH` as `REG_EXPAND_SZ` (`#504`) and resolve tools through quoted `PATH` entries (`#505`).
- Match port process names across Unicode forms and keep JSON non-ASCII (`#428`, `#506`).
- Bounded, side-effect-free WSL distro probe with timeout and localized no-distro handling (`#426`, `#508`).
- Read UTF-16 Windows Terminal settings and resolve `~/.ssh` / `~/.gitconfig` through redirected Windows profiles (`#422`, `#433`, `#502`, `#507`).
- Unlink symlinks and junctions instead of recursing into them during cache cleanup (`#432`, `#476`).
- Keep built-in checks and report duplicate plugin IDs (`#429`, `#477`), create report parent directories on non-ASCII paths (`#434`, `#474`), and share one `PATH` entry identity between report and fixer (`#431`, `#475`).
- Pin historical Scoop manifests for release updater tests (`#466`).

## [1.0.0] - 2026-12-13 (Stable Release)

`win-dev-doctor` leaves beta. From now on the project follows strict [Semantic Versioning](https://semver.org/):
patch releases for fixes, minor releases for new checks and features, and a major release only for breaking CLI or JSON changes.

### Added
- **Elevation-aware fixes:** `wdd fix --long-paths` (enable Windows `LongPathsEnabled`, `#55`) and `wdd fix --defender` (Defender exclusions for common dev folders, `#54`). Both preview the exact change, apply only from an elevated terminal, and otherwise print a copy-paste elevated PowerShell command.
- **Automatic winget updates:** the release workflow now opens or updates the `microsoft/winget-pkgs` manifest PR for `ReillyWalter.WinDevDoctor` on every release (`#104`).
- **CLI:** `wdd check --markdown` (compact report for LLMs and issues), `wdd fix --wslconfig`, named backups with `--list-backups` / `--restore` (`#403`, `#408`), project config applied from `.wdd.toml` / `pyproject.toml` (`#397`), `wdd init`, `wdd fix --interactive`.
- **MCP:** `wdd fix` apply and rollback exposed as MCP tools (`#412`).
- **GitHub Action:** composite action for auditing Windows runners (`#409`) and a Scoop manifest kept up to date by the release workflow (`#420`).
- **New diagnostics:** `ollama`, `ssh`, `loopback`, `protobuf`, `repo_hygiene` (tracked `.env` files), PowerShell profile size, WinGet upgrades, `.wslconfig` memory/swap caps, ssh-agent service state, hosts file validation, Scoop shims, non-MSVC Rust toolchain, large Cargo target dir, low free disk space, and Windows Terminal detection in the encoding check.
- Registry integrity test guaranteeing unique check IDs and complete metadata.
- **1,232 passing tests** across 140 diagnostics.

### Contributors
Thank you to everyone who built `win-dev-doctor` in its first two weeks:
`@reillywalter`, `@Aaditya1305`, `@ktwu1997`, `@FranklinNexus`, `@Alkhanizi-hashem`, `@Yaswanth-15`, `@hedigrrr1`, `@NginxL`, `@adhirajdevtiwari`, `@ryzetv7505`, `@Mugunth007`, `@devashish10079`, `@friedman-max`, `@rithuvarshiniudhayakumar-oss`, `@Yash200531`, `@Aadithya-kl`, `@omarelshamy25x`, `@ocakciomursel-pixel`, `@Daronely`, `@amulyapalani`, `@Priyanshu8959`, `@kalongol`, `@mir-ashiq`, `@Abdulrehman1978`, `@anushkasingh-commits`, `@gardemia-desing`, `@chenxiaokeng666-prog`, `@KiranSinha872`, `@Turbo-Light`, `@TheNinoDev`, `@prathameshsawant6636`, `@s1reyash`, `@janya-mahesh`, `@zaytrillinaudio`, `@qorud02`.

## [0.4.6] - 2026-12-12

### Added
- **CLI & Reporting:**
  - `wdd check --category` (`-c`) to filter checks by category (`#379`), `--parallel` for bounded concurrent execution (`#376`), and `--deep` opt-in checks.
  - `wdd completion powershell|pwsh|bash` shell completion generator (`#390`).
  - `wdd kill --name` with `--dry-run` preview and PID reuse protection (`#399`).
  - `wdd ports --docker` to map listening TCP ports to Docker containers (`#391`), plus `--verbose` (`-v`) redacted command previews (`#400`).
  - SARIF diagnostic export (`#383`), stale workspace build directory scanner (`#401`).
- **MCP Server & Clients:**
  - `win-dev-doctor://report` (Markdown) and `win-dev-doctor://path` (JSON) MCP resources (`#394`).
  - MCP check progress notifications (`notifications/progress`) and per-check durations (`#395`).
  - Opt-in MCP client registration tool (`#402`) and setup support for **Windsurf, Zed, and Cline** (`#396`).
- **35+ New Diagnostics:**
  - Windows system & environment: `dev_drive`, `pending_reboot`, `clock_sync`, `virtualization`, `onedrive`, `recent_crashes`, `temp_bloat`, `browser_caches`, `powershell_policy`, `encoding`.
  - Toolchains & package managers: `winget`, `scoop`, `ruby`, `conda`, `python_env`, `pipx_tool`, `poetry_tool`, `dotnet`, `msvc`, `cpp_tools`, `java_android`, `xcode_clt`, `homebrew`, `docker`, `local_dbs`, `ide_cli`, `deno`, `fnm`, `eza`, `zoxide`, `starship`, `httpie`, `helm`, `kubectl`, `uv_tool`, `php_env`, `postgres`, `jvm_build`, `cloud_cli`, `task_runner`.

### Fixed
- Decode localized Windows diagnostic output (`#377`) and improve Git signing checks (`#380`).

## [0.4.5] - 2026-12-11 (1-Week Anniversary Release)

### Added
- 12 new community-contributed checks: `path_length` (persisted Windows PATH length limits, `#332`), `cloudflared` (`#333`), `watchexec` (`#334`), `pre_commit` (`#335`), `cuda` (`#336`), `corepack` (`#337`), `terraform` / OpenTofu (`#338`), `git_signing` (`#339`), `choco` (`#340`), `just` (`#341`), `lazygit` (`#342`), and `bun` (`#343`).

### Fixed
- Pinned `README.md` CI badge to `branch=main` and dropped `macos-latest` from `ci.yml` due to GitHub Actions queue timeouts.

### Contributors
Huge thank you to everyone who contributed during the first week of `win-dev-doctor`:
`@reillywalter`, `@FranklinNexus`, `@Alkhanizi-hashem`, `@Yaswanth-15`, `@ktwu1997`, `@hedigrrr1`, `@NginxL`, `@adhirajdevtiwari`, `@ryzetv7505`, `@Mugunth007`, `@devashish10079`, `@friedman-max`, `@rithuvarshiniudhayakumar-oss`, `@Aadithya-kl`, `@omarelshamy25x`, `@ocakciomursel-pixel`, `@Daronely`, `@amulyapalani`, `@Yash200531`, `@Priyanshu8959`, `@kalongol`, `@mir-ashiq`, `@qorud02`, `@zaytrillinaudio`, `@janya-mahesh`, `@s1reyash`, `@prathameshsawant6636`, `@TheNinoDev`, `@Turbo-Light`, `@KiranSinha872`, `@chenxiaokeng666-prog`, `@gardemia-desing`, `@anushkasingh-commits`, `@Abdulrehman1978`.

## [0.4.4] - 2026-12-10

### Added
- `wdd init` command to generate a `.wdd.toml` project config with auto-detected checks.
- `wdd fix --interactive` (`-i`) step-by-step confirmation wizard for PATH and Git fixes.
- `wdd://report` MCP resource (`resources/list` and `resources/read`) plus MCP troubleshooting prompts (`#322`).
- 15 new community-contributed checks: `kustomize`, `oxlint`, `clang`, `starship_config`, `taskwarrior`, `glow`, `pip_config`, `poetry_tool`, `ruff_tool`, `windows_terminal`, `tldr`, `volta`, `k9s`, `caddy`, and `lazydocker`.
- Light mode for standalone HTML reports (`#310`), JSON Schema output (`#314`), saved check report diffing (`#315`), `wdd setup --status` (`#316`), and README MCP client table (`#319`).
- Expanded test suite to **635 passing unit tests** with **33 contributors**.

### Fixed
- Recognize PATH directory aliases without reporting false shadows (`#318`).

## [0.4.3] - 2026-12-09

### Added
- HTTP/SSE MCP transport (`wdd mcp --transport http`), interactive TUI mode (`wdd tui`), and Windows symlinks/Developer Mode helper (`symlinks` check).
- Entry-point plugin discovery (`win_dev_doctor.checks` entry points) in `registry.py`.
- `readOnlyHint` and `destructiveHint` MCP tool annotations.
- `power_plan` and `app_aliases` diagnostics checks, plus persisted Windows PATH snapshot export/compare (`#309`).

### Fixed
- Cross-platform path normalization in `app_aliases` check for Linux/macOS CI.
- Disabled `uv` cache in `ci.yml` during GitHub Actions cache service outage.

## [0.4.2] - 2026-12-08

### Added
- 20+ new community-contributed checks & diagnostics: `py_packaging`, `dotnet`, `dust`, `minikube`, `js_global_path`, `biome`, `kind`, `python_launcher`, `sops`, `age`, `media_cli` (FFmpeg/ImageMagick), `git_defaults`, `trivy`, `gomodcache`, `tilt`, `direnv_hook`, `pipx`, and `gitignore_global`.
- `wdd clean --json` / JSON cache size & cleanup reporting, `.pre-commit-hooks.yaml`, and faster CI (`uv` cache + Python 3.12 macOS matrix).
- Expanded test suite to **517 passing unit tests**.

## [0.4.1] - 2026-12-07

### Added
- `wdd ports --count` to print only the number of listening ports.
- `wdd check --plain` for plain ASCII status tags (`[PASS]`, `[WARN]`, `[FAIL]`).
- 24 community-contributed developer tool & environment checks: `act`, `bandwhich`, `bat`, `btm` (bottom), `delta`, `fd`, `fzf`, `hyperfine`, `jq`, `make`, `mise`, `mkcert`, `ngrok`, `path_length` (Windows User PATH length warning), `procs`, `pyenv`, `ripgrep`, `sd`, `shellcheck`, `shfmt`, `tokei`, `xh`, `yq`, and `zig`.
- Expanded test suite to 398 passing unit tests.

## [0.4.0] - 2026-12-06

### Added
- `preview_fixes` and `generate_report` MCP tools in `wdd mcp` (8 tools total).
- `wdd ports --watch` (`--interval`) live terminal port monitor.
- `wdd config` (`--json`) to inspect detected AI MCP clients and config paths.
- Community-contributed checks and CLI flags: Hyper-V/WinNAT excluded TCP port ranges (`excluded_ports`), Go toolchain (`golang`), Git LFS (`git_lfs`), GitHub CLI auth (`gh_cli`), custom SSL CA bundle (`ssl_ca`), Linux inotify/open-file limits (`linux_limits`), `wdd version --verbose`, `--no-color`, and `wdd list --json`.

## [0.3.3] - 2026-12-05

### Added
- `wdd check --strict`, `wdd check --quiet` / `-q`, `wdd report --only`, and `wdd clean --older-than`.
- Automated PyPI Trusted Publishing in `release.yml`.

## [0.3.2] - 2026-12-04

### Added
- `wdd setup` to auto-configure Claude Desktop, Claude Code, Cursor, and VS Code with `.bak` backups.
- `wdd report -o report.html` standalone dark HTML diagnostic report.

## [0.3.0] - 2026-12-04

### Added
- `wdd fix` with timestamped JSON backups and `--rollback`.
