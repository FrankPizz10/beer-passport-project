# Agent worktrees

Create implementation checkouts with `./bp worktree` before editing. The default
root is the workspace's persistent `.agent-worktrees` directory. This fits the
current BeerPassport workspace sandbox and the existing Safe Git allowlist.
`BP_AGENT_WORKTREE_ROOT` can select another dedicated, user-owned root.
Temporary directories, symlink paths, traversal and roots inside Git checkouts
are rejected.

## Setup and permission boundaries

The configured Safe Git server must expose `self_check` and
`create_worktree`. The CLI reads the existing Codex MCP configuration and calls
only enabled tools. It verifies the repository identity, Safe Git checksum and
audit health, and Git metadata access before creation. Safe Git performs and
audits creation, and the CLI verifies the resulting checkout. A successful
creation is required before implementation. Filesystem access checks alone
cannot prove sandbox write access.

The workflow makes no permission changes. If the default root is unavailable,
inspect `./bp worktree doctor hub` and the configured sandbox. Do not broaden
an allowlist to work around a refusal.

For a separately approved home-directory root, Frank can create it and edit
the existing configuration manually:

```sh
mkdir -m 700 "$HOME/AgentWorktrees"
"${EDITOR:-vi}" "$HOME/.codex/config.toml"
```

After explicit approval, add only the exact `$HOME/AgentWorktrees` path to
`CODEX_SAFE_GIT_ALLOWED_REPO_ROOTS` in the existing
`[mcp_servers.codex_safe_git.env]` table, retaining the existing roots. Use
the full absolute path in TOML. Retain protected branches and audit settings.
If needed, add only `create_worktree` to the existing Safe Git
`enabled_tools` list. Do not authorize the home directory or temporary paths.
Start a new Codex session with the additional writable directory after the
approved configuration change:

```sh
export BP_AGENT_WORKTREE_ROOT="$HOME/AgentWorktrees"
codex --cd "$HOME/SoftwareProjects/BeerPassport" --add-dir "$BP_AGENT_WORKTREE_ROOT"
```

The additional writable directory and Safe Git allowlist are separate
permissions. Do not restart an active session to apply configuration.

## Create and inspect

```sh
./bp worktree doctor server
./bp worktree preflight server --name a53-server --branch feat/a5-3-schema-authority-next --base origin/staging/2.0 --owner codex-a53
./bp worktree create server --name a53-server --branch feat/a5-3-schema-authority-next --base origin/staging/2.0 --owner codex-a53
./bp worktree list server
```

Safe Git requires a clean source checkout. When the default checkout is dirty,
pass `--source-repo /absolute/path/to/a/clean/registered/worktree`. It must
belong to the same repository. Safe Git accepts the source's HEAD or a local
branch at the requested revision. If the remote-tracking revision has no
matching local branch, preflight stops. Verify the remote head separately
before choosing the base. Never switch or clean another agent's checkout.

## Recover without changing the source

```sh
./bp worktree recover server --source /private/tmp/existing-worktree --name recovered-server --branch feat/recovered-server --owner codex-recovery
./bp worktree recover server --source /private/tmp/existing-worktree --name recovered-server --branch feat/recovered-server --owner codex-recovery --apply
```

Use `--source-repo` when a clean anchor is needed. The source must be
registered to the same repository and owned by the current user. The first
command only inspects it. The second creates a new Safe Git worktree and
copies staged and unstaged binary patches and non-ignored untracked files.
It verifies the recovered state and leaves the source untouched. Ignored
files are not copied. Conflicts, symlinks, submodules and sensitive paths
require manual review. If recovery fails, preserve both checkouts and inspect
them. A detached source without a matching local branch may require a
separately approved local branch before recovery.

## Cleanup

```sh
./bp worktree cleanup server --name recovered-server --owner codex-recovery
```

Cleanup is a plan by default. Only after Frank explicitly approves removal and
confirms no session is using the checkout, pass `--apply --confirm` with the
exact absolute path shown in the plan. Dirty, untracked, ignored, committed or
ownership-mismatched worktrees are refused. Cleanup preserves the branch.
There is no forced removal or automatic branch deletion.

## Reuse

`scripts/agent_worktrees.py` separates repository identity and workspace
selection from the Safe Git policy and recovery logic. Other projects can
supply their own repository mapping and persistent root. The module requires
Python 3.11 or later, Git and the configured Safe Git MCP server.
