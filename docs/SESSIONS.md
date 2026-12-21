# Projects, Profiles and Sessions

A Project owns its Session membership, chat, actions, model preference and tab
order. Public session creation requires `project_id`. Current-page calls require
a Project or Session selector; the frontmost native window does not supply API
scope. Browser-state owners are private and cannot span Projects.

A Profile is a reusable configuration template. Every new `Session<number>` owns
independent browser state by default, even when created from the same Profile.
Shared state requires an explicit group choice at creation. Only explicitly
grouped Sessions share cookies, site data, configuration, browser identity and
routing. A Profile name or matching display name does not establish membership.

Use `POST /v1/sessions` with `project_id` and an optional Profile selection to
create an independent Session. To start an explicit shared set, supply `group_id:"new"`. To join one, supply
`project_id` and an existing `group_id` in that same Project. Public browser management uses
Session IDs. There are no public group resource or reset APIs.

`GET /v1/sessions` lists sessions; `GET /v1/sessions/{id}` reads one. Resources
include Project ownership and configuration metadata. `group_id` is present only
for explicitly shared state; an independent Session need not have one. Treat all
IDs as opaque and use the complete Session ID for browser operations. A missing
Session returns a structured error instead of selecting another tab.

`PATCH /v1/sessions/{id}` accepts `proxy_alias` as a saved alias or `null`
for a direct connection. This changes the targeted Session’s copied configuration
without editing its source Profile. Explicitly grouped Sessions share the route;
independent Sessions remain unchanged. Session IDs and browser data are preserved.
A loaded browser uses REL’s pending-configuration Reload flow. See
[assigning a proxy](PROXIES.md#assign-a-proxy-to-a-session) for the bottom-panel UI.

Profile edits apply to future Sessions. Explicit configuration reapply uses
`POST /v1/sessions/{id}/reapply` with an optional `profile_id` and
`include_shared_sessions` when applying to an explicit shared set. It preserves
Session IDs, navigation and browser data. It does not reset cookies or reseed
Profile data. Native close actions archive Sessions and hide an owner when its
last active Session is archived. Restore the same Session IDs and retained browser
data in **Settings → Archived Sessions**. Archives expire after seven days or
sooner when retained data exceeds 1 GB; the oldest are deleted first. See
[archiving and cleanup](APP.md#keeping-archiving-and-deleting-sessions).
Archived IDs are absent from active Session listings and browser operations;
restore them in Settings before using them again.
`DELETE /v1/sessions/{id}` remains permanent and removes its private owner after
the final registered Session is deleted, without creating a replacement tab.
Deleting an active member preserves data still used by archived siblings.

Browser fingerprint controls are scoped to that Session's state owner. Selecting
the `graphics` override without `device_surfaces` preserves native device memory
and storage-quota reporting in workers while applying the graphics policy.

The [browser modes](APP.md#browser-identity) include **Chromium (Baseline)**,
**Balanced** and **Private**. Chromium uses unmodified fingerprint settings
on the separate Native engine build. Balanced is the default on the patched
engine and aims to limit tampering warnings while protecting privacy.
It protects device details and uses session-wide canvas text metrics and glyph
coverage. Fonts, path fills and WebGL sample positions keep their usual behavior.
The debug renderer extension can report the curated adapter model. Private adds
site-specific rendering and limits more browser information.
All three keep independent Sessions separate. Switching between Balanced and Private preserves existing
cookies and site data. Chromium requires a restart and uses separate storage.

Balanced, Private, Chrome and Custom use CPU rendering for 2D canvas so repeated reads and
PNG exports use the same rounding for translucent pixels. This engine setting
also applies when graphics overrides are off. Drawing-intensive pages may run
more slowly. Native keeps Chromium’s default acceleration policy. This setting
does not disable WebGL or GPU compositing.

With Private protection and graphics selected, `canvas_noise_mode: "deterministic"` links three
protections. Private enables all three. Chrome uses Balanced with Chrome branding.

- Text drawing and horizontal measurements use the same scale, within three
  parts per million of the original width.
- Eligible solid text and path fills vary antialias coverage during painting by
  at most one eight-bit alpha step. Fully covered areas preserve the requested
  opacity. Gradient, stroke, effect, printing and wide-gamut coverage stay native.
  The extra layers can add rendering cost.
- A subset of decorative local font families is hidden from CSS and canvas
  lookup. Pages requesting them may render in a fallback font. Generic families
  and downloaded web fonts remain available.

These choices are stable for a Session and top-level origin. Dedicated workers
share the document’s choices. Workers without a top frame use their own origin.
Use `canvas_noise_mode: "native"` to disable all three protections while
keeping the selected WebGL and WebGPU policy.

Curated WebGL profiles standardize identity and capabilities. On supported
Metal devices, Private protection varies where four antialiasing samples fall within each
pixel of the default WebGL drawing buffer. The pattern is stable for a Session
and top-level origin. It can change the appearance of edges. Sample counts,
application-created framebuffers and contexts with antialiasing disabled stay
unchanged. Some Sessions can share a pattern or render identical images.

Private and Custom using Private protection with the curated Apple adapter report `Apple Inc.`
and `Apple GPU` through the optional `WEBGL_debug_renderer_info` extension.
The `apple-m2` profile name stays in your configuration. Sites see the GPU
family when the extension is supported. Other curated adapters withhold
this extension. This applies to WebGL 1 and 2 in pages and workers.
Sites that rely on a specific GPU model may use default settings. Choosing
native graphics in Custom can reveal your actual GPU model.

REL preserves clear pixels and caller-supplied ImageData. Canvas and WebGL
pixel reads and PNG exports reflect actual rendered values.

Configured screen dimensions describe the display, while outer window dimensions
retain Chromium's actual host-window geometry. Neither control resizes the page
viewport.
To apply canvas noise while keeping WebGL and WebGPU native, select `graphics`,
set `graphics_profile: "native"`, and use `canvas_noise_mode: "deterministic"`.
The native graphics profile leaves WebGL identity, extensions, and readbacks
unchanged, including PNG exports from WebGL-rendered canvases, and preserves
native WebGPU adapter exposure. This configuration is valid on every
supported platform. `canvas_noise_mode: "native"` with this profile leaves both
canvas and WebGL native.

The `hardware_concurrency` override reports the same selected CPU thread count
in windows, frames, dedicated workers, nested workers, shared workers, and service
workers. It operates independently of graphics and device surfaces. Selected
User-Agent client-hint metadata also follows the Session into worker identity
and request preferences. With Private protection and `device_surfaces` enabled, pages, workers and HTTP
requests expose only brands with major versions, platform and mobile status in UA
client hints, even if a site requests full versions or architecture.

With `audio` selected, `audio_noise_mode: "deterministic"` standardizes omitted
real-time AudioContext sample rates to 48 kHz. The UI calls this **Standardized
(48 kHz)**. Balanced allows embedded offline audio on load.
With Private protection, in frames cross-origin to the top page,
`OfflineAudioContext.startRendering()` rejects with `NotAllowedError` until the
frame has user activation. The frame can retry the same graph after interaction.
Top-level and same-origin documents can render offline audio immediately.
Explicit rates, oscillator signals, buffers, silence and analyser reads stay native.
After interaction a site can still measure the native signal.
`audio_noise_mode: "native"` keeps device-preferred default rates and permits
offline rendering without interaction.
Audio operates independently of graphics and device surfaces.

These settings do not guarantee that a fingerprinting service assigns a new
visitor identity: other device signals can remain equal across independent
Sessions and proxy exits.

CLI, SDK and MCP adapters must be able to express the required scope. Inspect
the installed adapter's schema and use an explicit existing `session_id` when
appropriate. Do not send legacy group labels, infer membership from Profile
names or rely on obsolete reset helpers. If an adapter cannot express a required
Project/group selection, report that capability gap or use the supported
[RPC](RPC.md) request; do not invent compatibility behavior.

For a running or failed browser operation, use [browser diagnostics](BROWSER_DIAGNOSTICS.md)
before discarding its Session. Unknown cookie seed history, exit identity or
response provenance remains unknown; template reuse is not evidence of continuity.
