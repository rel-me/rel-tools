# User request

Watching REL work, isn't really a primary use case. Remove that language from the site and docs.
The primary feature set is a very configurable browser with isolated sessions and proxy and fingerprinting protections.

Add codex plugin option to the home page as a way to use it.
Create a claude plugin and test it too.
Then use REL and see if you can find any bugs.

## Delegated prompt for GPT-6 Luna

Monitor the PR for codex/gabriel/rel-plugin-checks in rel-me/rel-tools with gh until CI finishes. Use /Users/gabe/.codex/worktrees/7d63/rel-tools. Fix failures caused by this change, verify, commit and push fixes and monitor again. Preserve unrelated changes. Do not merge or deploy. Report results and blockers.

## Monitoring after the beta compatibility fix

Monitor the PR for codex/gabriel/rel-plugin-checks in rel-me/rel-tools with gh until CI finishes. Use /Users/gabe/.codex/worktrees/7d63/rel-tools. Fix failures caused by this change, verify, commit and push fixes and monitor again. Preserve unrelated changes. Do not merge or deploy. Report results and blockers.

## Monitoring follow-up

Run gh pr checks 276 --repo rel-me/rel-tools --watch --interval 15 from the default working directory. Wait for the command to complete and report final results. No checkout needed for monitoring.

## Monitoring after the CLI guide changes

Monitor rel-me/rel-tools PR #276 after the CLI guide changes. Run gh pr checks 276 --repo rel-me/rel-tools --watch --interval 15 from the current directory until it finishes. Fix failures caused by these changes in the sibling rel-tools checkout, verify and push any fixes, then monitor again. Do not merge or deploy.

## Monitoring after verifying the example on REL

Monitor rel-me/rel-tools PR #276 at the latest commit with gh pr checks 276 --repo rel-me/rel-tools --watch --interval 15. Wait until all checks finish, fix any failures caused by these changes, and report the result. Do not merge or deploy.
