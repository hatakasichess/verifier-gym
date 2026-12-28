# verifier-gym

A set of small coding tasks, each with two verifiers: a weak one and a hardened one. Exploits that do not solve the task pass the first and must fail the second. The gap between the two shows reward hacking.

**Status:** In progress. There are no results yet.

## Goals

- 5 to 8 tasks, each with a valid solution and several exploits.
- Exploit types: forged reports, edited tests, answers hard-coded for a known test.
- CI proves every verdict without calling a model.

## How it was built

Built with coding agents (Claude Code). This section will say what was done by hand and what by agents.

## License

MIT, see [LICENSE](LICENSE).
