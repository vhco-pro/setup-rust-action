# Setup Rust action

Install a specific stable Rust toolchain with a checksum-verified rustup installer.
The action uses `rust-toolchain.toml` from the caller's checkout and supports
native GitHub-hosted Linux AMD64/ARM64, macOS AMD64/ARM64, and Windows AMD64.

Call this action from a job with read-only checkout permissions, pinned to a full
released commit SHA. See the [release history](https://github.com/vhco-pro/setup-rust-action/releases)
for the exact release and associated commit.

```yaml
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    with:
      persist-credentials: false
  - uses: vhco-pro/setup-rust-action@769912ec49bd9d0d43b7046df2baef6a8b282572 # v0.1.0
    with:
      toolchain-file: rust-toolchain.toml
  - run: cargo --version
```

A minimal consumer file looks like this:

```toml
[toolchain]
channel = "1.100.1"
profile = "minimal"
components = ["clippy", "rustfmt", "llvm-tools-preview"]
```

The `rust-version` output reports the installed release. The action adds the
Cargo binary directory to the job path. Optional job-level `CARGO_HOME` and
`RUSTUP_HOME` variables must be absolute; the defaults are the standard Rustup
locations in the runner's home directory. Python 3.11+ is needed for TOML parsing.

The [`tools/rustup.toml`](tools/rustup.toml) lock records the official Rustup
installer release and SHA-256 digests for supported native hosts. A version bump
needs all matching checksums. The native integration test invokes the action on
each supported runner and the Python suite tests download verification and invalid
configuration.

License: Apache-2.0.
