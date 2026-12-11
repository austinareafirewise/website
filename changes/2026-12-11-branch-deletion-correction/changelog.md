## 2026-12-11

- **Correct docs/08's branch deletion after a squash merge**
  ([#55](https://github.com/austinareafirewise/website/pull/55)).
  `docs/08-making-changes.md` §2.3 now says that after a squash merge
  `git branch -d` deletes a branch while its upstream still contains its
  head, and refuses once that ref is gone, rather than always refusing;
  that the branch's head is checked against the commit that was merged
  before `-D`; and that `gh pr merge --delete-branch`, run in the linked
  worktree that holds the branch, leaves the local branch, which the
  worktree's removal deletes (CLAUDE.md's lessons on both, and
  `docs/this-repository.md`'s "Merging"; the first reproduced again in a
  throwaway repository with Apple Git 2.54.0). T177's row now says T176
  corrected docs/08 §2.3. Closes T176. Also records the move of the
  shared state to the state root, made after #54 merged (e1ed34b), at
  03:27 to 03:28 Central on 2026-12-11: `python3 scripts/pr-state.py
  make-state-root`, `move-state` (which moved `pull-requests.tsv`, the
  TODO.md ID counter and `memory/`; there was no `specs/` to move),
  `python3 scripts/setup-claude-memory.py`, `python3
  scripts/check-claude-setup.py` (no differences) and the backup each
  exited 0, `prs count` gave 0 and the merge lock was free; the
  coordinating session, the only one running, was restarted at 03:32,
  and the maintainer added the state root to its folders at 14:52.
  CLAUDE.md, `docs/this-repository.md` and `docs/08-making-changes.md`
  now say that R1's exception, which had every pull request worked in
  the main checkout until the state moved, ended then, and
  `docs/reviewing/README.md` that the state has moved. #54's entry below
  now names README.md among the files that mark a merge by hand as out
  of the norm. The setup record gives the desktop app as 19.9903.1, with
  Claude Code 2.1.341 in the coordinating session and 2.1.345 in the
  worktree sessions started that afternoon. Closes T184. Lesson: a
  worktree session's transcripts are in a project folder of their own.
