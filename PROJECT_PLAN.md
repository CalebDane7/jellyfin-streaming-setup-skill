# EZ Stream Movies Skill Plan

## Source Prompt

The user wanted the private local Jellyfin recovery workflow turned into a public GitHub skill/remedy for people searching how to easily watch or stream movies from a computer or server.

## Public-Safety Decision

Do not publish the private local `jellyfin-local` skill. It contains machine-specific paths, local account names, LAN addresses, TV addresses, and local credential-store references.

Create a separate public skill that contains only portable Jellyfin setup and troubleshooting knowledge, generic scripts, official Jellyfin documentation links, and runtime prompts for private values.

## Prompt-Fidelity Matrix

| Source | Requirement | Surface | Proof Method | Status |
| --- | --- | --- | --- | --- |
| User prompt | Public GitHub skill/remedy | Git repo | Public-safe repo exists and pushes to GitHub | done |
| User prompt | Helps anyone stream movies from computer/server | README and skill | README includes search-friendly setup language and skill workflow | done |
| User prompt | Gets setup done automatically | Skill and scripts | Scripts probe, Quick Connect, Linux setup, Windows probe/firewall helper | done |
| Private context | Do not publish local machine secrets | Whole repo | Secret/private-data scan before push | done |

## 2026-06-25 Build Receipt

- Created a separate public-safe local working tree for the new repository.
- Added `ez-stream-movies/SKILL.md`, public setup/troubleshooting references, OpenAI skill metadata, README, MIT license, and helper scripts.
- Validation run:
  - `quick_validate.py ez-stream-movies` passed.
  - Python scripts passed `py_compile`.
  - Linux shell helper passed `bash -n`.
  - Windows PowerShell probe parsed successfully through `powershell.exe`.
  - Private-data scan found no local user names, local LAN IPs, prior TV codes, credential-store paths, GitHub tokens, or the private Jellyfin port. The only hit was a generic Windows `%ProgramData%` log path.
- Published public GitHub repo: `https://github.com/CalebDane7/ez-stream-movies-skill`.

## 2026-06-25 Rename Receipt

- Renamed the public brand from `Jellyfin Streaming Setup Skill` to `EZ Stream Movies Skill` because the user wanted a more likable name using `e` and `z`.
- Renamed the skill folder and frontmatter name to `ez-stream-movies`.
- Kept Jellyfin in descriptions, examples, and source links so people searching for Jellyfin streaming setup can still find and use it.
- Validation run after rename:
  - `quick_validate.py ez-stream-movies` passed.
  - Python scripts passed `py_compile`.
  - Linux shell helper passed `bash -n`.
  - Windows PowerShell probe parsed successfully through `powershell.exe`.
  - Private-data scan found no local user names, local LAN IPs, prior TV codes, credential-store paths, GitHub tokens, or the private Jellyfin port.

## No-Regression Carry-Forward

- Preserve the private `jellyfin-local` skill for this machine.
- Keep public instructions generic and source-linked.
- Never commit passwords, access tokens, cookies, one-time TV codes, local usernames, local LAN IPs, private TV identifiers, or encrypted credential-store paths.
- Public scripts may prompt for passwords and codes at runtime, but must not print or persist them.
- Final proof before public claim: skill validation, script syntax checks, secret/private-data scan, git status, and GitHub public repo URL.
