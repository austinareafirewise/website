## 2026-12-11

- **Correct the setup record, its plugin data folders and the runbook's
  sign-in page note**
  ([#57](https://github.com/austinareafirewise/website/pull/57)).
  The start-of-pull-request check's carry-over: `docs/claude-code-setup.md`
  now records Claude Code 2.1.345, run by the worktree sessions started
  that afternoon, in its used table and its Versions table, and its
  Versions prose says the check reads the version of whichever session
  wrote last. While the coordinating session runs 2.1.341 and the
  worktree sessions 2.1.345, the check can't be relied on to exit 0 at
  any given moment: it exited 0 in this pull request's worktree at 15:09
  Central, and at about 15:12, from the main checkout, the same record
  gave "version changed: Claude Code is 2.1.341" (T194). The record also
  names the three data folders Claude Code keeps for plugins in
  `~/.claude/plugins/data/`, which a plugin's folder hash can't see.
  `docs/05-runbook.md`'s "The sign-in page's appearance" no longer says
  the page's look has no CloudFormation resource; it says the stack's
  template doesn't set it. T123's row now names only the comment in
  `infra/cognito-hosted-ui.css` and the choice of moving the CSS into
  the stack. Adds T194. Closes T100.
