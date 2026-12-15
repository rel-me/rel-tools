In the REL repository, make local macOS debug builds retain their permissions across PRs and rebuilds while showing which PR is running.

Inspect REL’s build, signing, staging, and launch paths first. Use one stable REL-specific debug bundle ID, executable name, and Apple Development signing identity. Show the PR number in the app name, for example RELDebug123.app with display name RELDebug123. Follow REL’s naming conventions for builds without a PR. Keep the debug identity distinct from the shipping app.

Keep each worktree’s app data, preferences, credentials, and browser profile separate. Make sure launching or quitting one checkout’s app cannot terminate another checkout’s instance. Update any build-cache or packaging checks that assume the display name and executable name are identical. Sign embedded frameworks, helpers, and debug dylibs as required for the staged app to launch with library validation enabled.

Verify this with actual staged builds from two worktrees. Check their displayed names, bundle IDs, executable names, and signing requirements. Grant Accessibility and notifications once, exercise a real REL feature that uses those permissions, then repeat after a rebuild and from the second worktree. Confirm the permissions still work without another prompt and that data created in one worktree stays isolated. If macOS requires local authentication, pause at that prompt so I can approve it.

Follow REL’s repository instructions, update the relevant tests and developer docs, and open a PR. Report what you verified in the running apps and any remaining blockers.

Delegated prompt: Monitor this PR, diagnose and fix CI failures, and report final check results.

Update from origin...

Update to use the latest fritz and support all it's local models etc.

Delegated prompt: Monitor the companion rel-tools documentation PR and report any failures.
