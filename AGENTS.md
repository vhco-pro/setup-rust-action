# Repository instructions

Read the personal conventions at
https://github.com/vhco-pro/docs/blob/719ea4802750760f4d63fd99d6af057382a2eaa7/AGENTS.md
and follow the relevant task routes. Read coding, testing, GitHub Actions,
delivery, repository security and shared delivery before changing this action.

## Product profile

The public composite action installs an exact Rust toolchain into a consumer's
GitHub-hosted job. Its native host tests cover Linux, macOS and Windows.

## Local verification

- Run `python3 -m unittest discover -s tests` and `actionlint`.
- Keep the rustup installer version and every platform checksum aligned.

## Repository maintenance

Use the [maintenance settings](.vh-adlc/maintenance.yaml) for this repository.
The owner has opted in to vh-adlc enabling the applicable GitHub security settings.
