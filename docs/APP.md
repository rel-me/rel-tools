# REL app

REL is a customizable Chromium browser for macOS. A Session keeps its cookies,
logins, and site data on your Mac. You can give each independent Session its
own proxy and choose a browser identity designed to reduce fingerprinting.
Save reusable settings as a Profile and apply it when you create a Session.

Sessions are isolated by default, even when you use the same Profile.
To share cookies, site data, browser identity, and routing, explicitly group
[Sessions](SESSIONS.md) when you create them.

Use the [Codex plugin](CODEX_PLUGIN.md) or [Claude Code plugin](CLAUDE_CODE_PLUGIN.md)
to connect an agent to REL. Keep REL running for scheduled prompts.

REL's embedded browser includes the Clark Browser and ungoogled-Chromium patch
sets. The privacy layer removes built-in Google service integrations and
blocks substituted background-service destinations. Websites you visit can
still load Google resources, and you can open Google pages explicitly.

REL honors Chromium's standard `Referrer-Policy` behavior. Cross-origin requests
send only the referring origin by default; explicit `no-referrer` policies still
suppress it. This allows CDNs that require an embedding origin to serve images
without disabling Cross-Origin-Resource-Policy enforcement.

REL configures Sessions to retain cookies, site storage, and saved logins when
it quits. The privacy layer does not enable automatic clearing on exit. This
preserves website login state; it does not enable Chromium's password manager
or guarantee that every sign-in flow is compatible.

After restart, REL opens each saved Chromium profile on first use. Reading
cookies, including **Copy Session** in a Profile's settings, or requesting
Session statistics opens that Session's existing storage and waits for Chromium
to become ready. You do not need to visit a page first. An unopened Session is
not an empty Session.

The patch sets also remove Safe Browsing malware/download reputation checks,
automatic extension updates, browser Google account synchronization, and
Google-backed Web Push. Third-party cookie restrictions and disabled FedCM can
affect federated sign-in. The current ungoogled download patch also removes
macOS quarantine metadata. These are retained source-policy tradeoffs, not
just telemetry removal.

For provider setup and per-Session assignment, see [Configure proxies](PROXIES.md).

## Tab groups

A Project owns its Sessions, chat, actions, model preference and tab order.
Each new Session is independent by default, including Sessions created from the
same Profile. Shared cookies, site data, browser identity, configuration and
routing require an explicit group choice. Browser state cannot span Projects.
See [Projects, Profiles and Sessions](SESSIONS.md).

Profile edits affect future Sessions. Use **Reapply Profile Configuration**, or
**Reapply Profile to Shared Sessions** for an explicit shared set, to update an
existing Session. Reapply preserves Session IDs, navigation and browser data;
it does not clear cookies or copy new startup cookies into the running Session.
Archiving the final active Session hides its state owner and does not open a blank tab.

Proxy observations do not guarantee exit continuity. The current alias, observed
exit identity and snapshot age are available through the supported
[browser diagnostics](BROWSER_DIAGNOSTICS.md) API when observed; credentials are
never part of a diagnostic export.

Select the intended Project before creating or operating on its resources.
Project chat and Actions belong to that Project. API calls continue to require
explicit Project/Session scope regardless of the selected native window or tab.
Closing one member of a shared set leaves its siblings and their data intact;
archiving the final active member retains its browser data for restoration. Quitting REL preserves
its supported persistent workspace state.

## Content archive

Open **REL → Settings… → Archive** to browse the permanent content archive.
Selecting a folder shows guidance for browsing its contents. Expand a website
and its URL path folders, then select a content file or its `.metadata` sidecar. **Content** and **Metadata** switch between the paired
files; **Show in Finder** reveals the selected file. Use **Refresh** to discover
new captures. Previews display inert text and are limited to 512 KB; the full
saved file remains on disk. Switch to **Captures** to search URL, MIME type,
HTTP status, and capture date (all entered terms must match). Sort by newest,
oldest, largest, smallest, URL, content type, or HTTP status. Size sorting counts
the actual content and sidecar file bytes. The capture list uses a persistent
SQLite index and shows up to 200 results per page. **Previous** and **Next**
navigate matching results; **Refresh** queries the latest saved/pruned captures
without rescanning the metadata files. The detail
pane shows the selected capture’s URL, status, type, date, and sizes.

REL observes complete HTTP GET responses already delivered to browser documents,
frames, and JSON/text API requests. It makes no additional archival requests and
never serves archived content to the browser. HTTP and HTTPS captures, query
variants, and repeat visits have distinct capture filenames. Session cache
clearing and closing a Session do not remove archived content.

Supported content includes HTML, plain text, Markdown, CSV, JSON, XML, RSS, and
Atom. HTML is parsed into a content-only representation: structural elements and
text remain, while all attributes, scripts, styles, forms, embedded frames, and
media are removed. It preserves the response content rather than a rendered
page or a full website replica. Text added later by JavaScript is only preserved
when it also arrives in an eligible response. Other text formats retain the
response bytes after Chromium decodes HTTP transport/content compression. Archive
content is stored in standard gzip (`.gz`) files; `.metadata` sidecars stay
uncompressed JSON. The viewer decompresses content automatically. Existing
uncompressed captures remain readable and count at their actual file size.

Each capture has a JSON sidecar recording its original URL, method, status,
ordered response headers (including duplicates), capture dates, request timing
and identifiers, internal browser-state provenance, MIME type and charset,
source/stored byte counts, SHA-256 hashes, representation, transformation, and
fields unavailable from the capture source. Cookie and authentication response
headers are omitted; request headers and bodies are never archived.

New sidecars use `schema_version: 2`, with flat, typed fields for external tools:
`host`, `scheme`, `port` (when explicit), `url_path`, `url_query`, `mime_type`,
`status_code`, and UTC `archived_at` timestamps. `content_encoding: "gzip"`
describes archival storage, independently of the original HTTP headers.
`source_bytes`/`source_sha256` describe the Chromium-decoded response;
`content_bytes`/`content_sha256` describe the preserved representation before
compression; `stored_bytes`/`stored_sha256` describe the actual gzip file. Each
`file` is a sibling filename, such as `article~<capture-id>.html.gz`, with its
plain JSON sidecar at `article~<capture-id>.html.gz.metadata`. You can query the
metadata with ordinary JSON tools without decompressing content. Unknown,
missing, or corrupt compression metadata produces a preview error rather than
showing compressed bytes as text. Damaged/orphaned sidecars remain accessible
in **Folders** but are omitted from the capture list.

The derived index is stored under `Data/HTTPArchive/.index/catalog.sqlite3`,
separate from the app’s main database. Saves and batch pruning update the index
alongside file changes. Indexed columns support date, size, URL, content type,
HTTP status, and host queries; a SQLite trigram index accelerates substring
filters of at least three characters. Short terms still work but require a scan
of the indexed search text. No body decompression is needed for these queries.

Use **Rebuild Index** after editing, adding, or removing archive files in Finder,
or to recover a damaged index. Rebuilding uses the uncompressed metadata and
actual companion file sizes, skips malformed/orphaned/symlinked captures, and
never rewrites the preserved files. Missing indexes initialize automatically;
interrupted save/prune operations mark the index for automatic reconstruction.
The 1 GB retention cap applies to gzip content and plain sidecars; the derived
SQLite catalog and its temporary journal are additional local storage. Index
pages freed by pruning are reused.

The archive is local to this app runtime under its Application Support
`Data/HTTPArchive` directory. Website/path folders contain uniquely named files
and `{filename}.metadata` pairs. The default cap is 1 GB (decimal), counting both
compressed content and uncompressed metadata bytes. When a save would exceed
the cap, REL prunes the oldest captures and their sidecars in a batch until the retained data, including
the new capture, fits within 800 MB. Existing over-limit archives are also
pruned when the browser runtime initializes. Viewing files does not refresh
their age. A size and age index avoids rescanning the tree on ordinary saves.
You can also remove unwanted files and their sidecars in Finder. Content can include private
pages you visit. The archive does not share cookies, credentials, or browser
storage between Sessions.

Media, JavaScript, CSS, fonts, binary downloads, POST bodies, partial responses,
and unsuccessful network transfers are excluded. Individual responses over
32 MiB, paths with more than 64 directory components, and captures beyond the
128 MiB global in-flight body budget or 128 concurrent captures are skipped. Empty responses without a
response-filter callback are not captured. A 304 response does not create a new
body capture. This is a content archive, not a complete network log or an exact
wire-format record.

## Notifications

Open **REL → Settings… → Notifications** to enable or disable REL's macOS
alerts. **Enable notifications** controls app alerts globally. The individual
choices are preserved while the global switch is off:

- Matching HTTP response rules can notify; they do not reset Sessions.
- **User input required** alerts for detected reCAPTCHA, hCaptcha, Turnstile,
  DuckDuckGo image challenges, verification-code fields, and website permission requests. Open the affected
  group to respond. REL waits briefly for automatic browser checks to resolve
  and avoids repeated input alerts on the same page.

Detection is heuristic. Loading a provider's script alone does not trigger an
alert, and some custom or dynamically inserted prompts may go undetected. REL
does not solve challenges automatically. DuckDuckGo alerts require its challenge
form and a visible image-challenge modal; ordinary search results and background
challenge resources do not trigger an alert.

macOS asks for notification permission when REL first needs to alert you. You can
also choose **Allow macOS Notifications…** on this Settings page. If permission
is blocked, open macOS Notification Settings and allow notifications for REL.
macOS notification and Focus preferences also affect delivery.

The **Website Notifications** section separately controls forwarding allowed
website notifications to the agent. HTTP-rule and input alerts do not require
website permission or agent forwarding.

## Session viewport presets

Use **Session Viewport** beside the address field to choose **Desktop 1440w**, **Wide Laptop 1280w**,
**Laptop 1024w**, **Tablet 768w**, or **Mobile 320w**. Each preset sets the actual page width in
CSS pixels and follows the available window height. The page is centered in a
scrollable canvas; narrower windows keep the selected width and allow horizontal
scrolling. These presets resize the viewport without changing the Session's
browser identity or emulating a device.

The selection is saved separately for each Session and survives restarting REL.
Choose **Fit Window** to use the available space, or **App Default** to inherit
the viewport configured in Settings. Background Sessions retain their selected
width and last visible height.

The group has one bottom panel shared by all of its sessions. Switching tabs
preserves its visibility, expansion, selected tool, and log filters. Its tabs are
**Overview**, **Proxy**, **Browser Identity**, **Filters**, **Site Data**, **Logs**, and **Terminal**. Actions are
managed outside the bottom panel.

The **Proxy** tab has a proxy dropdown and **Add Proxy…**. Choose a saved proxy
or **None** for a direct connection. New Sessions inherit their Profile’s proxy
at creation. Explicitly grouped Sessions share route changes.

The **Browser Identity** tab has an identity dropdown, **Add Browser Identity…**,
and the identity details previously shown in Overview, including User-Agent,
client hints, and fingerprint details. Select a built-in or saved named identity.
**Add Browser Identity…** opens the custom editor with a name field and saves an
identity that any Session can select. Each Session copies the configuration and
keeps independent browser data and its own seed. Saved identities are also listed
in **Settings → Browser Identities**; deleting a template leaves existing Session
configurations intact. Identity changes must match the currently loaded engine; an incompatible baseline or patched choice reports the build/restart requirement without changing the Session. See [Engine builds and restart requirements](#engine-builds-and-restart-requirements).

An undo arrow beside a changed value resets that setting to the current source
Profile default. It asks for confirmation before applying the reset and explains
when an explicit shared group is affected. Linked identity settings reset together
where needed to keep the browser configuration coherent. Cancelling preserves the
value. The arrow disappears when the setting matches its Profile again.

The bottom panel floats over the page. Opening, resizing, and expanding it leave
the page viewport unchanged. Changes in **Filters** apply immediately to all
sessions in the group without resetting them. They affect subsequent requests;
already loaded page content stays in place.

## Quitting REL

Closing the main window leaves REL running. Use **REL → Quit REL** or **⌘Q**
to exit. REL saves workspace state and flushes cookies before closing its
browsers. Cookie saves overlap in small batches to reduce the wait when many
Sessions are open. Quit retains its four-second deadline for asynchronous
cleanup; it does not wait indefinitely for a stalled browser.

### Local Debug permissions and lifetime

Finder and the Dock show the PR number, for example `RELDebug933` for manual
use or `RELDebug933Agent` for automated verification. On main, the names are
`RELDebug` and `RELDebugAgent`. These local builds use the same `RELDebug`
executable, `me.rel.RELDebug` bundle identifier, and Apple Development signing
identity so macOS can retain permission grants. Each checkout and runtime kind
has its own preferences, credentials, and browser data. If you have multiple
Apple Development identities, set `REL_DEV_CODE_SIGN_IDENTITY` to the certificate's
exact name or SHA-1 fingerprint when building.

RELDebug stays running when you start it manually from Finder, Dock, a Run
action, or `make dev-open`. Closing its window leaves it running; quit from the
app menu or press **⌘Q** when finished. If you started it with `make dev-open`,
**Ctrl-C** in that terminal also requests a normal quit.

Automated verification can opt into a 15-minute quit timer with
`make REL_DEBUG_AUTO_QUIT=1 dev-open`. The flag applies only to that launched
Debug process and is not saved in preferences or the app bundle. Later manual
launches stay open. Release builds have no automatic quit timer.

### Building locally from source

In a REL source checkout, run `mise install` once to install the pinned build
tools. `make dev-open`, `make dev-open-config`, and `make stage-app-dev` enter
that environment automatically, including Python 3.11, without requiring shell
activation or an outer `mise exec`.

Local generated outputs, release checkouts, compiler caches, and account dependency
caches live under `~/Builds/Machine/`. Portable CEF SDKs and completed Ghostty
frameworks/resources live under `~/Builds/Global/`. Build storage directory names
use `REL`. The repository's `script/sync_builds_from_mac_mini.sh` only pulls Global
from the Mac mini and refuses to run on the mini. See the
[build storage and migration guide](https://github.com/rel-me/rel/blob/main/docs/CI.md#syncing-the-private-build-machines)
for preview, confirmation, and migration instructions.

In a REL source checkout, `make release-build` builds and signs
`dist/REL.app` using the current version. It does not reserve a release version,
notarize, package, publish, install, or open the app. It requires the configured
Release signing certificate and normal build dependencies. Builds reuse compiler
results and immutable Metal libraries under `~/Builds/Machine/RELBuildCache`, while each
checkout owns its writable build outputs. An unchanged local build verifies and
reuses its signed app; changed sources, settings, toolchains, frameworks, or signing
identities rebuild it. Reuse preserves the existing build timestamp and number.
Remove `dist/.release-build-reuse.json` to force staging. For build prerequisites
and the publication workflow, see the
[repository release guide](https://github.com/rel-me/rel/blob/main/docs/RELEASES.md).

## Start on Login

Enable **Settings → General → Startup → Start on Login** to open REL
automatically when you log in to your Mac. REL uses the native macOS login item
registration for the app. Turn the setting off to remove that registration.

If macOS requires approval, click **Open Login Items Settings…** and allow REL.
The setting refreshes from macOS when you return to REL, including changes made
in System Settings. Registration errors appear below the Startup controls.

## Update channels

After registration validation, REL opens normally while checking for updates
in the background. A slow or unavailable update server does not block startup.
An applicable mandatory update can still require an update after it is
discovered. Registration and paid update-coverage rules continue to apply.

Choose **Settings → General → Updates → Update Channel** to select which
releases REL offers:

- **Regular** receives regular releases and is the default.
- **Beta** also receives preview releases.
- **Staging** receives staging releases as well as Beta and regular releases.

Existing Dev selections carry forward as Staging. Settings encode this channel as
`staging`. The Sparkle feed keeps its historical `dev` identifier so installed
clients continue receiving updates.

The selection is saved across app restarts. Changing channels changes which
future updates are eligible; it does not downgrade an installed version.

## Chat model picker

Open the model control in the Chat composer to search models, filter by provider,
and choose a recent model. Two rows prioritize OpenAI, Anthropic, Google, Ollama,
and OpenRouter. Provider filters with an arrow open setup for that provider;
configured providers filter the model list. The ellipsis at the end of the second
row and the CPU button open Models settings for all providers. Search includes
models from every configured provider.

For models that support them, **Thinking** and **Speed** appear at the bottom of
the picker. Changing the model, Thinking, or Speed applies to the next turn while
keeping the current messages and draft. The composer shows the selected thinking
level and any nonstandard speed; Priority appears as **Fast**. Unsupported controls are omitted.

## AI provider presets

In **Models → Providers → Add Provider**, choose **Fireworks**, **Amazon Bedrock**,
or **Baseten** to fill in an OpenAI-compatible endpoint. Enter that service's API
key, then add the provider. Keys are stored in macOS Keychain. REL discovers the
available models for the Chat picker.

| Preset | Default endpoint |
| --- | --- |
| Fireworks | `https://api.fireworks.ai/inference/v1` |
| Amazon Bedrock | `https://bedrock-mantle.us-east-1.api.aws/v1` |
| Baseten | `https://inference.baseten.co/v1` |

For Amazon Bedrock, change `us-east-1` to your AWS region as needed and use an
Amazon Bedrock API key. AWS access key IDs and secret access keys are not accepted
by this preset. Model availability depends on the endpoint, region, and account.
All three presets use the existing `openai-compatible` provider kind and Chat
Completions API. Endpoints remain editable for custom deployments.

See the provider setup references for [Fireworks](https://docs.fireworks.ai/tools-sdks/openai-compatibility),
[Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-chat-completions-mantle.html),
and [Baseten](https://docs.baseten.co/reference/inference-api/overview).

### Jev browser decisions

Add **TypeSafe AI** in Models → Providers with your TypeSafe API key. Jev is a
separate decision capability, available to the assistant through
[`rel_delegate_browser`](#delegating-browser-work-to-jev). Select an LLM for chat.
There is no paired-LLM setting, and Jev cannot be a chat default. Existing Jev
transcripts remain readable; select an LLM to start a new conversation.

## Session and workspace errors

Errors appear as notices in the window where the action started. A notice stays
visible until you dismiss it with its close button or choose its recovery action,
even if the underlying problem clears first. **Details** expands the message and
**Copy Details** copies its diagnostic details.

Choose **Window → Recent Issues…**, or **Recent Issues** in a notice, to review
earlier errors and their status. A resolved issue can still have an unread notice;
dismissing that notice preserves its resolved status. Background service incidents
use a quiet **Recent Issues** indicator.

For session errors, use **Refresh Sessions** to reload the session list, then
retry the failed action. **Open Settings** lets you review the default Profile.
Refresh is available while the local agent is running and no session refresh or
save is in progress.

**Save Current Workspace** requests a save of the current tabs and layout for
the next launch; it does not restore a previous layout. When the agent rejects a
save as invalid, REL preserves the current draft and allows another save after
the problem is corrected. If the save outcome is uncertain or the workspace
revision has changed, REL blocks further writes until you restart. The button
cannot bypass that protection. **Report a Bug** opens the
report form for further help.

Workspace saves retain the selected bottom-panel tool for each group. A saved
selection of the removed **Actions** tab opens **Overview** instead.

**Debug → Error Recovery** can trigger a session error, a workspace error, or
both. These simulated errors appear in the same notices and Recent Issues
without changing sessions, files, or permissions.
Use **Refresh Sessions** and **Save Current Workspace** to exercise recovery.

## Keeping, archiving and deleting Sessions

Close the REL window or quit REL to keep active Sessions and saved logins for
next time. The Session close buttons and **⌘W** archive the targeted Session.
When a browser popup is open, **⌘W** closes only that popup.
**Archive Shared Group…** in a group's context menu confirms before archiving
all of its active Sessions. Archiving the last active member closes its browser
context without opening a replacement tab.

Open **Settings → Archived Sessions** to find archived Sessions by name or ID.
Use **Restore** to reopen a Session with its original ID, Project, configuration,
page state and browser data. Select multiple rows to restore or delete a batch;
**Delete Selected…**, the Delete key and **Empty Archive…** offer permanent
cleanup with confirmation. Deleted archives cannot be restored.

Archived Sessions expire seven days after archiving. If retained archive data
exceeds **1 GB (1,000,000,000 bytes)**, REL permanently deletes the oldest archives
until it fits. Cleanup runs while REL is running and when opening or changing the
archive. **Prune Now** enforces these limits immediately. A Session larger than
the entire limit can be deleted immediately after archiving.
Shared cookies and site data remain available while another Session uses them.
Their size counts once when all sharing Sessions are archived; deleting one
archived member preserves browser data still used by its siblings.
Archived Sessions do not consume the open-session allowance. Restoring them
requires available capacity under the current Session and plan limits.

**Settings → General → Browser Data → Delete All Sessions…** permanently deletes
active Sessions after confirmation. CLI, SDK, MCP and RPC Session deletion also
remain explicit permanent operations. They do not move Sessions into the archive.

## Database migration and recovery

REL keeps its `Data` directory accessible only to the current macOS user
(`0700`), with the database and its WAL/shared-memory files set to `0600`.
Concurrent workspace and Session operations use SQLite-managed connections so
opening another connection preserves the database's existing file locks.

REL validates its local database before starting normal service. Supported
schema versions 3 through 15 are supported, with older schemas upgraded to schema 15. Before any upgrade or
repair, REL creates a consistent SQLite snapshot including committed WAL data
under `Data/Recovery/<run-id>/original.sqlite3` in its Application Support
folder. Debug builds use their isolated worktree Application Support folder.
Legacy root-level databases and schemas older than version 3 are not imported.

Migration runs against a separate candidate. If a supported migration or data
validation fails, REL rebuilds the current schema and copies valid records.
Invalid optional descriptive metadata can be cleared independently. Records
that cannot be converted safely remain in the original snapshot and are omitted
from the active database. Sessions and Profiles referencing an unrecoverable
proxy are withheld as well; recovery never changes that assignment to a direct
connection. Invalid fingerprint settings withhold the affected record rather
than silently changing its browser identity. Valid sessions remain available.

REL checks types, application decoding, schema structure, and references before
committing the candidate. Activation is one SQLite transaction: interruption
leaves the original database or the complete upgraded database. A concurrent
writer causes recovery to stop so its changes are not overwritten. Restarting
retries from the current data. A successful recovery is not repeated on every
launch.

When records or fields need review, REL displays a recovery notice. Choose
**Show Report**, or **Settings → Service → Show Recovery Report**, to locate
`report.json`. It lists retained counts and affected tables, record IDs, fields,
and reasons. Original values remain in the snapshot. The database's recovery
history identifies committed runs; a folder left by an interrupted attempt is
not proof that its candidate was activated. Recovery does not access or export
Keychain credentials.

Chromium session folders, cookies, and saved logins are preserved. A durable
`Data/Recovery/preserve-browser-storage` marker prevents automatic orphan-folder
cleanup after recovery, including on subsequent launches. Existing session IDs
are reserved so new sessions cannot inherit withheld sessions' storage. Keep the
marker and original snapshot while reviewing recovery. Quarantined records are
not automatically restored; use the original snapshot for diagnosis and careful
repair. Recovery does not manufacture missing records or browser data.

Storage, permission, locking, unreadable database pages, and backup failures
stop recovery without resetting the database. A database from a newer REL build
requires updating REL and is never downgraded. The app remains open with the
service error and **Retry Local Service**. Correct the reported condition and
retry. The service only becomes ready after validation; the supervisor allows
startup backup and recovery to finish instead of restarting them after its
normal health-poll threshold.

## Anonymous diagnostics

On the first normal startup, REL asks whether to share anonymous app usage and
reliability events. Diagnostics remain off unless you select **Share
Diagnostics**. You can change the choice later under **REL → Settings… →
General → Diagnostics**.

The fixed event schema includes app and macOS versions, launch and update
outcomes, agent availability, and the number of open Sessions. Events use a
random identifier that lasts only for the current app launch. They do not
include an account or persistent installation ID, URLs, page content, prompts,
Profile names, credentials, or local logs. Delivery is best effort and failed
events are not stored for retry.

## Free and Pro

REL Free does not require registration. It includes one scheduled prompt, one
custom Profile, one configured AI model provider, and one Proxy. REL Pro allows
more of those saved resources.

REL Pro costs $20/year or $3.99/month. The recurring subscription pays for app
updates during each paid period. Register the license in **REL → Settings… → Plan**
to remove the Free limits. After the subscription expires, keep using covered REL
Pro builds with their Pro features. New app updates, including Chromium and
security updates, stop until you renew and verify the license in Plan settings.

In **REL → Settings… → Plan**, click **What do I get with REL Pro?** to open
the [plan comparison](https://rel.me/pro), or click **Buy Pro** to open the
[REL Pro checkout page](https://rel.me/billing/checkout). Choose monthly or
yearly billing to continue to Stripe Managed Payments.
After confirmed payment, REL shows a compact `REL-KEY-...` license on the
private purchase page. Save the key in your password manager, enter it in the
**License key** field in Plan settings, and click **Activate**. If your version
of REL does not recognize the compact key, use **Key for older REL versions**
on the purchase page. Either form activates the same license. One license
supports two Macs. Deactivate a
Mac in Plan settings before activating a replacement. Keep the purchase page
private and retain it to recover your key. Contact REL support if you lose both
the key and purchase reference. **Manage Billing** opens [Link](https://app.link.com)
for subscription, payment-method, and receipt management. An expired key requires
renewal before activation on another Mac.

REL saves verified build coverage in macOS Keychain. Previously verified,
covered builds keep Pro access through temporary connection failures, including
beyond the update verification grace period. An expired subscription does not
cover a manually installed build created after its coverage cutoff. Renew and
verify before using a newer build with Pro. A disabled or revoked license still
removes Pro access.

Removing registration returns the app to Free and its normal updates. Existing
Sessions and configuration remain, including resources above the Free limits;
Free prevents additional creation beyond those limits. Trial and promo grants
retain their separate expiry and verification rules below.

If you have a `REL-PRO-...` promo code, open the activation prompt shown when
you try to use a Pro feature on the Free plan. Enter the code there. Codes grant
one, two, or three calendar months of
REL Pro, or permanent Pro access, without a checkout or payment method.
Permanent codes can be redeemed exactly once. Campaign codes for timed trials
stop working after their configured number of redemptions.

Each grant is bound to one REL installation using credentials stored in macOS
Keychain. An installation that has already redeemed a managed code cannot
redeem another, and reusing the code cannot transfer access to another Mac.

Plan settings show the end date for timed grants and **Forever** for permanent
grants. REL checks saved access on every startup and contacts REL's server when
the last successful validation is at least 24 hours old. Temporary connection
failures allow up to seven days offline from the last successful validation,
without extending a timed grant beyond its end date. Permanent grants have no
expiry date but still require periodic verification and can be revoked.
Stripe does not track these app-managed redemptions.

At trial expiry, REL automatically returns to Free and keeps existing Sessions
and configuration under the Free plan limits described above.

## Profiles and Sessions

A **Profile** is a reusable template for a new Session. Profiles select the
connection, Session Viewport, network filters, and any browser data that should be copied when a
Session is created. A **Session** is the persistent browser created from that
template. Saving edits updates the template for future Sessions. Explicitly
reapply configuration to existing Sessions when needed; reapply preserves their
IDs, navigation and browser data. Profile edits do not reseed running Sessions.

In **Edit Profile**, **Save** updates the template for future Sessions. **Save & Apply** also reapplies the configuration to every existing Session using that Profile, including shared Sessions. Session IDs, navigation, and browser data are preserved. Saved Profile cookies replace matching cookies; other cookies remain, and pages reload after cookies are applied. Hover over the help icon beside **Save & Apply** for this explanation. Starting URL and Session Viewport apply only to new Sessions.

In the profile editor, **Session Viewport** selects the initial viewport for a new
Session: **App Default**, **Fit Window**, **Desktop 1440w**, **Wide Laptop 1280w**,
**Laptop 1024w**, **Tablet 768w**, or **Mobile 320w**. Fixed widths follow the
available window height. Each Session can change its viewport independently using
**Session Viewport**, immediately to the right of **Browser Identity** in its toolbar.
Profile edits affect the initial viewport of future Sessions. Explicit
configuration reapply updates existing Sessions without resetting browser data.

Manage saved configurations in **Profiles**. REL creates **Default** at startup
if it is missing. An existing **REL** profile becomes Default with the same ID and
settings. Edit Default's configuration in the profiles list; its name is fixed
and it cannot be deleted. Default does not use the custom-profile allowance.
Profiles can use a configured proxy and imported cookies or passwords. The Profiles
list includes a **Browser Identity** column showing Chromium (Baseline), Balanced, Private, Chrome or Custom.

In the Profile editor, **Starting URL** optionally names the HTTP or HTTPS page
to open when REL creates a Session from that Profile. Leave it empty to create
without navigation. Reusing a Profile does not join its existing browser state.
For existing Sessions, use explicit [configuration reapply](#profiles-and-sessions).

In **New Profile**, choose **Proxy → New Proxy…** to add a proxy without leaving
the profile draft. Saving selects the new proxy automatically. Cancelling returns
to the draft without changing its proxy selection. A saved proxy remains available
in Proxies even if you later cancel the profile.

Creating a Session copies the chosen Profile configuration into independent
browser state by default. Sharing requires an explicit group choice; matching
Profile names do not join state. Configuration reapply preserves existing IDs,
navigation and browser data. Browser data is copied or imported during supported
creation/import flows, not switched or reset by changing a template.

Cookies and saved passwords can be imported while Chrome or another supported
Chromium browser is running. REL reads temporary copies of the database and its
recovery journals, including committed changes, without modifying the source
browser's data. Newly created REL sessions initialize their cookie database before
the imported records are written. The temporary copies are removed after import. If the source
files keep changing during capture, REL asks you to retry the import.

### Cookie files

Open the group's **Site Data** tab to import or export cookies. Cookies belong
to the shared group storage. When cookies span more than one domain, use the
domain selector to show one domain or **All Domains**. The cookie search applies
within the selected domain.
**Export…** saves all cookies in that Session, including cookies hidden by the
search filter, with a suggested filename such as `Session123.cookies`.
**Import…** reads a REL `.cookies` file and adds its cookies to the current Session,
replacing cookies with the same domain, path, and name. Other cookies remain.
Reload the page after importing. REL reports any cookies rejected by Chromium.
An empty file leaves a running Session’s cookies unchanged.

In **File → Create Session from Profile**, use **Starting cookies → Choose File…**
to start a new Session from a cookie file. REL imports the file before opening the
first page. If you also choose a Profile’s Browser Data, the file replaces its
cookies while preserving saved passwords. An empty file starts without cookies.
An invalid or unreadable file stops creation with an error.

**New Profile** and **Edit Profile** offer **Starting cookies** under
**Advanced**. Saving imports a snapshot of the file into the Profile’s encrypted browser storage. Each new
Session created from that Profile starts with those cookies; you can move or
delete the original file afterward. Choosing a new file when editing replaces the
Profile’s startup cookies and preserves saved passwords. Existing Sessions retain their browser data. Startup cookie changes apply to
new Sessions, not configuration reapply. In a new Profile, the cookie file
takes the place of another browser data source. Removing a selected file before saving cancels that selection.

In **Edit Profile**, use **Starting cookies → Copy Session** to select a source
Session. The picker lists Sessions using that Profile whose own browser identity
can run on the current engine. If you need cookies from a Session that requires
the other engine, open that Session with its required engine and export its
cookies from **Site Data**. You can then import the file into the Profile.

When you save, REL captures all cookies from the selected Session for future
Sessions and leaves the source Session as it was. Choosing a Session clears the
file selection, and choosing a file clears the Session selection. If the selected
Session becomes unavailable before saving, choose another source or use **Cancel
Cookie Change**.
Both sources are copied into REL’s Application Support data directory as encrypted
Chromium profile storage, using the runtime’s Keychain safe-storage key. REL keeps
no plaintext copy of an imported file. The source Session remains independent of
the saved cookie snapshot.

REL cookie files are versioned JSON containing values and cookie attributes,
including expiration, Secure, HttpOnly, SameSite, and priority. They are plaintext
and can contain login data. Exports have owner-only file permissions; keep them
private. REL accepts its own cookie file format, rather than browser database
files or Netscape cookie files. Cookie files do not include saved passwords,
local storage, or other site data.

Use the session toolbar's **Proxy** menu to select a saved proxy, or **None** for
a direct connection. Saved proxies from earlier REL versions remain selectable
without recreating them or enabling provider-specific sticky sessions.
A proxy can enable either Oxylabs or Bright Data session handling. Changing
its active provider renews the assigned sessions' sticky IDs; editing targeting
within the same provider preserves them. Unrelated edits and transfers retain
saved targeting settings for disabled providers.
REL upgrades stored proxy settings automatically when the updated app starts.
The upgrade preserves saved proxies, sessions, sticky IDs, and login data; it
does not require recreating proxies or importing them again. Earlier app versions
cannot open the upgraded database.

The toolbar **(+) → New Session from Profile** submenu lists saved Profiles.
Selecting a Profile opens a tab in its existing group, or creates the group with
its settings and browser data when absent. The submenu appears only when saved Profiles exist.

Use **File → Create Session from Profile** (Option-Command-T) to choose settings
before creation or copy a saved Profile’s browser data. This form starts with
**Custom** and shows the Profile picker only
when saved Profiles exist. Selecting a Profile with an existing group shows
**Open Tab** and explains that its current settings, cookies, and logins will be reused.
New-group settings and setup inputs are hidden for that selection. When no matching
group exists, its configuration loads into the form and can be edited before creation. AdBlock,
Browser Identity, Proxy, Media Blocking, and Browser Data share one section
with equal-height setting rows. Choosing **Custom** in Create Session
opens a separate editor; **Use Identity** applies it to the draft and **Cancel**
preserves the previous identity. **Edit** reopens a custom identity.
**Show Config** below the section opens a read-only popover with the session
settings and all browser privacy controls, including controls left native. Proxy
uses the same dropdown style as the other settings.
New Custom drafts start with **Allow all images**. **Proxy → New Proxy…** creates
and selects a proxy without losing the draft. Cancelling keeps the current selection.

**Settings → General → Default Profile** controls immediate session creation
in the app and clients that omit a profile, including CLI, SDK, MCP, and Python. With no preference, they use the saved Default profile. The creation
form uses its explicit settings and browser-data choice instead. **None** does
not inherit another Profile’s browser data. Renaming a saved default preserves
its selection; deleting a custom default requires choosing another profile.
The saved Default profile cannot be deleted.
Changing this preference restarts the local agent and preserves existing Sessions.

Schedules that referenced former built-in Profiles keep their settings as explicit
Custom session configurations. New schedules can create a Custom session without
requiring a saved Profile.

## Browser identity

Choose one of three modes in **Browser Identity** when creating a Session,
editing a Profile or changing an existing Session in the bottom panel.

- **Chromium (Baseline)** uses the upstream Chromium defaults without REL
  fingerprint overrides. It requires the Native engine build and a restart.
  The only REL source patch on that build enables CEF screenshot capture.
- **Balanced** is the default on the patched engine. It protects device
  details while limiting changes that can trigger tampering warnings.
  Canvas text stays consistent within each Session. Sites can request
  detailed browser hints, use installed fonts and start embedded audio.
- **Private** applies the strongest protections. It varies rendering by
  site and limits local fonts, detailed browser hints and embedded offline
  audio. Sites may notice the restrictions or require a click to start audio.

Sites can still recognize a Session or flag changes in any mode. Switching
between Balanced and Private preserves cookies, proxy and content settings.
Explicitly grouped Sessions share the change. The Chromium baseline uses
separate storage.

Under **Advanced**, **Chrome** uses Balanced protection with Google Chrome branding.
**Custom** lets you modify a copy of an identity. Choose **Custom** or
**New Browser Identity…**, change supported controls, then choose **Use Identity**.
Cancel preserves the previous identity. **Edit** reopens Custom settings.
Starting from Chromium (Baseline) leaves the privacy controls off; starting from Chrome keeps
Balanced controls and Chrome branding.

In Custom, **Protection** selects the Balanced or Private behavior for enabled
controls. Custom offers language/locale, timezone, CPU-thread, network, device, graphics and
audio controls. You can edit the accepted memory, screen width/height/available
height, scale, storage quota and coherent graphics adapter values rather than
using only a preset. Blank values inherit the device preset. Switching device
preset clears those explicit device values. The editor validates accepted ranges
before saving. Graphics/device controls remain linked where required for coherent
page and worker behavior; their **Linked and fixed controls** disclosure explains
those dependencies.

The numeric seed is editable in Custom for the configured Session and remains
stable there. Opening Custom generates a fresh draft seed; every new Session
receives a fresh seed, including Sessions created from a saved Profile. Cancel
preserves the existing identity. Custom can retain or remove Chrome branding and
choose an explicit accepted Chrome version or follow the bundled engine version.

### Engine builds and restart requirements

CEF loads once per app process. Native and patched identities therefore
require separate engine builds and an app restart in this implementation.
Balanced, Private, Chrome and Custom run on the Private engine. Native requires the
separate Native build. REL rejects incompatible combinations before browser
creation. Disabling all Custom controls leaves the Private engine in place.

Upstream Native preserves the current page, cookies and browser storage, but does
not restore the saved Back/Forward stack across app restarts. That restoration
requires REL’s navigation-history source patch. A startup blank entry is not the
previous saved page. Balanced, Private, Chrome and Custom retain the patched restoration.

For development, select the engine through the supported app build entry point:

```sh
REL_CEF_VARIANT=private mise dev-agent-open
REL_CEF_VARIANT=native REL_ENABLE_DEBUG_NOTIFICATIONS=1 mise dev-agent-open
```

These commands require the REL source checkout and its documented Debug build
setup. The Native build verifies its own pinned screenshot-capable CEF
framework. Both the SDK and browser files stay separate from Private.
Native uses Chromium's default Safe Storage Keychain item, so macOS may
request authorization. No browser-profile data is imported by switching engines.
When the last Native Session closes, logical ownership ends immediately; orphaned
Native storage is physically removed on the next Native startup after Chromium
has released its handles. Switching engines does not clear retained Session data.

Custom cannot restore code removed at build time, change fixed security/embedding
integration, or enable arbitrary independent patch mixtures. Those are explicit
build-only/fixed exceptions. The editor exposes supported behavioral values and
lists linked/fixed constraints; engine changes require a reviewed build/restart.
Site permissions remain real stored grants, rather than emulated fingerprint
values. Routing, content filters and other existing Profile settings still apply
and should be recorded when comparing identities.

Within a compatible engine, use the bottom panel’s **Browser Identity** dropdown to change a Session’s identity;
saving recreates that Session's browser context and returns it to the same page.
An identity change does not replace the already loaded engine. Native, Private
and Chrome all have different evaluation expectations; branding and privacy
controls do not guarantee anonymity or a passing vendor decision.

Built-in Chrome identities follow REL's bundled Chromium version automatically,
including after future engine upgrades. Custom privacy identities derived from
them follow the same version. Opening the database refreshes saved Sessions and
Profiles; saved session-creation defaults and imports resolve the current version
too. Other identity settings, cookies, and saved logins are preserved.
Distinct explicit Chrome version overrides remain unchanged. Saved Chrome and
Edge User-Agent presets also track Chromium; distinct custom User-Agent strings
retain their explicit values.

**Private** uses **Automatic** for language and locale. REL selects the default
language for the proxy's configured country using macOS locale data and keeps
that country as the locale's region. Bright Data country targeting and Oxylabs
country or US state targeting supply this location. For example, Germany uses
`de-DE`, Canada uses `en-CA`, and Belgium uses `nl-BE`. Without a configured
location, REL uses your macOS preferred language.

Enable the proxy editor's **Detect Exit Locale** option to detect the exit country.
It is off by default for new proxies.
It uses the detected exit country instead of the configured target for
Automatic language. When the **Timezone** control is enabled, it also uses the
detected IANA timezone instead of the saved identity timezone. With detection
off, the saved timezone applies; with the control disabled, Chromium stays native. See
[timezone detection and browser identity](PROXIES.md#timezone-detection-and-browser-identity).
For Automatic language or an enabled Timezone control, REL requests
`https://ipwho.is/` through the browser session's agent-owned proxy before preparing
the browser. IPWHOIS.io sees the proxy's exit IP. Successful results are cached for up to 30 minutes per session and upstream
route. A route change invalidates that observation. A failed lookup reports an
error rather than using a different locale or timezone. The option is preserved
in proxy and profile transfers; older transfers import with detection off.
Existing saved proxies keep their current setting, including an explicit off choice.

A country does not identify every resident's preferred language. In Custom, choose **Custom** in the Language row to set an explicit locale such as
`fr-CA`. Custom takes precedence over automatic language selection. The timezone
control uses the detected timezone only when enabled. Native does not emulate a proxy timezone.
Disabling the language control keeps native Chromium language and locale.
The former proxy-level manual locale is retained in storage and API responses,
but Automatic now uses country targeting or exit detection.

For HTTP clients, proxy create/update accepts `detect_exit_locale` (boolean,
default `false` on create and preserved when omitted on update). Proxy responses
include that setting. Session responses include `proxy_country` (configured ISO
country or null) and `proxy_detect_exit_locale`. With detection enabled,
`GET /v1/sessions/{id}/proxy-location` returns
`{ "country": "DE", "timezone": "Europe/Berlin" }` in the standard response envelope, or an error if detection is disabled, the session has
no proxy, or the lookup fails. This lookup does not write a language to the proxy.

Privacy controls cover graphics, audio, device surfaces, language and locale,
time zone, network information, and the CPU thread count reported consistently to windows and workers.
When Network Information protection is enabled, JavaScript RTT/downlink and
opted-in HTTP RTT/Downlink hints use the same rounded session values.
Network measurements are not exposed through those hints. Disabling the control
retains native estimates. Sites must still opt in to receive the hints, and
Permissions Policy can suppress them. These reported values do not change actual
connection speed or route traffic through a proxy.

On the patched engine, Chromium generates the User-Agent with its product version
reduced to `MAJOR.0.0.0`, using the bundled engine's current major. Native retains
upstream CEF's default User-Agent without REL's product override. The engine owns
the base brand list and client hints; Chrome branding uses the supported identity
controls described above. With Private protection and Device details enabled, sites see only the browser
brands with major versions, platform and mobile flag in User-Agent client hints.
With Balanced protection or Device details off, sites can request the full version and CPU details.

Balanced, Private, Chrome and Custom use CPU rendering for 2D canvas, including when
graphics overrides are off. This keeps pixel reads and PNG exports consistent,
but can slow down drawing-intensive pages. Native keeps Chromium’s default
acceleration policy.

Balanced uses a session-wide canvas text scale and glyph coverage. It keeps
ordinary path fills, installed font availability and WebGL sample positions.
The WebGL debug extension reports the selected adapter model when available.

Private graphics protection scopes canvas text geometry, eligible solid text and path
edge coverage, and the visibility of selected decorative local fonts to each
Session and top-level origin. Pages may use fallback fonts. Downloaded fonts
remain available. The native canvas setting disables these linked protections.

Under Private protection, the curated Apple adapter reports the generic `Apple Inc.` and `Apple GPU`
labels through the WebGL debug renderer extension. Other curated adapters
withhold the extension. All curated profiles limit WebGL extensions and make
WebGPU unavailable. On supported devices Private varies the positions of
four antialiasing samples per pixel in the default WebGL drawing buffer.
The sample count stays the same. A `graphics_profile` of `native`
preserves native WebGL and WebGPU independently of canvas protection. All
profiles preserve actual pixel reads and exports. See
[Session graphics settings](SESSIONS.md) for the rendering tradeoffs.
Native input and unlisted surfaces retain their native behavior.

Configured screen dimensions describe the display. Outer window dimensions
continue to describe Chromium's actual host window, independently of the screen
configuration; these controls do not resize the page viewport.

The patched engine's WebRTC default restricts non-proxied UDP connections. Audio
protection's **Standardized (48 kHz)** setting uses 48 kHz for real-time contexts
that omit a sample rate. With Private protection, an embedded frame whose origin differs from the main
page must receive user activation before rendering offline audio. An embedded
player may need to retry after a click or keypress. The main page can prepare
audio on load. Explicit rates and audio samples stay unchanged. **Native audio**
keeps device-preferred rates and permits unattended rendering in embedded
frames. Audio and CPU thread-count controls operate
independently of graphics and device surfaces.

An identity profile cannot guarantee anonymity. Sites may still correlate visits
through stable characteristics such as screen dimensions or the selected GPU
identity. Network identity is separate. Use a Session proxy when traffic must
leave through another route. Proxied Sessions prevent WebRTC from using a
non-proxied UDP route, but REL does not turn a direct Session into a VPN.

## Integration reports

Enable **Show Debug menu** in Settings to access the Pro **Debug** menu.
**BrowserLeaks Tests** can run all diagnostics or an individual page: Canvas,
WebGL, JavaScript, DNS, WebRTC, Chrome extensions, HTTP/2, Client Hints, CSS,
ClientRects, Do Not Track and GPC, fonts, geolocation permissions, TLS, and
content filters/proxy detection. Tests use the selected session's existing
identity and proxy. Geolocation checks inspect permission state without
requesting your coordinates.

The report floats above the browser and opens when testing begins. It shows
loading progress while the page finishes and while the report is created.
Cancel stops the run and leaves its session open for inspection.

Each comparison shows selectable Chrome and REL values, a Pass or Fail result,
and the expectation used. Device tracking hashes should differ from Chrome;
stable capabilities and normalized protocol fingerprints should match.
Explicitly identified live measurements, permission settings, and other session
preferences may vary. Missing or invalid results fail. Failures appear first;
passed matches can be expanded. These comparisons use dated saved Chrome
captures and are diagnostics, not an anonymity guarantee.

### Chrome extension identity

The **Chrome** browser identity exposes one web-accessible extension entry:
**Google Docs Offline**. BrowserLeaks extension detection should report one
extension. REL supplies an inert compatibility resource, not Google's extension
code or offline document functionality. Private and Native identities do not
expose this entry. Create a new tab group to use a different identity.

## Profile asset caches

Caching assets across resets is currently disabled. Its controls and statistics
are hidden in Profiles and Archive settings. Saved Profiles and imported archives
still load, but an enabled cache setting has no effect.

Ordinary Chromium HTTP caches remain scoped to the owning independent Session
or explicit shared set. **REL → Settings… → Archive → Clear Session Caches**
clears these HTTP caches without deleting cookies or site storage.

## Navigation feedback, errors, and retry

Back, Forward, submitted addresses, and link navigations show loading feedback
as soon as navigation starts. The address-bar indicator appears immediately,
and **Reload Page** becomes **Stop Loading**. The current page remains visible
until Chromium replaces it with the next document.

In **Settings → General → Browsing → Page Transition**, choose **Nothing** (the
default) to keep this behavior, or **Fade out** to fade the page away while the
next page loads. The new page appears when loading finishes; stopping restores
the visible page. The preference applies to open Sessions immediately and is
saved across launches. With macOS Reduce Motion enabled, Fade out hides the
page without animation. Loading feedback and Stop remain available in either
mode.

Choose **Stop Loading** to cancel the current load without pausing the Session's
network activity. If the new document has not committed, REL restores the
previous page's address and state. Once the new document has committed, Stop
leaves that document in place. A user-requested stop does not show a navigation
error. Stopping a load also cancels any active browser automation request in
that Session.

Navigation failures show a readable explanation and retain the original source
error. Proxy tunnel failures include the proxy name, upstream HTTP status line,
and available provider diagnostics such as `Proxy-Status` and Bright Data error
codes. For example, Bright Data's `403` / `policy_20000` restriction appears with
the provider's access-denied explanation instead of only Chromium's generic
connection error. Check the provider's policy or configuration before retrying
a persistent rejection.

Expand **Technical Details** for long diagnostics, or use **Copy Details** to
copy the explanation, full retained diagnostics, Chromium error, and requested
URL. Short errors are shown directly. Details remain selectable and the page
scrolls when needed. Credentials, authentication challenges, and cookies are
excluded from proxy diagnostics; retained text is bounded to 8,192 characters
with a truncation marker. Website-generated HTTP error documents remain visible
rather than being replaced by REL's failure page.

Submitting an address immediately makes it the Session's active URL. If the
page or proxy fails, the address field, Application panel, and **Try Again**
button refer to that request. After submitting a different address, refresh
retries the new URL even if it also fails. Typing without submitting does not
change the retry target.

Back and Forward include pages opened by website links in a new window or tab.
Back first walks through the new page's own history, then returns to its opener;
Forward revisits the retained page without reloading its document. Nested pages
use the same controls, with no separate Return button. Navigating to a new
address or opening another page after going Back discards the forward pages.
A website can still close its own popup and return to the opener.

Back and Forward also work with history entries created within the same page.
Submitting an address that only changes its `#fragment` also keeps the current
document available without waiting for a full page reload.

On the Private engine, each Session also preserves its root-page HTTP(S) Back/Forward history and
current position across restarts. Opening the saved page restores that history
without loading its earlier or later pages. Visiting a new page after going Back
discards the forward branch. Clearing the Session’s browsing data removes its
saved history. Popup history, form values, POST bodies, and scroll positions
are not restored across restarts.

Chromium's automatic retries keep the error visible until the page returns a
response. A browser startup failure can be retried with **Try Again**, refresh,
or a newly submitted address; REL recreates that Session's browser and keeps
the latest requested URL.

If AdBlock blocks the main page, REL shows **This Page Was Blocked** with the
requested URL and a filter explanation. Check **AdBlock** in the Session's
**Filters** panel before trying again; retrying with the same blocking rule still
blocks the page. Blocked scripts, images, or embedded frames remain filter log
events and do not mark the main page as failed.

### Loopback AdBlock exclusions

REL allows local development destinations through AdBlock: `localhost`, its
subdomains (such as `app.localhost`), IPv4 loopback addresses in `127.0.0.0/8`,
and IPv6 `::1`. This applies to main pages and subresources in direct and proxied
Sessions, even when a downloaded rule would block them.

Only the destination host is exempt. External requests made by local pages still
use AdBlock rules. Media blocking and media size limits still apply.

### Proxy-provider AdBlock exclusions

In Sessions using a proxy, REL excludes known proxy-provider destinations and
their subdomains from AdBlock by default, including provider websites, APIs, gateways, and diagnostic URLs.
The maintained list covers Bright Data/Luminati, Oxylabs, Decodo/Smartproxy,
IPRoyal, Webshare, SOAX, and Rayobyte. For example, `geo.brdtest.com`,
`ip.oxylabs.io`, and `ip.decodo.com` can load with AdBlock enabled.

These exclusions apply only while a Session has a proxy configured, to main
pages and subresources, with cached or newly downloaded rules. Direct Sessions
use normal AdBlock rules. Removing a Session's proxy restores normal filtering;
assigning a proxy enables the exclusions again. Media blocking and media
size limits still apply. Unrelated requests from provider pages remain subject
to AdBlock, as do ordinary destinations reached through a proxy.

The provider-domain list is maintained with REL app updates. It does not discover every proxy domain
automatically; new provider domains need to be added to that list.

## Session logs

Open **Logs** in the group's bottom panel to follow all of its sessions in one
chronological stream. Choose **All Sessions** or an individual Session ID to
filter the stream. Switching browser tabs preserves that selection, the search,
and category and level filters. Logging runs while each Session is active,
even when the panel is closed, and works with direct and proxied connections.

- **Network → Requests** shows Chromium HTTP and HTTPS request results for pages,
  scripts, stylesheets, images, frames, and fetch/XHR traffic. Entries include
  the method, URL, HTTP status or failure, elapsed milliseconds, and received
  bytes. Redirects include their destination. Results appear when a request
  finishes, fails, or is canceled; an open stream appears when it ends.
- **Network → Filtered Requests** explains requests blocked by Session filters.
- **Chromium → Runtime** includes browser open/close, navigation starts, finishes
  and failures, Back, Forward, Reload, Stop, and network pause/resume activity.
- **Clients → Requests** includes browser operations and individual automation
  actions, with their completion or failure and elapsed time.

Chromium request and activity entries omit request/response bodies, headers,
entered text, URL credentials, and URL fragments. Query parameter names remain
visible with their values replaced by `REDACTED`. Proxy transport diagnostics
remain separate from Chromium request results, so a proxied request can have
both a transport entry and a browser result.

Use the category menu to filter the stream. **Clear Logs** clears all sessions
in the current group, including when the view is filtered to one session, and
live logging continues. Logs remain local to this app's
data directory.

### Log record schema

The log inspector, copied records, and local NDJSON logs use the same flat JSON
object. NDJSON contains one object per line. There is no `data` wrapper, nested
object, or array. Optional fields are omitted when unavailable, never written as
`null`. All names use `snake_case`.

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | string, required | Opaque record ID, suitable for deduplication. |
| `created_at` | integer, required | UTC Unix timestamp in seconds. |
| `category` | string, required | `agent`, `chromium`, `chromium.profile`, `network`, `network.filtered`, or `proxy`. |
| `level` | string, required | Severity, normally `info`, `warn`, or `error`; diagnostic sources can also emit `trace`, `debug`, `warning`, or `fault`. |
| `message` | string, required | Short human-readable summary. Use structured fields for filtering and analysis instead of parsing this text. |
| `session_id` | string | The Session associated with the event. Omitted for unscoped records. This is the only Session identity field; there is no `browser_profile_id` or `tab_name`. |
| `event` | string | Machine-readable event name, such as `navigation_started`, `browser_request`, `browser_action`, or `agent_request`. Unstructured diagnostics may omit it. |
| `url` | string | Destination associated with the event. |
| `method` | string | HTTP method. |
| `path` | string | Local API request path. |
| `page_id` | string | Page handle associated with an API request. |
| `group` | string | Session group associated with an API request. |
| `operation` | string | Browser operation or action, such as `navigate`, `click`, or `type`. |
| `request_id` | string | Request or action correlation ID. Interpret within its Session and event source. |
| `status` | string | Outcome, such as `completed`, `failed`, `canceled`, or `redirect`. |
| `status_code` | integer | HTTP status code, when available. |
| `error_code` | integer | Nonzero Chromium/CEF error code, when available. |
| `resource_type` | string | Chromium resource classification, such as `document`, `script`, `image`, or `xhr`. |
| `reason` | string | Filter reason, such as `adblock`. |
| `duration_ms` | integer | Elapsed milliseconds. Zero is a valid measurement. |
| `received_bytes` | integer | Received byte count reported by Chromium. Zero is a valid measurement. |
| `redirect_url` | string | Redirect destination. |

Event-specific fields appear only when relevant. Additional scalar fields
(strings, numbers, or booleans) may be added; consumers should tolerate them.
Event fields cannot overwrite the required fields or `session_id`.

Navigation example:

```json
{"id":"e57b6b74-170c-4fcd-a9bf-e96a9af98448","created_at":1788762428,"category":"chromium","level":"info","session_id":"Session78","event":"navigation_started","message":"Navigation started: about:","url":"about:"}
```

Request result example:

```json
{"id":"b37c10ef-a84c-4e11-9ad8-4f531e96eaad","created_at":1788762429,"category":"network","level":"info","session_id":"Session78","event":"browser_request","message":"GET https://example.com/: HTTP 200","method":"GET","url":"https://example.com/","resource_type":"document","request_id":"1:42","status":"completed","status_code":200,"duration_ms":42,"received_bytes":1024}
```

Activity messages use `Summary: URL` when a URL is present. Request messages
use `METHOD URL: result`; timing, size, resource type, and redirect destination
remain in their own fields. Browser URLs retain the redaction described above.
Non-HTTP(S) URLs are reduced to their scheme, such as `about:` or `data:`, so
inline document content is never included.

This format replaces the nested log schema. Existing nested records are not
converted or supported by the new readers.

## Site permissions

Website permissions are stored by origin inside each Session's isolated
Chromium profile. A request for location, notifications, microphone, camera,
or clipboard access shows a browser-attached prompt with **Not Now**, **Don't
Allow**, and **Allow**. Not Now saves no decision. Don't Allow remains denied,
and Allow is reported only after Chromium stores the real permission.

Open the Session tab menu and choose **Site Permissions** to inspect the current
site. **Revoke** returns one capability to Chromium's default prompt state for
that origin and Session. Decisions do not move to another Session. Before a
microphone or camera allow decision, device enumeration hides device labels and
stable IDs.

## Settings configuration transfers

In **Settings → Profiles, Proxies, or Schedules**, the glass button
group contains **Add (+)**, **Edit**, a divider, **Import (down arrow)**, and
**Export (up arrow)**. Select a row to enable export. Import opens a text editor with a **Paste** button to insert the clipboard
contents; export shows selectable text with a **Copy** button. No file picker is involved.
Imports create new records and remain subject to the plan's creation limits.
Existing records are not overwritten.

Profiles and schedules use a versioned JSON envelope:
`{"format":"rel.<kind>","version":1,"configuration":{...}}`. The kind is
`profile` or `schedule`. Export produces one line; pasted JSON may
include whitespace. Paste the complete object, without Markdown fences. JSON
input is limited to 1 MiB. Profile setups additionally accept version 2, as
described below. Other versions, mismatched kinds, malformed JSON,
and invalid configurations are rejected.

### Profiles: single-line JSON

```json
{"configuration":{"adblock_enabled":true,"fingerprint_profile":null,"image_blocking_mode":"none","image_size_limit_kb":40,"includes_cookies":false,"includes_passwords":false,"name":"Research","proxy_alias":null},"format":"rel.profile","version":1}
```

The configuration uses the profile-creation fields documented in the
[RPC guide](RPC.md). `name`, network filters, `fingerprint_profile`, and
`proxy_alias` are copied. A null fingerprint selects Native Chromium. Keep an
exported fingerprint object intact when preserving a configured identity.
`image_blocking_mode` is `none`, `all`, or `over_limit`; `image_size_limit_kb`
is an integer from 1 through 1048576. These historical field names control
images, audio, and video. Existing modes and thresholds are preserved. In the
app, **Media Blocking** offers **Allow all media**, **Block all media**, or
**Block media over a size limit**. The size threshold uses decimal kB and also
covers media fetched by page scripts. See the [RPC guide](RPC.md#media-filtering)
for streaming and byte-range behavior.

Cookies, passwords, browser storage, and referenced proxy definitions are not
included. Both `includes_cookies` and `includes_passwords` must be false.
A non-null proxy alias must already exist on the importing device; import the
proxy first or set `proxy_alias` to null. The new profile receives a new ID.

### Case studies and reusable Actions

**Settings → Actions** is the reusable library. An Action contains named prompt
steps, optional inputs, a starting URL, and setup instructions. It can have an
optional default profile and be attached to multiple existing profiles. Profiles
continue to describe browser configuration.

Copy a case study's `ACTION.json` into **Import Action**. The portable envelope
is `{"format":"rel.action","version":1,"configuration":{"setup":{...},"profile":{...}}}`.
`setup` follows the [setup schema](RPC.md#profile-setup-definitions). `profile` is
optional and follows the ordinary profile configuration schema, without `setup`,
cookies, or passwords. Imports validate definitions and never execute steps.

Choose **Use Action**, edit inputs, and select a destination:

- A new session uses the Action's chosen default profile, its included portable
  profile configuration, or REL's default profile, in that order. You can select
  another profile for this use. A missing selected profile is an error.
- An existing session keeps its current browser configuration.
- Profiles selected under **Edit Action → Attached Profiles** receive the same
  definition in future app-created sessions, using that profile's configuration.
  Attachments reference one library definition; they do not duplicate it.

**Add Action** installs fresh, disabled session steps. Review their inputs,
destinations, model, and access checklist before enabling. **Enable Actions**
enables only the batch being reviewed, including any saved schedules. Reviewing
never executes steps. Use the session's **Run Now** for a live run, which can send
messages if configured. Sessions own their execution state, edits, and history;
library edits or deletion do not change previously installed steps.

Inputs are text or finite numbers. `{{key}}` placeholders are substituted once.
Portable definitions support manual work or weekday/time schedules, multiple
prompt steps, and stop-on-error behavior. Configure repeat intervals, completion
behavior, and event triggers in the session editor. Scheduled times use the Mac's
time zone; REL must be running and the Mac awake. Checklist confirmations are
manual, not automatic login or destination verification.

**Export Action** includes steps and optional browser configuration, excluding
credentials, browser data, local attachments, session IDs, enabled state, and run
history. Proxy aliases must be configured on the receiving Mac. Existing version
2 `rel.profile` setup imports remain supported for historical packages. The
library is app-owned; CLI, MCP, and SDK session creation does not install its
attached Actions.

### Proxies: curl command

```sh
curl --proxy 'http://proxy.example.com:8080' --proxy-user 'username:example-password' 'https://example.com'
```

Import reads `--proxy` (`-x`) and optional `--proxy-user` (`-U`), including
quoted values and `--option=value` forms. The proxy must use HTTP with an
explicit port from 1 through 65535; bracket IPv6 addresses. Commands are limited
to 64 KiB. REL parses the command without executing it, expanding shell syntax,
or requesting the target URL. The populated proxy editor opens for review and
requires **Save** before creation.

Export includes the endpoint, configured username, and saved password. REL
retrieves the password through the owning app’s authorized credential action;
if retrieval fails, export shows an error. The command quotes credentials for
shell use. Bright Data geographic
and ASN targeting and Oxylabs location targeting are encoded in the username.
Session suffixes are parsed as session templates, not reused as persistent
session IDs. REL treats the documentation placeholder `[replace with password]`
as an empty password on import. A pasted real password is
placed in the editor's password field and saved through REL's secure proxy
credential storage only when you save.

A curl transfer does not include the alias, locale override, or custom TLS CA
certificate. Review those fields in the editor. Recognized Bright Data endpoints
select Bright Data trust; other endpoints start with system trust. Options such
as `-k`, request headers, and the destination URL are not imported as proxy
settings. Use the archive API below if you need to preserve the complete proxy
configuration.

### Schedules: single-line JSON

```json
{"configuration":{"completionAction":{"type":"none"},"destination":{"existingSession":{"sessionID":"session-1","sessionName":"Work"}},"hour":9,"minute":30,"name":"Morning","prompt":"Check the page and report changes.","usesTimer":true,"weekdays":[2,3,4,5,6]},"format":"rel.schedule","version":1}
```

The optional `startingURL` field preserves the Action's starting page.

`name`, `prompt`, `destination`, `completionAction`, `weekdays`, `hour`, `minute`,
and `usesTimer` are required. Weekdays are 1 (Sunday) through 7 (Saturday), with
at least one day; hours are 0–23 and minutes 0–59 in the importing device's local
time zone. `usesTimer:false` creates a webhook-triggered schedule.

The destination is one of:

- `{"existingSession":{"sessionID":"...","sessionName":"..."}}`
- `{"newSession":{"profileID":"...","profileName":"..."}}`
- `{"configuredSession":{"settings":{...}}}`, preserving the exported custom
  session settings, including filters, proxy alias, and fingerprint draft.

Completion actions are `{"type":"none"}`, `{"type":"shortcut","name":"..."}`,
or `{"type":"webhook","id":"<UUID>"}`. Destination and completion references
are local to the importing device; their referenced sessions, profiles, proxies,
webhooks, and Shortcuts are not bundled. Review and repair them in the editor.

Every imported schedule receives a fresh ID and starts **disabled**, regardless
of the source schedule's state. Run history, errors, and timestamps are omitted.
Import never runs a prompt or completion action. Enable the schedule after
reviewing its destination, prompt, completion action, and local execution time.

### Providers: single-line JSON

Models uses Fritz's provider transfer format and editor:

```json
{"configuration":{"name":"OpenAI"},"format":"fritz.provider","version":1}
```

`name` identifies the service. `modelID`, `baseURL`, and `apiKey` are optional;
OpenAI-compatible connections require a base URL. There is no provider turn-limit
setting. The shared editor validates service names and endpoints. Multiple
providers use `"format":"fritz.providers"` with an array in `configuration`.
The import menu supports **Skip** and **Overwrite** for existing services.
Keys are excluded unless **Export Including API Keys** is selected. Included
keys are readable in JSON; store and share those exports carefully.

Older `rel.provider` and `rel.providers` envelopes remain accepted by the shared
transfer reader for compatible services. Retired REL-only configuration fields
are not exported. Native weights are installed separately from provider imports.

### CLI and RPC archive transfers

CLI/RPC `.relprofile` and `.relproxy` SQLite archive transfers remain separate
from Settings text transfers. See the [CLI](CLI.md) and [RPC](RPC.md) guides for
archive operations. Archives can preserve browser data, complete proxy settings,
and passphrase-protected credentials. The new Settings JSON envelope is not an
archive or a replacement input for the archive APIs.

## AI models

Open **REL → Settings… → Models**, or the main window's **Models** button.
REL uses the same single Models page and provider editor as Fritz. Use **+** to
add a provider, double-click a row to edit it, and use the **…** menu to refresh,
import, export, or choose the default provider. There is no separate Local Models
page or Providers tab.

The table shows provider names, readiness, local/default badges, and available
models. The provider picker groups LLM and System One decision services, with
local and remote filters. **Fritz** supplies native local LLMs; **Ollaya** supplies
local decision models; **TypeSafe AI** supplies hosted Jev decisions. Decision
models cannot become the chat default.

The Fritz editor includes its model catalog, download progress and cancellation,
model status, **Start**/**Stop**, **Show in Finder**, and the **First use** or
**App start** policy. Ollama connects to an existing Ollama server. Manage its
weights in Ollama and refresh Models to discover them. Provider records and
native model management are owned by Fritz; adding providers has no REL-specific
provider limit.

In the Profile editor, choose **Default model**, with reasoning effort and speed
when supported by that model. New Sessions copy this preference for new chats.
Existing conversations keep their current model. **Use Default Model** follows
REL's current default-selection policy. A saved unavailable model requires an
explicit replacement. Profile exports preserve the preference; a provider
connection from another Mac may need to be configured again.

Provider keys stay in macOS Keychain. REL's bundled Rust Models and chat helpers
share the app's stable signing identity, so upgrades from versions before 0.1.99
retain access to existing app-created keys without asking you to approve each
provider again. Keys created solely by the 0.1.99 Beta helper, or by another app,
may still need explicit Keychain permission.

For a new Chat, a session Profile's explicit model takes precedence. Otherwise
REL uses the most recently selected available model, then the default provider's
explicitly configured model. If the default OpenAI provider has no explicit
model, REL prefers its newest available general-purpose GPT generation, using
the shortest model alias within that generation. Legacy completion models such
as `babbage-002` and `davinci-002` are excluded from automatic selection and
recommended picker rows, but remain searchable. Saved conversation selections
are preserved. Use **Chat → Reset Chat** to apply the current default to an
existing conversation.
The Chat menu contains response budgets and model-call limits. Chat displays
response text during generation; Stop remains available. Models' display names
are for presentation; requests use the actual model ID.

On the first launch after this update, REL migrates the former Models records
into Fritz's provider storage for that app variant. Names, connection identities,
endpoints, explicit models, and the default selection are preserved. Fritz copies
referenced keys in Rust and atomically saves provider records with migration
completion. A restart uses that saved completion instead of importing again.
Existing destination records and keys are preserved. Unsupported or conflicting
records produce an error and a retry action; the original metadata and Keychain
items remain available for recovery. Saved chat, Profile, and Action model
selections resolve through the migrated connection identities.

Chat starts page summaries and inventories with bounded semantic reading. Its
reading tools can inspect the current page, navigate to a source, and recall
retained text without loading the same page again. They do not expose click or
input tools. Omit a specific search phrase when asking for a general overview;
Chat uses a focused query only when it has a useful literal label or fact to find.
Loaded-page coverage and output limits remain explicit, including on dynamic feeds.

During reading and interaction tasks, Chat retains semantic read and recall
selections from up to eight source snapshots. Successful semantic interaction
observations also contribute bounded text selections from their captured content.
Complementary lookups from the same snapshot stay together, so reading stock
after an identifier does not discard the identifier. Each source can use up to
8,000 characters within a shared 16,000-character working set, including
source and coverage information. Smaller selections leave room for longer ones;
clipping and omitted selections remain explicit. The latest tool result is not
duplicated. Images, raw HTML and action references are not retained there.
Switching from reading to interaction and using controls within the same document
keeps these selected snapshots available. This helps a bounded feed inventory
retain earlier post titles and permalinks after the page removes their cards.
Chat can recall a saved observation when requested facts are missing from these
bounded selections.
A new user turn, explicit interaction navigation, a control that changes the page URL,
document replacement, stale observation error or switch to another task type
clears these excerpts. During interaction, changing the target Session also
expires selected evidence, even when the pages have the same URL. Reading
comparisons can retain multiple sources; recalling a saved snapshot does not
change the live browser target. These excerpts describe captured evidence,
not a guarantee that a page remains unchanged or that an infinite feed
has reached its end.

Chat manages excerpt sizes itself. Its model-facing reading tools accept a
source and optional literal query; character and section controls remain
available in the public SDK and RPC reader. Comparisons use already available
facts directly and recall sources when requested facts are missing. Repeating
an identical recall once restores the retained snapshot without loading a page;
further identical repetitions stop. Unknown snapshot IDs return a correction
hint without discarding unrelated evidence. Control-reference search is exposed
for interaction tasks, while reading tasks search source text through recall.

For several missing named fields, Chat can recall literal field labels together
from the same saved snapshots. Each source is fetched once and results keep the
field, matching passages and coverage together. Complete matched fields take
priority over broad excerpts and unsuccessful label guesses in the working set;
any field that cannot fit is omitted whole with explicit status. Ordinary passage
queries automatically retain a compact exact match when its selected records fit
completely, using the same saved snapshot; their search output remains unchanged.
Matching ignores case and repeated
whitespace while preserving punctuation and identifier boundaries. A matched label
does not prove that its value is complete. A missing label applies only to captured
content blocks and named contexts; alternative wording, control-only values or
uncaptured content can still contain the information.
Field batches contain up to eight labels and 32,768 output characters; ordinary
passage recall keeps its 12,000-character output bound. These are evidence-payload
bounds, not response token limits. Public reader selection preserves identifiable
table rows and list records, omitting a whole record when it cannot fit.

HTML is reserved for explicit source inspection. Automatic observation stays
semantic for nonvisual work, even when the page contains SVGs, canvas elements or
unnamed controls. A visual task, or an explicit promotion to inspect pixels, can
request a bounded screenshot when the selected model supports image tool results.
Switching to interaction makes controls available through scoped native references.

Element references belong to the observation that displayed them. A text read
provides a searchable observation handle, but Chat must find its controls before
acting. After a stale-reference error, Chat observes the visible page again.
Current-page metadata cannot repair an element reference. Action batches have a
15-second default deadline plus explicit waits, capped at 60 seconds. The deadline
is enforced by the browser operation, so timed-out input is not retried in the
background. Chat returns a final answer when its model-call limit is reached or
a browser error code fails twice, including errors marked non-retryable.

By default, each Chat response allows 64 model calls with no cumulative response
token cap. **Chat Options** can set an explicit token budget; previously saved
choices remain in effect. Select **Unlimited** to remove a saved response token
cap. Protocol requests may omit `response_token_budget` or pass zero for unlimited
response tokens. With a positive budget, REL uses the preceding model call's
reported usage to avoid starting a call that would predictably exceed it.
REL imposes no per-call output cap or cumulative conversation token budget.
Provider/model ceilings and browser action deadlines still apply. A retryable browser error
gets one recovery attempt. If the same error recurs through another tool or
argument set, REL removes browser tools for the rest of that response so the
model answers from collected evidence or explains the limitation. When an
exhaustive request exceeds a page or tool output bound, the response summarizes
the available evidence and states what was omitted.

When browser work stops early, the final answer includes a **REL stop reason**
with the factual explanation. Instructions that tell the model to stop using
tools and answer from collected evidence remain internal. A retry-limit message
identifies the recurring error code; inspect the failed tool's result in the
completed-work details for its underlying error message.

Output caps are omitted for OpenAI, OpenAI-compatible, OpenRouter, Gemini and
Ollama requests. Anthropic requires `max_tokens`, so REL uses the selected
endpoint's advertised model ceiling from `/v1/models/{model}`. An endpoint that
cannot supply a positive ceiling returns an explicit setup error. Local chat
models can use the remaining context capacity instead of a fixed output cap.
The synthetic provider-compatibility probe remains bounded.

## GPT-6 reasoning and estimated costs

The profile model picker supports **None**, **Low**, **Medium**, **High**, **XHigh**
and **Max** reasoning for `gpt-6-luna` and `gpt-6-sol`. `gpt-6-astra` and
`gpt-6.1-sol` support **Low** through **Max**. Date snapshots use their family's
settings. A restored **Minimal** setting, or **None** for a model without that
option, becomes **Low**. Selecting a model does not mark it REL-verified.

REL estimates Standard-tier GPT-6 costs from each call's reported usage. Rates
per million input/cached-input/output tokens are $0.10/$0.01/$0.50 for Luna,
$2/$0.20/$10 for Sol, $10/$1/$50 for Astra and $2/$0.10/$10 for 6.1 Sol. Cache
writes use 1.25 times the input rate. Calls above 272,000 input tokens use twice
the input/cache rate and 1.5 times the output rate. These estimates use the
[OpenAI model rates](https://developers.openai.com/api/docs/models/gpt-6-luna)
and [cache accounting](https://developers.openai.com/api/docs/guides/prompt-caching).
Provider-reported cost takes precedence. Restored logs containing only aggregate
usage cannot resolve per-call thresholds and show no GPT-6 estimate.

## Choosing a browser Profile in chat

In Project chat, name the browser Profile when asking REL to open a site. For
example: “Use Reddit profile to tell me the latest fresh albums in
/r/indieheads.” REL passes `Reddit` as the Profile selector when starting the
browser task, creating an independent Session from that template. It preserves
the requested Profile instead of substituting Default. A missing Profile is an
error; it does not fall back to Default.

A Profile selector applies to a new Session. It cannot be combined with an
existing Session ID or used to change the Profile of a Session-pinned chat.
Continue in Project chat to create a Session with another Profile.

## Streaming responses and tool activity

Chat displays answer text as the model generates it. Self-contained requests,
such as original writing or lorem ipsum, use ordinary text responses.

When a provider streams tool-call arguments, Chat shows **Preparing browser
work** before execution. The activity updates as the tool runs and finishes.
Preparation does not execute an incomplete tool call. Stopping a response cancels
its unfinished preparations.

The chat debug inspector shows preparation progress and redacted argument
previews. Incomplete JSON is shown as a received-byte count; complete arguments
use the same redaction as executed calls. Providers that deliver tool calls only
as complete objects, including the current Ollama adapter, cannot show
incremental argument progress.

## Stopping a response

Press **Stop** to cancel a response while keeping the text already shown,
followed by **Stopped by you**. REL saves the partial response with the
conversation and includes it as context for follow-up prompts.

## Chat restoration

REL saves each Session's open Chat tabs, their order and selection, conversation
messages, completed-work details, and unsent drafts in its local SQLite database.
Drafts are saved periodically while you type, including during an active response.
Quitting and reopening REL restores them. Completed question-and-answer exchanges
are restored to the AI harness before you send a follow-up. An interrupted response
is not resumed automatically; its submitted prompt remains visible in the chat.
Database upgrades use transactional migrations. Existing workspace layout and token
usage are imported once from the current runtime’s old workspace file. If restoration
fails, REL reports the error and blocks replacement writes. A save failure preserves
the current draft in memory. Validation rejections allow another save; uncertain
save outcomes and revision conflicts require a restart before saving again.

Database recovery preserves healthy conversations and drafts. Damaged messages or
chats belonging to an unrecoverable Session remain in the original recovery snapshot
instead of the active workspace. Missing tab selections are cleared without discarding
healthy chats. The recovery report identifies affected records.

Closing a Chat tab removes its saved conversation and draft. Clearing a conversation
removes its saved messages. Deleting a Session removes its saved chats.

## Reading chat history

Chat follows new messages and activity while you are near the bottom. Scroll up
to read earlier messages without being pulled back down. Choose **Jump to latest**
to return to the newest content and resume following, or scroll back near the
bottom yourself.

REL remembers the first visible message separately for each Session and global
Chat. Switching Chat tabs or reopening REL returns to that message. Chats left
near the bottom continue following the latest content.

## Tool catalog

Open **REL → Settings… → Tools** to browse built-in AI Chat tools. The **MCP**
settings page has a separate MCP catalog. Each catalog shows tool descriptions
and availability; select a tool to read and copy its full description.

Definitions come from the bundled AI host and MCP adapter. These read-only
catalogs do not change permissions. Model capabilities and browser state still
determine which operations Chat can use. The bundled `rel-ai-host tools` command
prints the AI tool catalog as JSON without a model or browser request.

## Agent instructions and current-page context

Open **REL → Settings… → Agent** to edit the system prompt used by native Chat.
REL adds these instructions after its protected browser and tool rules, and
changes apply to the next message in existing chats.

Every native Chat turn also includes the current page URL from its attached
Session. The default system prompt uses that context for requests such as
“summarize this page” or “list these links”. Page identity alone does not establish
its contents: REL answers from loaded or retained page evidence, preserving page
order when listing items. It reads linked destinations only when their contents
are needed and can search within the document without replacing the task with a
web search. Restoring the default prompt returns to this behavior. Existing
unmodified defaults upgrade automatically; customized instructions are preserved.

## Actions

For an Action installed from a setup, open its editor and choose **Review Setup**
to review the imported setup and enable its Actions.

For Actions with prompts, choose **Model** to override the Project model, or
keep **Use Project Model**. Actions with only Open URL steps need no AI model.

For models with usage costs, **Budget per run (USD)** limits spending across all
steps in one run. **Total budget (USD)** limits accumulated spending across all
runs, including manual runs and failed attempts. Leave either field blank for
unlimited spending. Local Ollama models do not show monetary budget controls.
Spending survives edits and app restarts; copying an Action to a new session
starts independent spending history.

REL checks reported provider costs, or its available token-cost estimate, as
usage arrives. Reaching either limit stops the current run and skips remaining
steps, even with **On Error → Ignore**. An in-flight model request can exceed
the budget before its usage arrives, so these are not provider billing caps.
Budgeted runs also stop when REL cannot determine or save their cost. Increase
an exhausted total budget to allow more runs.

Use the sidebar's **Actions** section to edit, run, or delete saved work.
Project Actions normally run in Default. Built-in events run in their own
Sessions. Session-installed work also remains available in
the session's Actions panel. **Settings → Actions** manages reusable definitions and their profile
attachments. See [reusable Actions](#case-studies-and-reusable-actions) for imports
and destination selection.

Schedules, incoming webhooks, and built-in browser events execute the same saved
app Action. Editing it updates the work performed by its triggers. REL runs
at most one execution per Action at a time, including manual runs.
Editing an Action preserves its ID and webhook routing.

### Editing an Action

Use **New → Add Action** to create an Action. Set its **Name** and **Enabled**
state. **When** defaults to **Manual**. Choose **Schedule**, **Repeat every**,
or **Event** for automatic runs. Disabling an Action pauses automatic triggers.
You can still run it manually.

Choose **Add Step → Open URL** to open an HTTP or HTTPS page anywhere in the
sequence. Enter the full address without credentials. Choose **Add Step → Prompt**
to give REL instructions. Use the arrows to reorder steps. For example, open an
orders page, ask REL to summarize outstanding orders, then open the shipping
page. Each step starts where the previous step finished. Navigation failures
follow the **On Error** setting.

Under **When finished**, select **Shortcut**, **Webhook**, native **WhatsApp**, or
any combination. Selected destinations receive the final step's response.
If the last step opens a URL, they receive confirmation with the address.
Delivery failures remain visible and mark the run as failed. Cancellation stops
remaining delivery.

**Advanced** starts collapsed. **On Error → Stop** skips remaining steps after a
failure. **Ignore** continues with later steps while retaining the failed status.
Cancellation and spending-budget limits still stop the run.

### Built-in events

Choose **When → Event**, then enable **Page Changed**, **Notification Received**,
or both. For each event, select a **Profile** and enter a **Page URL**. Saving
an enabled Action creates a dedicated Session for each event in the Project.
REL opens the page before it starts listening. You can sign in or grant website
permissions in that Session.

- **Page Changed** runs when the Session's URL changes, including navigation
  within the same document. Edits to page content alone do not trigger it.
- **Notification Received** runs when the Session displays an allowed website
  notification. Sharing notifications with the agent is optional.

Right-click the Action in the sidebar or the Session’s Actions panel and
choose **Disable Event** to pause its triggers. The row dims. You can still
edit it or choose **Run Now**. Choose **Enable Event** to resume watching.
If both events are selected, the command applies to both.

Each event runs all steps in the Session it created, even when another tab is
selected. REL reuses that Session after a restart or when you disable and
re-enable the Action. Changing the page URL opens the new address in the same
Session. Changing the Profile creates a new Session. If you close an event's
Session, save the enabled Action again to create a replacement.

Events pass the source session and URL or notification details as untrusted
data after the saved prompt. Event content cannot select the Action or its
completion destination. Events for other sessions are ignored. Events received
while the Action is running are skipped, and automatic events are limited to
one run per Action every 30 seconds to bound cascades. These events are live
and are not replayed after restarting REL.

## Scheduled prompts

Choose **When → Schedule**. Under **Days**, select one or more weekdays, then
set **Time** in the Mac's local time zone. For a fixed interval, choose
**When → Repeat every**.
The repeat interval defaults to **30 minutes**. Enter any whole number from
1 to 10,080 minutes (one week). The Actions table shows the interval, and editing
an Action restores its saved repeat setting. REL Free supports one scheduled
Action; REL Pro supports multiple scheduled Actions.

Choose **Ends** to control how long the Action repeats:

- **Never** keeps repeating until you disable the Action.
- **After runs** stops after the specified number of scheduled attempts, from
  1 to 10,000. Failed attempts count; missed runs and manual **Run Now** executions
  do not. The count is saved before each attempt and survives restarts.
- **On date and time** prevents new scheduled runs at or after the chosen time.
  An Action already running can finish. For today only, choose tomorrow at
  midnight in the Mac's local time zone.

REL must be running when an Action is due. A new repeat setting first runs after
one full interval. Restarting REL, editing the prompt, or using **Run Now** does
not reset its cadence or run count. Changing the interval or end condition starts
a fresh cadence and count. Disabling and re-enabling preserves both.
Missed occurrences are skipped when REL starts again, and runs never overlap.
A run that lasts longer than its interval resumes at the next future occurrence
after it finishes. The table shows **Repeat ended** when its end condition is met;
manual **Run Now** remains available even when the Action is disabled.

Use **Run Now** to execute the Action immediately, including a disabled Action,
without enabling its schedule. Disable the Action to pause
its timer. Weekday schedules follow the Mac's current time zone; repeat intervals
measure elapsed minutes. Results and failures remain visible in the Action's
status.

## Notifications

Open **REL → Settings… → Notifications** in the Browser section to control
**Send notifications to the agent** and inspect recent shared website notifications.
Sharing is off by default. Websites must first receive permission to send
notifications. Sharing adds untrusted website data to the feed. To start a turn automatically,
configure a [Notification Received event](#built-in-events) in the Action editor.

The page refreshes automatically and shows up to 256 shared notifications, newest
first, with each notification's origin, title, body, session ID, and display time.
The Recent section appears only when shared notifications are available.
Turning sharing off stops new entries; existing entries remain until the local
agent restarts. The queue is not a permanent notification archive. Debug runtimes
with website notifications disabled show that status on the page.

## WhatsApp linked device

In Settings > WhatsApp, connect by scanning the pairing QR code from WhatsApp's
Linked Devices screen on your phone. New pairings advertise the app name: `REL`
for the released app, or `RELDebug` followed by the open PR number (for example
`RELDebug469`) for a Debug build. Debug bundles also use that name in Dock and
Finder. If an existing connection shows an older name such as `Other device`, remove the saved
connection and pair again after updating REL to register the new name.

Choose a notification group from the dropdown; changes save automatically.
The refresh icon beside the dropdown reloads the available groups. If saving
fails, REL restores the previous selection and displays the error.

Turn off **Enabled** to pause WhatsApp without removing the linked account or
selected group. The preference survives restarting REL. Turn it on to resume
without another QR scan. **Remove Connection** deletes the saved account,
group, and enabled preference from this Mac.

In an Action editor, select **When finished > WhatsApp** to send its final
response to the saved group. This also applies to scheduled and event-triggered
runs. Multi-step Actions send once, after the final step. You can select
WhatsApp alongside Shortcut and Webhook. Saving a group alone does not enable
sending for any Action.

WhatsApp must be enabled with a saved account and group. REL waits briefly for
a saved account to reconnect after startup. Disabled, missing, disconnected,
and failed deliveries are reported as Action errors. Keep the final response
within 4,096 characters; blank or longer responses fail without being sent.
REL does not split, truncate, or automatically resend messages. After a sending
timeout, check the group before retrying because delivery may have occurred.
Disabling WhatsApp does not recall a message already being sent.

### Quiet WhatsApp Action results

In builds with native WhatsApp completion, select **When finished → WhatsApp**
to send the final response to the group saved in Settings. For monitors, instruct
the model to start its final response with `NO_ALERT` when there is nothing new
to report. After trimming whitespace, a leading `NO_ALERT` suppresses WhatsApp
delivery, including an explanatory no-match response. Other selected completion
destinations still receive the result. This is an explicit response convention,
not a classifier: ordinary responses containing the words later are delivered.

This suppression does not deduplicate listings or guarantee model accuracy.
Keep automatic alerts disabled until matching and duplicate handling are verified.

## Webhooks

Open **REL → Settings… → Webhooks** to add a JSON webhook, Discord integration,
or WhatsApp Cloud API integration. A configuration can send messages, receive
events, or do both. Its URL and credentials are stored in the current REL app
variant's Keychain, separately from browser sessions. Settings can send an
explicit test message and delete a destination.

To deliver an Action's final response, edit it in **Actions** and choose
**When finished → Webhook**, then select a destination. A completion action
can also select a macOS Shortcut or native WhatsApp. Keep Discord results within
2,000 characters and WhatsApp text
results within 4,096 characters. Delivery errors mark the prompt run as failed;
REL does not automatically resend messages.

To execute an Action from an incoming event, create the Action first, then
select it under **Run an Action on incoming events** when adding the webhook.
No schedule is required. Keep the Action enabled. Incoming data is appended
as untrusted JSON; write the Action prompt to describe which fields to process.
REL runs one event at a time per Action and keeps events queued while the
Action is busy, disabled, or missing.

**Copy Local Callback** copies the loopback receive URL. External services need
a public HTTPS relay forwarding only that path. The [RPC webhook guide](RPC.md#webhooks)
documents signing, provider setup, callback responses, inbox limits, and direct
HTTP calls. The inbox holds up to 64 events and resets when REL quits; use a
separate durable relay if events must survive app restarts.

For Discord sending, paste the channel webhook URL. Incoming Discord Webhook
Events require the application's public key and event subscriptions in the
Developer Portal. These subscriptions are distinct from ordinary channel
messages delivered through the Discord Gateway. See the official
[Discord webhook reference](https://docs.discord.com/developers/resources/webhook)
and [Webhook Events setup](https://docs.discord.com/developers/events/webhook-events).

For WhatsApp sending, supply your versioned Graph API messages endpoint, access
token, and recipient. Incoming events require the Meta app secret and a
verification token; REL handles callback verification and ignores delivery
status receipts. Text messages require an open customer service window. For
messages outside that window, callers can send an approved template using the
RPC `payload` option. See Meta's
[WhatsApp Cloud API reference](https://www.postman.com/meta/whatsapp-business-platform/documentation/wlk6lh4/whatsapp-cloud-api).

## Browser configuration changes

A Session copies its Profile’s proxy and browser identity at creation. Change
them later in the bottom panel’s **Proxy** and **Browser Identity** tabs. These
edits preserve Session IDs, navigation, cookies, logins, and site data. An explicit
shared group uses one configuration for all its members. Configuration updates
preserve the selected Project and Session.

REL automatically reloads open pages when a change requires a new browser
context. It waits for active browser requests to finish and keeps network pause
in effect for paused Sessions. Identity diagnostics and the copyable User-Agent
are in **Browser Identity**. Its confirmed reset controls can restore Profile
values and clear a saved Session User-Agent override.

Editing a saved Profile changes the template for future Sessions. Use explicit
Profile configuration reapply to copy all its settings to an existing Session,
or the undo control to reset one setting after confirmation.

A saved proxy cannot be edited or deleted while a group uses it. Create a new
proxy for different routing, credentials, provider targeting, or certificate
trust settings. Deleting a proxy never switches an existing group to direct
networking. After deleting all groups that use a proxy, you can edit or delete it.

## Proxy certificate trust

In **Settings → Proxies**, create or edit a proxy and choose **HTTPS Certificates → Trust**:

- **System trust** uses Chromium's ordinary certificate verification and macOS trust. Existing proxies retain this setting.
- **Bright Data certificate** adds REL's bundled Bright Data root CA for `brd.superproxy.io:44445`. Creating a proxy with the Bright Data type preselects this option; an existing proxy requires an explicit change.
- **Custom certificate** imports a PEM bundle or DER CRT file. REL saves the certificate contents with the proxy, so the original file is no longer needed. PEM bundles may contain 1–16 CA certificates, up to 64 KiB; private keys and website leaf certificates are rejected.

Additional CAs are trusted only in REL sessions using that proxy. They permit the proxy provider to inspect those sessions' HTTPS traffic. Hostnames, expiry dates, and certificate chains remain checked for pages and subresources. REL never installs these roots in Keychain or disables TLS verification. Certificate settings cannot be changed while a group uses that proxy. Create a new proxy and group to use different trust settings.

CLI/RPC proxy and profile archives preserve certificate settings. Settings curl transfers omit custom certificates. The import sheet identifies transfers that add a trusted proxy CA. Older transfer versions import with system trust.

## Remote access

**Settings → Remote Access** serves a small HTTPS dashboard for another computer.
It supports viewing and creating Sessions, deleting Sessions, navigation,
screenshots, creating Profiles, renaming custom Profiles, and adding prompt
Actions to custom Profiles. Profile Actions are saved as setup templates; adding
one does not run a prompt immediately. There is no live browser video or remote
macOS desktop.

1. Keep REL running on the Mac and arrange connectivity through your private
   network or VPN.
2. Obtain a PEM certificate chain and matching private key for a hostname your
   other computer can reach. The other computer must trust the certificate.
   Store the private key in a file readable only by your macOS account.
3. In **Settings → Remote Access**, enter the listener IP and port, such as
   `192.168.1.20:17443`, and the matching HTTPS origin, such as
   `https://rel.example:17443`. Use the certificate's hostname. Do not include a
   trailing slash or path. Enter the certificate and key file paths.
4. Click **Enable Remote Access**, then **Generate Pairing Code**.
5. Open that HTTPS address on the other computer. Enter a device name and the
   pairing code. Codes are single-use and expire after five minutes.

The default listener address is loopback-only. Select your private-network or
VPN address to allow another computer to connect. REL does not open firewall
ports, configure DNS, or obtain certificates. The existing local HTTP API stays
on loopback and must not be exposed directly.

Each paired browser has owner-level access to the dashboard's supported
operations for seven days. Use **Revoke** beside a browser in native Settings to
block new requests, or **Disable Remote Access** to revoke all browsers and stop
listening. Work already submitted may finish. Signing out revokes that browser.
Remote access is off again after REL restarts.

The **Activity** tab retains submitted jobs and results while remote access is
running, including when the browser disconnects. Select **View result** to load a
job's output or screenshot. An interrupted submission can be retried with its
original action key without running it twice. History is scoped to the paired
browser and limited to 64 jobs, with four jobs running at once. At capacity, wait
for work to finish, disable and re-enable remote access, and pair again.
Restarting remote access clears job history and pairings; do not resubmit
uncertain work without checking its effects on the Mac first.

Screenshots are limited to 4 MiB. Session deletion removes that Session's data
and asks for confirmation. Credentials and app-only password reveal operations
are not available through this dashboard.

## Jev browser decisions and page questions

Chat uses the Fritz harness with REL’s configured LLM, instructions, response
limits, and browser tools. The assistant composes field text, reads pages, and
checks results. An optional configured Jev decision model can execute bounded
browser work through [delegation](#delegating-browser-work-to-jev).

Direct `rel-harness chat/run --provider jev` is no longer supported. Select an
LLM provider for chat and scheduled actions. Jev pairing and `REL_JEV_TEXT_*`
helper configuration have been removed. Saved Jev conversations require an LLM
selection before another message can be sent; no companion is selected implicitly.

### Installed local chat models

Choose a local chat model in Chat, the project editor, or the action editor.
The picker includes Fritz’s downloadable models and imported local chat models,
even before you configure a provider. Select **Download** to install missing
weights or **Use Model** to set up an installed model. Closing setup before
saving keeps your previous selection.

Open **Models** to filter the local catalog by memory and size, manage
downloads, or edit an existing connection. Decision models have their own
catalog for Ollaya.

Fritz owns native inference, installation, and the local service. REL retains
its browser tools, response budgets, and conversation history. REL supplies its
existing `Data/rel-data.sqlite3` database and variant-specific Keychain reference
to Fritz. Provider records share that database; no Fritz default storage or
credential namespace is used. Native model files use the flat `~/Models/`
directory, shared across REL variants. The first actual download creates the
root directory if it is missing. Opening Models, checking inventory, and app
startup do not create it. Model weights are not bundled with the app.

The provider-record migration retains the previous local model selection.
Existing weight files remain untouched. The shared editor reports whether the
selected model is installed in Fritz's flat cache layout; install missing weights
there before using that model.

Use `rel-harness chat/run --connection ID` to select a stored provider, with
`REL_AGENT_PORT`, `REL_MODELS_DIRECTORY`, and `REL_MODELS_KEYCHAIN_SERVICE` matching
the owning app variant. The Debug runtime wrapper supplies those references.
Connection metadata is read through `GET /v1/model-providers`; credentials stay in
Rust and Keychain.
The former `--config` TOML provider registry is retired.

## Control REL through WhatsApp

In **Settings → WhatsApp**, enable the integration, connect your account by
scanning the QR code from WhatsApp's **Linked Devices**, and choose a group.
Turn on **Remote control** to accept commands. This uses REL's native linked-device
connection; no public webhook or inbound network port is required. The client is
unofficial and WhatsApp protocol changes can interrupt it.

Send commands from the **same WhatsApp account you linked**, using your phone or
another linked device, into the selected group. Every command starts with `/rel`.
Other group members cannot control REL, but everyone in that group can read its
replies. Choose a private group for sensitive tasks.

| Message | Result |
| --- | --- |
| `/rel help` | Show available commands |
| `/rel ask Find the delivery date for my order` | Chat with REL's AI and use its browser tools |
| `/rel status` | Report session and running Action counts |
| `/rel sessions` | List browser session names and IDs |
| `/rel new-session` | Create a session using REL's defaults |
| `/rel open SESSION_ID https://example.com` | Navigate an existing session |
| `/rel close-session SESSION_ID` | Close that session |
| `/rel actions` | List saved Actions and their UUIDs |
| `/rel run ACTION_UUID` | Run an Action once and reply with its final result |
| `/rel new` | Reset the remote AI conversation |
| `/rel cancel` | Cancel current remote work and clear queued commands |

You can put a natural-language request directly after `/rel`; `ask` lets you
start a request with a reserved command word. AI requests use your configured
default model and its normal credentials and tools. The remote conversation is
separate from desktop chats and is kept in memory until reset, cancelled,
disabled, or REL restarts. Explicit session commands require the IDs from
`/rel sessions`; REL does not assume the selected desktop tab is your target.

Action runs use existing budget checks, multi-step behavior, and run history.
An explicit run can execute a disabled Action without enabling its schedule.
Configured Shortcut and webhook completion handlers still run. The remote
reply replaces the Action's optional WhatsApp notification for that run.

Keep REL running and your Mac awake and connected. Normal commands execute one
at a time; `cancel` interrupts the queue. Commands older than five minutes, from
before remote startup or its last access change, duplicate messages, non-text
messages, and commands from other senders or groups are ignored. Up to 16 commands
can wait; excess commands are discarded with a Settings status message. Messages
must fit within 4,096 Unicode scalar values. Long responses are shortened with
an explicit notice. Delivery failures appear in WhatsApp Settings.

Disabling the integration or Remote control, changing the selected group, or
removing the account invalidates queued commands and replies. The desktop
checks for cancellation every two seconds; already completed browser or external
actions cannot be undone, and an in-flight reply cannot be recalled. Commands are consumed before execution and are never
automatically retried after a crash or uncertain reply delivery. Check the
result before submitting a command again.

## Browser Use tests

With the Debug menu enabled, choose **Debug → Browser Use Tests → Run Scripted
Smoke Tests…** in either Release or Debug builds. REL opens a new test tab and
runs scripted browser checks using bundled fixtures. Python 3 must be available
on the app's PATH; no source checkout is required. These checks do not call AI
models or measure model accuracy.

The runner uses the calling app's bundled CLI and verifies its agent build
identity before each trial. Choose **Show Test Report** to view progress and
results, or **Cancel Current Test** to stop. The test tab remains open for
inspection, and the report links to the full trace in a temporary directory.


### Delegating browser work to Jev

Use a normal chat model for the conversation and add a Jev provider in REL
Settings with its TypeSafe API key. Restart the conversation's harness after
changing providers. The assistant can then call `rel_delegate_browser` after
observing a page. With several Jev providers, it must name the intended profile.

The assistant supplies a bounded goal and exact text values with field meanings,
so instructions do not need quoted strings. Jev selects operations and observed
controls; REL performs native input in the observed session. Planning, text
composition, page reading, visual reasoning, and final verification remain with
the main assistant. Missing values, unsupported controls, uncertain outcomes, and
completion proposals hand control back with completed-action history and evidence.
The assistant can resume the remaining goal without restarting the workflow.

Optional `finish_when` predicates check observable results independently. A
`verified` result means those predicates passed, not that arbitrary requirements
were proved. A Jev `done` proposal always requires host verification. Delegation
has no separate step, token or elapsed-time budget and no decision-request
timeout. The `max_steps` argument is removed. Calls share the host's model-call
limit and any explicitly selected response token budget, reserving one model
call for host verification. Native operations retain their normal deadlines,
and observation bounds and repeated-action checks still apply.

Jev connections and keys use Fritz's provider store and Keychain namespace.
The Rust browser harness resolves the selected decision connection and reads its
credential without exposing keys to the UI or model context. A missing key or
denied Keychain access produces an explicit error. Restart the conversation's
harness after changing decision providers.
Jev cannot be used as a Chat provider and requires no paired LLM.

### Local decision models

For local judgments, add **Ollaya** in Models → Providers and explicitly download
an experimental decision model such as **Kev 4B**. Select an LLM for the
conversation. A configured Ollaya connection is available through the same
`rel_delegate_browser` tool; with multiple decision connections, the assistant
must name its intended profile. Local inference requires no API key and never
downloads weights automatically.

REL uses Fritz's shared typed decision runtime with REL-owned model locations.
The model selects among observed controls and supplied exact values. Chat keeps
planning, reading, composition and verification. Local decision input does not
clean or rewrite the conversation. Context limits produce explicit errors;
missing evidence is not silently removed, and another provider is not substituted.
The local decision child has a 120-second terminal deadline and cancels when its
owning request closes. Single-option choices are resolved in code.
Local decision tokens remain in usage and response-budget accounting, but are
excluded from the chat model's hosted-price estimate.

Experimental availability does not establish workflow accuracy. Qualify each
model's choices, uncertainty and latency for the intended task; a completion
proposal still requires independent verification. The local typed interface
validates every returned answer, while existing Jev delegation validates the
selected branch. Uncertainty in unused branches does not itself stop delegation.


Semantic browser observations report current native form values, including empty
fields and checked/unchecked state after input. If current form state cannot be
read, observation fails explicitly rather than substituting initial HTML attributes.

Semantic scroll offsets and document dimensions use CSS pixels, including on
Retina displays. Native input continues to use observation-scoped references.

## HTTP rules

In the Profile editor, add an **HTTP Rule**, choose its status code and repeat
allowance, and use **Notify**. Matching response counters can trigger a
notification; they do not clear site data, rotate proxies or replace Sessions.
Zero repeats triggers on the first match; N repeats on match N + 1. Profile edits
apply to future Sessions; explicitly reapply configuration to update existing
Sessions. Use [browser diagnostics](BROWSER_DIAGNOSTICS.md) to investigate a
failure before deciding whether recovery is needed.

### Webshare proxy products

The proxy editor offers Webshare Proxy Server, Static Residential, and Rotating
Residential presets. Proxy Server passes the supplied username/password unchanged
and has no country or session parameters. Its gateway rotates exits automatically;
direct IP endpoints are also supported. The other two products use base credentials,
optional country targeting, and Session-scoped sticky bindings. Grouped Sessions
share their routing. See [Proxies](PROXIES.md).

To import a Webshare export, open **Proxies → Import Proxy → Choose File…**.
Choose a Direct Connection text or JSON list and click **Import**. REL adds each
endpoint separately with new aliases; credentials remain unchanged. Invalid
lists do not partially import. See [Proxies](PROXIES.md) for supported formats
and limits.
