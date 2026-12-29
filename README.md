# krtiiik-skills

Personal collection of [Claude Code](https://claude.com/claude-code) skills.

## Install

```
/plugin marketplace add Krtiiik/skills
/plugin install krtiiik@krtiiik-skills
```

## Skills

| Skill | Description |
| --- | --- |
| `krtiiik:grilling` | Grill the user about a plan, decision, or idea in rounds on a local interactive page (context, diagrams, option buttons), then confirm the shared understanding on a summary page. |
| `krtiiik:plan-write` | Plan a large piece of work in one intensive session: survey the code, try out what is unverified, grill you in rounds, and write tickets that agents can implement in parallel. Start it by name. |
| `krtiiik:plan-execute` | Implement a plan from `plan-write`: one agent per ready ticket, in parallel, landed on your branch as one straight line of commits after your approval. Start it by name. |
| `krtiiik:bump-version` | Cut a release: suggest a semver bump from the changelog, confirm it, update the changelog and version files, commit and tag, then offer to push both. |
| `krtiiik:worktree-task` | Run one task end to end in a worktree session: work, commit, a uniform report (commits, tests, to consider, TODO suggestions), then optionally merge into main safely alongside peer sessions. |
| `krtiiik:update` | Update this plugin to the latest version by refreshing its marketplace from GitHub first. |
| `krtiiik:cp-modelling` | Model combinatorial problems with constraint programming: settle the modelling language, choose a viewpoint, state constraints with globals, break symmetry, add implied constraints, set the search and test on small instances. Backed by references on constraints, symmetry, search, solvers and common problem classes, with literature sources. |
| `krtiiik:setup-project` | Set up Claude for a project: assemble a `CLAUDE.md` (plus optional settings and hooks) from the [guidelines](./skills/setup-project/guidelines/) (how Claude should work) and [technicalities](./skills/setup-project/technicalities/) (project-specific commands and enforcement) you pick. |

### Adding a `setup-project` guideline or technicality

Drop a Markdown file into `skills/setup-project/guidelines/` (general rules for how Claude approaches work) or `skills/setup-project/technicalities/` (the project's specific tooling and commands); its frontmatter `description` is what the picker shows. The format is documented in [`SKILL.md`](skills/setup-project/SKILL.md).

## Credits

- **grilling** is adapted from the
  [`grilling` skill](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md)
  in [mattpocock/skills](https://github.com/mattpocock/skills) by Matt Pocock,
  used under the MIT License. **plan-write** and **plan-execute** are inspired by the
  `wayfinder`, `to-tickets` and `implement-spec` skills in the same repository. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

[MIT](LICENSE) © Krtiiik. Third-party material is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
