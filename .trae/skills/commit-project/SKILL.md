---
name: commit-project
description: Commit all current project changes and push them to the Gitee repository. Use when the user asks to 提交项目, commit and push, or push this project to Gitee. Do not use for pulling, rebasing, or branch cleanup.
---

# Commit Project

Target repository: `https://gitee.com/zhao-yuxin-111/advanced-web-level-4-project.git`

Run every command from the project root (`c:\Users\Lenovo\Desktop\高级网页四级项目`).

## Steps

1. Check state: `git rev-parse --show-toplevel`, `git remote -v`, `git branch --show-current`, `git status --short`.
2. If `git rev-parse` fails, initialize the repository:
   - `git init`
   - `git branch -M main`
3. Ensure `origin` points to the target repository:
   - Missing: `git remote add origin https://gitee.com/zhao-yuxin-111/advanced-web-level-4-project.git`
   - Wrong URL: `git remote set-url origin https://gitee.com/zhao-yuxin-111/advanced-web-level-4-project.git`
4. Review the change list before staging. Do not commit credentials, tokens, `.env`, or other secret files. Report them to the user instead of adding them.
5. Stage the project: `git add -A`.
6. Commit: `git commit -m "<message>"`. Use the user's description when given; otherwise `提交项目：<一句话概括本次改动>`.
   - If there is nothing to commit, skip to the push step.
7. Push: `git push -u origin HEAD`.
8. Confirm with `git status -sb` and report the branch, commit hash, and remote.

## Failure handling

- Authentication or permission error: stop and tell the user to configure a Gitee account and personal access token; do not retry repeatedly.
- Rejected non-fast-forward push: report that the remote has newer commits and ask whether to pull first. Never force push.
- Commit hook failure: fix the reported issue, re-stage, and create a new commit.
- Do not push when the user asked only to commit.

## Report

Reply with the commit hash, commit message, branch name, and push result URL. Keep it to a few lines.
