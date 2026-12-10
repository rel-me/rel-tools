# Configure the build storage root

## User request

> Move the \~/Builds/  to the /Volumes/External drive. We'll need to modify all the scripts (in all the git repos in projects etc) using it.. perhaps they should all ready an env var that specifies "/Volumes/External/Builds/" instead of hardcoding.

## User follow-up

> These AGENTS.md instructions replace all previously provided AGENTS.md instructions.
>
> Create a branch and PR. Commit and push changes when completing a task. If there are no code changes, don't create a PR. In a sub-agent, monitor the PR and fix failures. If a PR changes after a successful run, monitor the PR again in a sub-agent to make sure it passes.
>
> Log each change's user requests and delegated prompts in a separate file under `docs/prompts/`, named `YYYYMMDDHHMMSS_{short-prompt-name}.md`. Use the current local time in 24-hour format for the sortable prefix and a descriptive lowercase hyphenated name. Append follow-up prompts for the same change to that file.
>
> When building a Git worktree that uses `Machine/` under `BUILDS_ROOT` (default `$HOME/Builds`), run `touch` on `.active` in each worktree-specific build directory under that root before starting the build. This creates the marker on first use and refreshes its modification time on subsequent builds.
