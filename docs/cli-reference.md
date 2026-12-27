# CLI reference

Complete reference for the `anyhop` command-line interface — the primary, complete
surface for managing providers, channels, and the local runtime.

From a checkout, prefix everything with `uv run` (e.g. `uv run anyhop status`). A
native installation (one-command bootstrap, Homebrew, uv, pipx, or managed pip)
exposes `anyhop` directly; see the README's Quick Start or
[Getting started](getting-started.md). The examples below omit the checkout prefix.

## Contents

- [CLI reference](#cli-reference)
  - [Contents](#contents)
  - [Conventions](#conventions)
  - [Concepts](#concepts)
  - [`anyhop providers`](#anyhop-providers)
    - [`anyhop providers add PROVIDER`](#anyhop-providers-add-provider)
    - [`anyhop providers ls [--json]`](#anyhop-providers-ls---json)
    - [`anyhop providers rm PROVIDER... [--all] [--dry-run] [-y|--yes]`](#anyhop-providers-rm-provider---all---dry-run--y--yes)
  - [`anyhop channels`](#anyhop-channels)
    - [`anyhop channels add PROVIDER …`](#anyhop-channels-add-provider-)
    - [`anyhop channels ls [--json|--ids|--refs]`](#anyhop-channels-ls---json--ids--refs)
    - [`anyhop channels setlabel CHANNEL [label]`](#anyhop-channels-setlabel-channel-label)
    - [`anyhop channels setserver CHANNEL SERVER|auto`](#anyhop-channels-setserver-channel-serverauto)
    - [`anyhop channels rm CHANNEL...`](#anyhop-channels-rm-channel)
    - [`anyhop channels enable/disable CHANNEL...`](#anyhop-channels-enabledisable-channel)
  - [`anyhop routes`](#anyhop-routes)
    - [`anyhop routes ruleset create NAME --via TARGET --MATCHER...`](#anyhop-routes-ruleset-create-name---via-target---matcher)
    - [`anyhop routes ruleset add RULESET --MATCHER...`](#anyhop-routes-ruleset-add-ruleset---matcher)
    - [`anyhop routes ruleset rm RULESET [--dry-run]`](#anyhop-routes-ruleset-rm-ruleset---dry-run)
    - [`anyhop routes ruleset rename RULESET NAME` / `retarget RULESET TARGET`](#anyhop-routes-ruleset-rename-ruleset-name--retarget-ruleset-target)
    - [`anyhop routes ruleset update RULESET NAME --via TARGET --MATCHER...`](#anyhop-routes-ruleset-update-ruleset-name---via-target---matcher)
    - [`anyhop routes ls [--channel REF] [--flat] [--json]`](#anyhop-routes-ls---channel-ref---flat---json)
    - [`anyhop routes rm ID...`](#anyhop-routes-rm-id)
    - [`anyhop routes mv ID... RULESET`](#anyhop-routes-mv-id-ruleset)
    - [`anyhop routes reorder RULESET-ID... [--flat] [--json]`](#anyhop-routes-reorder-ruleset-id---flat---json)
    - [`anyhop routes killswitch [on|off]`](#anyhop-routes-killswitch-onoff)
    - [`anyhop routes lan [on|off]`](#anyhop-routes-lan-onoff)
    - [`anyhop routes geo [ls|refresh|source]`](#anyhop-routes-geo-lsrefreshsource)
    - [`anyhop routes trace DESTINATION [--json]`](#anyhop-routes-trace-destination---json)
  - [`anyhop locations`](#anyhop-locations)
  - [`anyhop servers`](#anyhop-servers)
  - [`anyhop status`](#anyhop-status)
  - [`anyhop start` / `stop` / `restart`](#anyhop-start--stop--restart)
  - [`anyhop upgrade [--check] [--prerelease]`](#anyhop-upgrade---check---prerelease)
  - [`anyhop run`](#anyhop-run)
  - [`anyhop health [--json]`](#anyhop-health---json)
  - [`anyhop tun [on|off|confirm]`](#anyhop-tun-onoffconfirm)
  - [`anyhop test`](#anyhop-test)
  - [`anyhop export [--out FILE]`](#anyhop-export---out-file)
  - [`anyhop backup [on|off|now]`](#anyhop-backup-onoffnow)
  - [`anyhop import FILE [--replace] [--yes]`](#anyhop-import-file---replace---yes)
  - [`anyhop sync FILE`](#anyhop-sync-file)
  - [`anyhop gateway init`](#anyhop-gateway-init)
  - [`anyhop validate FILE`](#anyhop-validate-file)
  - [`anyhop logs`](#anyhop-logs)
  - [`anyhop ui`](#anyhop-ui)
  - [`anyhop daemon`](#anyhop-daemon)
    - [`anyhop daemon install [--linger]`](#anyhop-daemon-install---linger)
    - [`anyhop daemon uninstall`](#anyhop-daemon-uninstall)
    - [`anyhop daemon status [--json]`](#anyhop-daemon-status---json)
  - [`anyhop helper`](#anyhop-helper)
  - [`anyhop version`](#anyhop-version)
  - [Output conventions](#output-conventions)
  - [Exit codes](#exit-codes)
  - [Environment variables](#environment-variables)
  - [Files](#files)
  - [Recovery](#recovery)
    - [Upgrade checklist](#upgrade-checklist)

## Conventions

- **Help** — run `anyhop`, `anyhop <group>`, or any command with `-h/--help` to see usage.
  A group or command invoked with no action prints its help instead of erroring.
- **`--json`** — read commands (`providers ls`, `channels ls`, `routes ls`,
  `routes trace`, `routes reorder`, `routes geo`, `locations`, `servers`, `status`,
  `test`, `health`, `backup`, `daemon status`, `helper status`,
  `upgrade --check`) accept `--json` for a stable,
  machine-readable projection of the same data. This is the scripting/cross-language interface (pipe to `jq`, etc.).
  It is **not** the programmatic API for `anyhop`'s own components — those call the core
  (`anyhop.service`) directly rather than shelling out. Human table output is for
  terminals and may change; `--json` shape is stable.
- **No separate apply step** — adding or removing channels or routing rules writes
  `~/.anyhop/state.json`; `anyhop`'s background runtime reconciles sing-box and probes
  channels automatically. `start`/`stop`/`restart` are the user-facing controls.
- **Provider names** — commands take the lowercase key (`nordvpn`, `protonvpn`,
  `customized`); the brand name (`NordVPN`, `Proton VPN`, `Customized`) is what's shown in output. Both the key and the
  brand (any case) are accepted where a provider is expected.

## Concepts

- **Provider** — a VPN service added to `anyhop`. Two archetypes:
  - **Token/API** (e.g. `nordvpn`): you provide a credential once; the provider's API
    derives WireGuard keys and resolves servers by location.
  - **Config/portal** (e.g. `protonvpn`): no API — you download a WireGuard `.conf`
    from the provider portal and import it. No credential. `customized` is the
    bring-your-own variant for any other WireGuard server (self-hosted or an
    unsupported provider): same `.conf` import, but you name each channel.
- **Channel** — one VPN location/server under a provider, exposed locally as an
  HTTP+SOCKS proxy on `127.0.0.1:<port>`. Ports are auto-assigned by the OS and
  then stored in `state.json` so they stay stable across restarts and re-imports.
  A channel is identified by its auto-generated **id**, globally unique when
  provider-qualified (e.g. `nordvpn/wg_us_1`) — the permanent handle
  every command, routing rule, and metric uses, and what the `ID` column shows.
  A channel may also carry an optional **label**, a friendly display name
  (`anyhop channels setlabel`) that is presentation only and never a handle.
- **Router entrypoint** — one additional, always-on HTTP+SOCKS proxy that
  dispatches each connection by routing rule to a channel, `direct`, or `block`.
  With no rules it is a transparent pass-through (everything goes direct, no
  VPN). Its port is assigned once and treated as a contract — it never changes
  across restarts. Channel ports remain fully usable alongside it.
- **Runtime** — the background process managed by `anyhop start`/`stop`/`restart` that
  reconciles `state.json` into one sing-box process and heartbeat-probes each channel.
  It auto-starts on the first mutation or `anyhop start` and runs for the session;
  [`anyhop daemon install`](#anyhop-daemon) optionally promotes it to a supervised
  login service.

WireGuard is connectionless, so there is no connect/disconnect. A channel exists in
config; its health is whatever the most recent background probe found.

---

## `anyhop providers`

Manage VPN providers.

### `anyhop providers add PROVIDER`

Add a provider — **or replace an already-added token provider's token**.

- **Token providers** (`nordvpn`): prompts for the credential (input hidden, shown as
  `*`), validates it against the provider API, and stores it in `credentials.yaml`.
- **Config providers** (`protonvpn`, `customized`): just registers the provider — no credential —
  and prints how to import a `.conf`.

**Replacing a token (idempotent add).** Running `add` for a token provider that is
already configured is the supported way to rotate a bad/expired token — you don't
remove and re-add (which would delete every channel). It shows the current masked
token, confirms (`Replace its token? [y/N]`), validates the new one, and only then
replaces it:

- **Validation-first:** if the new token is rejected, the **old token is kept** and
  the provider error is printed — a bad paste can't lock you out.
- **Same token is a no-op:** re-entering the token already stored changes nothing —
  it reports `already has that token — nothing to do` and does **not** re-resolve
  channels.
- **Channels re-resolve:** after a successful replace with a *different* token, every
  one of that provider's channels is re-resolved with the new credential in one pass
  (a fresh server per channel; a pinned channel re-resolves its own server). A channel that can't be re-resolved right now keeps
  its current server and refreshes on the next reconnect; the summary lists both sets.
- **The token is never displayed** — only a masked preview (`nGx4****a91k`) is ever
  shown, in any command, JSON, log, or the Web UI.

`--token <value>` supplies the token non-interactively (for scripts; single-secret
token providers only) and `-y`/`--yes` skips the replace confirmation. Off a
terminal, a replace refuses without `--yes` rather than silently overwriting.

```bash
anyhop providers add nordvpn                       # prompts for an access token
anyhop providers add protonvpn                     # registers; import channels with --config
anyhop providers add nordvpn                       # already added → confirm + replace token
anyhop providers add nordvpn --token "$TOK" --yes  # scriptable token rotation
```

### `anyhop providers ls [--json]`

List added providers as a table: `PROVIDER`, `TYPE` (`token`/`config`), and `DETAIL`
(a masked credential for token providers, or the number of imported `.conf` files for
config providers).

```text
PROVIDER    TYPE    DETAIL
----------  ------  -------------
NordVPN     token   ******8fb7
Proton VPN  config  2 .conf files
```

### `anyhop providers rm PROVIDER... [--all] [--dry-run] [-y|--yes]`

Remove one or more providers **and all their channels and stored credentials**.
Prompts for confirmation unless `-y` is given.

**Refused while any of the provider's channels is targeted by a routing rule** —
the error lists every referencing rule and the exact `anyhop routes rm …` to run
first (see [`anyhop routes`](#anyhop-routes)). There is no force/cascade: routing
config only changes when you change it.

```bash
anyhop providers rm protonvpn -y
anyhop providers rm nordvpn protonvpn -y
anyhop providers rm --all --dry-run
```

- `--dry-run` prints what would be removed without changing state.
- `--all` removes every added provider; combine with `--dry-run` first when in doubt.

---

## `anyhop channels`

Manage channels under a provider. The two ways to add a channel are **mutually
exclusive**, one per provider archetype.

### `anyhop channels add PROVIDER …`

**Token/API providers** — locate a server by country (and optionally city):

```bash
anyhop channels add nordvpn --country "United States"
anyhop channels add nordvpn --country "United States" --city "Seattle"
```

- `--country` is required; `--city` is optional (omit = any city in the country).
- Each add resolves a fresh recommended server, so repeating the same location creates
  a distinct channel: `wg_us_1`, `wg_us_2`, …
- See selectable locations with [`anyhop locations`](#anyhop-locations).

**Pinned server** (NordVPN) — instead of taking the provider's recommendation,
name one concrete server, found with [`anyhop servers`](#anyhop-servers):

```bash
anyhop servers nordvpn --country Germany --city Frankfurt
anyhop channels add nordvpn --server de1605          # or de1605.nordvpn.com
```

- The server alone determines the location: `--server` is refused together with
  `--country`/`--city` (and `--config`/`--name`), so the two can never disagree.
  The id comes from the server's location (`wg_de_frankfurt_1`).
- `--any-city` records the channel for the server's whole country instead of its
  city (`wg_de_1`, "Germany (Any City)") — the scope the Web UI's "Any city"
  pick uses. It can only widen the location, never contradict the server, and
  re-pinning a country-wide channel lists (and keeps) the whole country.
- A pinned channel **stays on that server**. Reconnects and token replacements
  re-read the same server; if NordVPN no longer offers it (retired, offline), the
  channel is marked failed with that reason — it is never silently moved
  elsewhere. Pin another server or switch back with
  [`anyhop channels setserver`](#anyhop-channels-setserver-channel-serverauto).
- Pinning fixes the **server**, not the exit IP: NordVPN may change the address a
  server's traffic leaves from.
- Only standard servers can be pinned; Dedicated IP and specialty (Double VPN,
  Onion, SOCKS) servers are refused with an explanation.
- Two channels can't share a server: NordVPN gives every device of an account
  the same WireGuard key, so a second channel on the same server would knock the
  first one off. The pin is refused, naming the channel already there.

**Config providers** — import a WireGuard `.conf`:

```bash
anyhop channels add protonvpn --config ~/Downloads/wg-US-CA-842.conf
```

- `--config` cannot be combined with `--country`/`--city` (only Customized takes
  them with `--config`, as a stated location — see below).
- The channel **id is the file name** (`wg-US-CA-842.conf` → `wg_us_ca_842`), no
  numeric suffix. Re-importing the same file is an **update in place** (keys may have
  rotated) — it keeps the id and local port stable and does not create a duplicate.
  Re-importing a **byte-identical** `.conf` (same keys, server, and location)
  changes nothing and says so (`… already exists … nothing to do`) instead of
  reporting a misleading update.
- Country/city are parsed best-effort from the file name's ISO codes (ProtonVPN's
  `wg-<CC>-<SUB>-<n>` convention, e.g. `US`/`CA` → United States / California). Only
  the country code is reliable; a missing/unknown subdivision shows as `(Unknown)`.
  `anyhop` never geo-locates the endpoint to guess.

**Customized** — any WireGuard server (self-hosted, or a provider anyhop doesn't
support), from a standard `.conf`. `--name` is **required** and becomes the channel
id; `--country`/`--city` are **optional** and set the location shown for it:

```bash
anyhop providers add customized
anyhop channels add customized --name home_server --config ~/wg/home.conf
anyhop channels add customized --name tokyo --config ~/wg/tokyo.conf \
  --country Japan --city Tokyo                       # optional location
```

- The id is `customized/<name>` (`customized/home_server`). The name must already be
  a valid id — lowercase letters, digits, and `_` — and is refused otherwise rather
  than silently rewritten.
- Re-importing under the same `--name` updates that channel in place, as above.
- Location is optional and stated by you, since an arbitrary file name follows no
  convention: `--country Japan --city Tokyo` (free text, shown as-is; `--city` needs
  `--country`). Without it, country/city show `(Unknown)`. A re-import that states no
  location keeps the channel's current one, like the label.
- `--name` is refused for every other provider (they name their own channels).

All forms accept `--label "<text>"` to give the channel a friendly display name
(see [`anyhop channels setlabel`](#anyhop-channels-setlabel-channel-label)):

```bash
anyhop channels add nordvpn --country "United States" --label "Streaming - US"
```

All forms also accept `--port <n>` to **declare** the channel's local proxy
port instead of taking an OS-assigned one — for when something outside anyhop
(a firewall rule, a compose file publishing the port) must know it ahead of
time. A declared port that another channel (or the router entrypoint) already
holds is refused loudly; nothing is ever silently moved. Without `--port`,
allocation is OS-assigned exactly as before. (`ANYHOP_PORT_BASE=<n>` switches
the *allocator* to sequential-from-`n` — an opt-in used by the container
image; see `docs/docker.md`.)

### `anyhop channels ls [--json|--ids|--refs]`

List configured channels (static config only — no live status). Columns: `LABEL`,
`ID`, `PORT`, `COUNTRY`, `CITY`, `IPV6`, `STATUS`. `LABEL` is the friendly display name
(falls back to the id when unset); `ID` is the globally-unique,
provider-qualified handle (`nordvpn/wg_jp_1`) — the same ref every command
accepts, which is why no separate provider column is needed. `IPV6` combines the
per-provider policy with this server's own capability. `STATUS` is the
administrative `enabled` / `disabled` state (see
[`anyhop channels disable`](#anyhop-channels-enabledisable-channel)), distinct from
probe liveness — this table stays the same whether anyhop is up or down.

```text
LABEL           ID                        PORT    COUNTRY        CITY           IPV6  STATUS
--------------  ------------------------  ------  -------------  -------------  ----  -------
Streaming - US  nordvpn/wg_jp_1           :53124  Japan          (Any City)     no    enabled
wg_us_seattle_1 nordvpn/wg_us_seattle_1   :53125  United States  Seattle        no    disabled
California      protonvpn/wg_us_ca_842    :53126  United States  California     yes   enabled
```

`--json` carries the same fact as a boolean `enabled` per channel.

When any channel names its server (API-resolved channels), a `SERVER` column
appears after `CITY`: the server the channel is on (`de1424`), marked
`(pinned)` when pinned there. `--json` carries `server` (the hostname, or `""`)
and `pinned` on every channel.

For scripting, print just channel ids or provider-qualified refs (labels are
never used as identifiers):

```bash
anyhop channels ls --ids
anyhop channels ls --refs
```

### `anyhop channels setlabel CHANNEL [label]`

Set (or, with no `label`, clear) a channel's display label. The label is
presentation only — commands, routing rules, and metrics always use the id, so
relabelling is safe and cascades nowhere. Labels may duplicate and are never
accepted as a channel ref.

```bash
anyhop channels setlabel wg_us_seattle_1 "Streaming - US West"
anyhop channels setlabel nordvpn/wg_jp_1 "Test runner"   # qualified ref works too
anyhop channels setlabel wg_jp_1                          # omit to clear → shows the id again
```

`<channel>` is a channel id or `provider/id` ref (no globs — a label targets one
channel). Every channel table (`channels ls`, `test`) shows
the same `LABEL` + `ID` columns — `LABEL` is the label or the id when unset, `ID`
is the provider-qualified ref (`nordvpn/wg_jp_1`); `--json` on those carries the
bare `name` (id), `provider`, and `label` separately.

### `anyhop channels setserver CHANNEL SERVER|auto`

Pin a channel to one server, or with `auto` unpin it so it follows the
provider's recommended server again (NordVPN only).

```bash
anyhop channels setserver wg_de_1 de1605         # pin (or re-pin) to de1605
anyhop channels setserver nordvpn/wg_de_1 auto   # follow the recommendation
```

- Pinning resolves the server first — nothing changes if it isn't available —
  then moves the channel's country/city to the server's; a channel with no city
  (any city in its country) **stays country-wide**. The **id stays**: it is the
  handle routing rules reference, so a re-pin never breaks a rule.
- `auto` keeps the channel on the server it is on (no reconnect, no interruption);
  from then on reconnects and token changes pick the recommended server for its
  location.
- `<channel>` is one channel id or `provider/id` ref (no globs).

### `anyhop channels rm CHANNEL...`

Remove one or more channels (also drops stored metrics).

```bash
anyhop channels rm wg_jp_1 wg_us_seattle_1
anyhop channels rm protonvpn/wg_us_ca_842
anyhop channels rm 'wg_us_*' --dry-run
anyhop channels rm 'wg_us_*'
anyhop channels rm --provider nordvpn --all
```

- Plain channel names are resolved across providers. If the same name exists under
  multiple providers, use a provider-qualified ref like `nordvpn/wg_jp_1`.
- Glob patterns (`*`, `?`, `[abc]`) match channel names. Quote patterns in shells so
  the shell does not expand them before `anyhop` sees them.
- `--provider <provider>` scopes names, globs, and `--all` to one provider.
- `--dry-run` prints exactly what would be removed without changing state.
- Compatibility form: `anyhop channels rm <provider> --channel <name>` still works.
- **A channel targeted by a routing rule cannot be removed.** The refusal lists
  *all* referencing rules in one pass with the exact fix
  (`anyhop routes rm r1 r2 …`); `--dry-run` reports the same conflict. Check ahead
  with `anyhop routes ls --channel <name>`. There is no `--force` — removing rules
  is always its own explicit step, so a channel removal can never silently
  reroute traffic.

### `anyhop channels enable/disable CHANNEL...`

Set a channel's **administrative state** without removing it. A **disabled**
channel is kept in the config but not materialised at all: no local proxy
port, no WireGuard endpoint, no handshake or keepalive toward the provider —
**it occupies no connection slot** on plans that cap simultaneous connections
(NordVPN and Proton VPN allow ~10). Hold more channels than the cap and enable
only the ones you want live:

```bash
anyhop channels disable wg_jp_1                    # free its provider slot
anyhop channels disable 'wg_us_*'          # globs and batches, like rm
anyhop channels disable --provider nordvpn --all
anyhop channels enable nordvpn/wg_jp_1             # dial it again
anyhop channels disable wg_jp_1 --dry-run          # plan without changing state
```

- Same ref grammar as `channels rm`: bare ids, `provider/id` refs, globs,
  `--provider` scoping, `--all`, `--dry-run`. Channels already in the requested
  state are reported as no-ops.
- Disabled ≠ unhealthy. Enable/disable is *intent*; "active" is *liveness*
  (the latest probe). A disabled channel shows `Disabled` in `status` and a
  skipped `Disabled` row in `test` — listed everywhere, probed nowhere.
- **A channel targeted by a routing rule cannot be disabled** — the same
  restrict-only refusal as `rm`, listing every referencing rule. Rules can't
  target a disabled channel either; enable it first.
- Disabling is purely **local**: anyhop stops dialling the server. It does not
  deregister the device/peer from the provider account.
- Enabling is instant when the channel has its WireGuard params (the usual
  case). A channel imported *disabled* from a bundle without a `wg` snapshot
  resolves its server via the provider API at enable time — the one case where
  `enable` needs the network, and it fails cleanly (channel stays disabled) if
  the API is unreachable.
- The daemon reconciles on every toggle: exactly that one endpoint is added or
  removed from the live sing-box config; other channels never blip.

---

## `anyhop routes`

Rule-based routing through the router entrypoint. Rules are evaluated **top to
bottom — first match wins**; use `anyhop routes reorder` or drag-reorder in the
Web UI dashboard to change evaluation order. Traffic that matches no rule goes
**direct (no VPN)** unless the [kill-switch](#anyhop-routes-killswitch-onoff) is on.

Before any user rule, a **built-in LAN block** (on by default — see
[`anyhop routes lan`](#anyhop-routes-lan-onoff)) sends private, link-local, and
multicast destinations direct, so a catch-all VPN rule never cuts off printers,
NAS boxes, router admin pages, or LAN discovery.

**Domain matchers always cover subdomains.** A domain you add
(`netflix.com`, `api.openai.com`) matches that domain *and all of its
subdomains*, dot-boundary (`example.co.uk` never matches `otherexample.co.uk`).
There is deliberately no exact-only domain matcher — one semantic keeps rules
predictable. `routes ls` flags any rule that can never match because an
earlier rule (or the built-in LAN block, when on) already covers it.

**DNS depends on the mode — mind DNS leakage.**

- *Explicit-proxy mode (the default):* anyhop routes by destination
  (IP/CIDR/domain), it does not intercept the system resolver. An app that
  resolves a hostname *locally* and then connects by IP can leak which host it
  is contacting through the local DNS query, and a hostname resolved to a
  sinkhole address by another system-wide TUN VPN on the same host can defeat
  a domain rule. To keep name resolution away from the host resolver, point
  apps at the proxy with **remote DNS** — `socks5h://` (not `socks5://`) or an
  HTTP proxy that resolves remotely — so sing-box resolves the destination,
  not the host.
- *[TUN mode](#anyhop-tun-onoffconfirm):* anyhop **owns the resolver** — plain DNS from
  every app is hijacked and answered by sing-box, so the `socks5h://` advice
  becomes moot and local-resolver leakage disappears. See the tun section for
  where the upstream query goes (a public resolver, dialed direct).

The entrypoint's port is shown by `anyhop status` and by `routes ls`; it is
allocated on the first daemon start and then never changes.

### `anyhop routes ruleset create NAME --via TARGET --MATCHER...`

Create a named ruleset: a contiguous, ordered block of matchers that all share
one exit target. `<target>` is where matched traffic exits:

- `<provider>/<channel>` — a channel (must exist; see `anyhop channels ls --refs`),
- `direct` — straight to the network, no VPN,
- `block` — refuse the connection.

Matcher flags may be repeated; creation is atomic, so a multi-domain ruleset
lands in one transaction and one daemon reconcile:

| Matcher           | Matches                                                                                                   |
| ----------------- | --------------------------------------------------------------------------------------------------------- |
| `--domain <d>`    | `d` and all of its subdomains (dot-boundary)                                                              |
| `--cidr <net>`    | destination IP in `net` (a bare IP means that one address)                                                |
| `--geosite <cat>` | a community domain category (e.g. `netflix`, `category-ads-all`) — fetched on first use; see `routes geo` |
| `--geoip <cc>`    | destination IPs in a country (e.g. `us`, `cn`) — fetched on first use                                     |
| `--all`           | everything — the catch-all for "VPN by default"                                                           |

```bash
anyhop routes ruleset create Streaming --via nordvpn/wg_us_1 --domain netflix.com --domain hulu.com
anyhop routes ruleset create LocalDirect --via direct --cidr 192.168.0.0/16
anyhop routes ruleset create BlockTrackers --via block --domain tracker.example.com
anyhop routes ruleset create DefaultVPN --via nordvpn/wg_jp_1 --all
```

Notes:

- **Ruleset order is priority**: first matching ruleset wins. Matchers inside a
  ruleset are unordered because they all exit the same way.
- Domain rules work for HTTPS on any port (destinations are sniffed via SNI when
  the client sends an IP or uses SOCKS without a hostname).
- `--cidr` matches IP-literal destinations; domain destinations are **not**
  resolved for CIDR matching.
- If an earlier ruleset already covers a matcher (e.g. `--domain google.com`
  before `--domain api.google.com`), `routes ls` marks the later matcher as
  **shadowed** and it will never match.

### `anyhop routes ruleset add RULESET --MATCHER...`

Add matcher(s) to an existing ruleset block. The new matchers inherit that
ruleset's priority immediately; lower-priority duplicates are left in place and
shown as shadowed rather than silently deleted.

### `anyhop routes ruleset rm RULESET [--dry-run]`

Remove a whole ruleset block. (A ruleset whose matchers are all removed via
`routes rm` simply has no rows left, so it no longer appears.)

### `anyhop routes ruleset rename RULESET NAME` / `retarget RULESET TARGET`

Rename a ruleset or change its exit target. Renaming is presentation-only and
does not trigger a sing-box reconcile; retargeting does.

### `anyhop routes ruleset update RULESET NAME --via TARGET --MATCHER...`

Replace a ruleset's name, target, and matchers in one atomic call, keeping its
id and priority position — the per-ruleset editor's Apply (the Web UI uses the
same operation). Matcher flags are the same as `ruleset create`.

### `anyhop routes ls [--channel REF] [--flat] [--json]`

List rulesets in evaluation order. The header line shows the entrypoint address
and its unmatched behavior. `--channel <name|provider/name>` filters to flat
matcher rows targeting one channel — useful before removing it. `--flat` shows
the raw matcher rows (`ID`, `RULESET`, `MATCH`, `TARGET`, `NOTE`) for debugging
against sing-box logs.

```text
Router entrypoint 127.0.0.1:54585 — 3 rule(s), LAN bypasses VPN, unmatched → direct
rs1  Streaming → nordvpn/wg_us_1 (2 matcher(s))
  r1  domain_suffix netflix.com
  r2  domain_suffix hulu.com
rs2  Direct exceptions → direct (1 matcher(s))
  r3  ip_cidr 192.168.0.0/16
```

### `anyhop routes rm ID...`

Remove matcher rows by id (`--dry-run` to preview). Unknown ids are reported all
at once and nothing is removed.

```bash
anyhop routes rm r2
anyhop routes rm r1 r3 --dry-run
```

### `anyhop routes mv ID... RULESET`

Move matcher rows into another ruleset in **one transaction** — the moved
matchers keep their ids, adopt the destination's target, and are appended at
the end of its block. This is the safe spelling of "remove it here, add it
there": no intermediate state where the matcher is gone (or present twice),
and no re-typing the matcher value. If the move empties the source ruleset it
dissolves (rulesets exist only through their matchers) — reported, not an
error. Unknown ids, an unknown destination, and ids already in the
destination are all rejected before anything changes.

```bash
anyhop routes mv r2 rs3            # one matcher into ruleset rs3
anyhop routes mv r1 r4 r7 rs2      # several at once
```

Shadow-lint warnings are re-checked after the move: a matcher that lands
behind a covering rule in its new position is flagged immediately.

### `anyhop routes reorder RULESET-ID... [--flat] [--json]`

Replace the ruleset-block evaluation order with a full list of ruleset ids. Pass
every existing ruleset id exactly once; ids stay stable and only their order
changes. `--flat` is a debug escape hatch that reorders raw rule ids, but refuses
any permutation that would split a ruleset block.

```bash
anyhop routes reorder rs3 rs1 rs2
```

### `anyhop routes killswitch [on|off]`

Block router traffic that matches no rule, instead of letting it go direct.
Run without an argument to show the current state.

```bash
anyhop routes killswitch on
anyhop routes killswitch
```

- Applies to the router entrypoint **and**, when [TUN mode](#anyhop-tun-onoffconfirm) is
  on, to all system traffic — per-channel ports are always unaffected.
  (Commercial VPN apps use "kill switch" for a system-wide block; anyhop's is
  system-wide exactly when TUN mode is on.)
- `anyhop status` and `routes ls` show `unmatched → block — kill-switch ON` while
  active, so it's always visible why unmatched traffic fails.

### `anyhop routes lan [on|off]`

Toggle the built-in default-direct rules for LAN/local traffic (default: **on**,
the recommended state). Run without an argument to show the current state;
`-v`/`--verbose` also lists the covered ranges.

```bash
anyhop routes lan
anyhop routes lan off
anyhop routes lan on -v
```

While on, destinations in these ranges go direct **ahead of every user rule**,
so even an `--all` catch-all cannot capture them:

| Ranges                                          | What they are                             |
| ----------------------------------------------- | ----------------------------------------- |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | IPv4 private networks                     |
| `169.254.0.0/16`, `127.0.0.0/8`                 | IPv4 link-local, loopback                 |
| `224.0.0.0/4`, `255.255.255.255/32`             | IPv4 multicast (mDNS/SSDP), broadcast     |
| `::1/128`, `fe80::/10`, `fc00::/7`, `ff00::/8`  | IPv6 loopback, link-local, ULA, multicast |

A small fixed set of **UDP destination ports** goes direct under the same
toggle, covering the unicast legs of LAN housekeeping protocols the ranges
above cannot see (a DHCP renewal goes unicast to the server; mDNS and SSDP
responders answer unicast from their well-known port):

| UDP ports  | What they are         |
| ---------- | --------------------- |
| `67`, `68` | DHCP                  |
| `1900`     | SSDP / UPnP discovery |
| `5353`     | mDNS                  |

Notes:

- The built-in rules are fixed — they cannot be edited or removed individually;
  this toggle is the whole surface. They never appear in `anyhop routes ls`
  (inspect them here with `-v`, or via `lan.cidrs`/`lan.udp_ports` in
  `GET /api/v1/routes`). The list stays small and curated on purpose: every
  direct-bypass entry is a small tunnel bypass, so it is not user-extensible.
- Customization belongs in user rules, not in this block: to send something
  *extra* direct (e.g. Tailscale's CGNAT range), create a `direct` ruleset
  and order it above your catch-all — `anyhop routes ruleset create Tailscale
  --via direct --cidr 100.64.0.0/10`, then `anyhop routes reorder …`. To exclude
  *less* than the built-in block, turn it off and recreate just the ranges you
  want as your own ruleset. Recipes and the design rationale:
  [routing.md](routing.md#the-built-in-lan-block-one-toggle-fixed-contents).
- Applies to the router entrypoint **and**, when [TUN mode](#anyhop-tun-onoffconfirm) is
  on, to all system traffic; per-channel ports are unaffected.
- DNS is deliberately **not** excluded from the tunnel: sending plain DNS direct
  by default would leak browsing activity, so DNS traffic stays subject to your
  rules — port `53` is not in the port list, and in TUN mode DNS hijacking
  still runs ahead of the range exclusions.
- `anyhop status` and `routes ls` append `— LAN direct off` to the router line
  while the protection is disabled.

---

### `anyhop routes geo [ls|refresh|source]`

Manage the community geosite/geoip databases that power `--geosite`/`--geoip`
matchers. Run without an argument to show status; `ls [QUERY]` searches
available category names (offline, from the manifest recorded at refresh);
`refresh` re-downloads all referenced categories from the current upstream;
`source <name>` switches the upstream (`sagernet` default, `metacubex`
alternative).

```bash
anyhop routes geo                      # status: source, cache, what's referenced
anyhop routes geo ls netflix           # search category names (offline)
anyhop routes geo ls --kind geosite    # list one kind
anyhop routes geo refresh              # re-pin and re-download all referenced categories
anyhop routes geo source metacubex     # switch to the MetaCubeX upstream
```

To see what a category *contains* in plaintext, read its file in
[v2fly/domain-list-community's `data/`](https://github.com/v2fly/domain-list-community/tree/master/data)
(geosite; the filename is the category name) — geoip categories are ISO
3166-1 alpha-2 country codes. Details:
[routing.md](routing.md#looking-up-categories-and-their-contents-plaintext).

Geo data is fetched on demand and never auto-updated (no-background-traffic).
The first rule referencing a category downloads its `.srs` file; `refresh`
updates them all. Each cached file is sha256-verified against a recorded digest
on every use. See [routing.md](routing.md#geo-matchers) for the full design.

---

### `anyhop routes trace DESTINATION [--json]`

Which routing rule wins for a destination — an offline dry-run of the rule
table. Nothing is sent through any tunnel (use [`anyhop test`](#anyhop-test) for a
real probe); no daemon or running sing-box is needed. The destination may be a
domain, a literal IP, or a URL (reduced to its host).

```bash
anyhop routes trace netflix.com
anyhop routes trace 192.168.1.1
anyhop routes trace https://cache3.example.com/path   # URLs reduce to their host
anyhop routes trace 2606:4700::1111 --json            # scripting form
```

The trace walks the same rule order the engine compiles into sing-box — the
built-in LAN block, the IPv6 protections, your rules in order, the kill-switch
— and evaluates the destination with the engine's matching semantics. geosite/
geoip membership is answered from the same cached, digest-verified `.srs` files
sing-box loads. Output shows every rule considered (first match wins), which
one matched, and the verdict: the exit channel, `direct`, or why traffic is
blocked. The only network I/O is the disclosed DNS lookup for a domain
(tracing a literal IP does none); the same evaluation backs
`POST /api/v1/routes/trace` and the Web UI's test box. Details and the
honest limits of the model: [routing.md](routing.md#tracing-rules-which-rule-wins-for-a-destination).

---

## `anyhop locations`

`anyhop locations <provider> [--country "<country>"] [--refresh] [--json]`

List a token provider's selectable countries (and their cities). With `--country`,
list just that country's cities. `--refresh` forces a re-fetch of the cached list.
Config providers have no locations API and print guidance instead.

```bash
anyhop locations nordvpn
anyhop locations nordvpn --country "United States"
```

## `anyhop servers`

`anyhop servers <provider> --country "<country>" [--city "<city>"] [--json]`

List the servers a channel can be pinned to in a location, least loaded first
(NordVPN only). `LOAD` is a snapshot of the moment of listing. Only standard
servers an ordinary account can use are listed.

```text
$ anyhop servers nordvpn --country Germany --city Frankfurt
NordVPN servers in Frankfurt, Germany (165), least loaded first:
SERVER  CITY       LOAD
------  ---------  ----
de1605  Frankfurt  7%
de1609  Frankfurt  7%
…
Pin one:  anyhop channels add nordvpn --server de1605
```

---

## `anyhop status`

`anyhop status [--json]`

The system-level summary: whether `anyhop` is running, per-provider channel
counts, the router entrypoint's address and posture, and the Web UI and REST
API endpoints —
deliberately **no per-channel table**. Channel detail lives in one place,
[`anyhop test`](#anyhop-test) (fresh probes + traffic totals); rendering the same
rows here from cached probes would just duplicate that table behind a probe-age
column. Daemon problems (version skew after an upgrade, a crash-looping or
config-rejected sing-box) surface as warning lines.

```text
Anyhop - Active
  Channels  NordVPN: 6 channels (4 enabled), Proton VPN: 1 channel  (details: anyhop channels ls)
  Router    127.0.0.1:54585 — 2 rule(s), LAN bypasses VPN, unmatched → direct  (details: anyhop routes ls)
  Web UI    http://anyhop-cb9cd104.localhost:58601  (open it: anyhop ui)
  REST API  http://anyhop-cb9cd104.localhost:58601/api/v1 — shares the Web UI listener; Bearer auth required
```

A provider's count shows the enabled split (`6 channels (4 enabled)`) only
when some of its channels are [disabled](#anyhop-channels-enabledisable-channel).

The router line always states the entrypoint's full posture — `pass-through
(no rules)`, or the rule count plus the two priority boundaries: the built-in
LAN block (`LAN bypasses VPN` / `LAN follows rules`) and unmatched handling
(`unmatched → direct`, or `… → block — kill-switch ON`) — so it is never
ambiguous whether traffic is inside a VPN. `--json` still carries the full
per-channel state (the Web UI and scripts read it), plus additive `web_ui` and
`rest_api` endpoint fields. Neither output includes the Bearer secret; only the
human rendering is a summary.

---

## `anyhop start` / `stop` / `restart`

- **`anyhop start`** — start the runtime (background reconciler + sing-box). Runs idle if
  no channels are configured yet. The first interactive start offers — exactly
  once, ever — to register the login service (`anyhop daemon install`); answer
  `n` and it never asks again. `--yes` installs the service without asking,
  `--no-service` declines without asking (both suited to scripts). The offer
  is skipped entirely on non-TTY runs, in containers, under a supervisor, or
  when a unit already exists — and a skipped offer is not a spent one.
- **`anyhop stop`** — stop the runtime. Channels stay in config; only the processes stop.
- **`anyhop restart`** — stop then start. Also clears any `Reconnect failed` flags
  and the [restart budget](#recovery), so dead channels are retried from scratch.

```bash
anyhop start
anyhop restart
anyhop stop
```

---

## `anyhop upgrade [--check] [--prerelease]`

Upgrade anyhop through the tool that installed it — anyhop never replaces its own
files. The install channel is detected, its authoritative source is checked
(the Homebrew tap for brew, PyPI for uv tool/pipx/pip), and the upgrade is
delegated only when a newer version exists. If the daemon is running, restart
is handed to its actual owner: anyhop's native service restarts directly, a
brew-supervised daemon self-exits for Homebrew to respawn, and an older or
unsupervised brew daemon reports the explicit command the user must run.

```bash
anyhop upgrade --check   # ask the owning channel for latest; changes nothing
anyhop upgrade           # delegate to brew/uv tool/pipx/pip; report restart status
anyhop upgrade --check --prerelease  # explicitly include PyPI prereleases
anyhop upgrade --prerelease          # include PyPI prereleases in selection
```

- `--check` contacts the Homebrew tap or PyPI **only when you run it** — anyhop
  never checks for updates in the background. The Web UI's version badge does
  the same check on click.
- Stable releases are the default. `--prerelease` is an explicit, per-command
  opt-in for uv tool, pipx, and pip installations. Homebrew, the bootstrap
  `latest` asset, Docker `latest`, and GitHub's stable `latest` remain
  stable-only. Versions follow
  [PEP 440](https://packaging.python.org/en/latest/specifications/version-specifiers/),
  so `0.1.9rc1` is newer than `0.1.8` but older than the final `0.1.9`;
  numeric-only versions behave as before.
- Both checking and upgrading refuse a **git checkout** (upgrade it with git),
  a **container** (pull a new image tag and recreate it), or an undetectable
  channel. There is no owning package source or safe mutation command to guess.
- `--json` prints the machine-readable result.

---

## `anyhop run`

The same daemon loop, in the **foreground**: the process does not detach, and
every operation-log line is also written to stderr. This is what a container
runs as PID 1 (`docker logs` gets the timeline; a restart policy replaces the
login service — see `docs/docker.md`), and it doubles as an interactive way
to watch the daemon work. `Ctrl-C`/SIGTERM stop it cleanly. Everything else —
locking, pidfile, the Web UI thread — is identical to the background daemon,
so a foreground run and `anyhop start` exclude each other like two daemons
always have.

---

## `anyhop health [--json]`

A **cheap liveness probe with a strict exit code**: `0` when the daemon is
running and exactly one sing-box runs this home's config, `1` otherwise — a
second one is a stray holding provider tunnels anyhop does not track. Built
for machines — container `HEALTHCHECK`s, cron, monitoring — where
[`anyhop status`](#anyhop-status) is the human/diagnostic view. No probes and no network I/O: two pidfile checks, a
process-table scan, and a state read.

```bash
anyhop health           # healthy: daemon=up sing-box=up channels=3
anyhop health --json    # {"ok": true, "daemon": true, "singbox": true, ...}
```

---

## `anyhop tun [on|off|confirm]`

System-wide VPN mode: sing-box creates a TUN device and takes over the
system's default route, so **all** system traffic — every app, raw sockets,
UDP — enters the same routing rules the router entrypoint uses. Run without an
argument to show the current state.

```bash
anyhop tun on
anyhop tun
anyhop tun off
```

- **One rule table, two doors.** The tun joins the router entrypoint's
  compiled rules (built-in LAN-direct block, your rulesets, unmatched
  handling) — nothing is duplicated, and per-channel proxy ports plus the
  router port keep working unchanged. With tun on, `anyhop routes killswitch on`
  is genuinely system-wide.
- **Privilege: one-time install, then no sudo.** Creating the TUN device is
  privileged, so `anyhop tun on` refuses unless one of these holds (the helper
  is the intended steady state; the others are fallbacks):
  - **macOS — privileged helper (recommended).** Install it **once**:

    ```bash
    sudo anyhop helper install
    ```

    This registers a root LaunchDaemon that owns sing-box while tun mode is on.
    After this single install, `anyhop tun on` (and the Web UI toggle) works as
    your normal user with **no password, ever** — it
    survives reboots (launchd starts the helper at boot). Remove it with
    `sudo anyhop helper uninstall`; check it with `anyhop helper status`. See
    `docs/security.md` for the helper's hard scope.

  - **Linux — setcap (no root, recommended).** Grant the pinned sing-box
    binary the capability once; then `anyhop tun on` works as your normal user
    with an unprivileged daemon — no root process anywhere:

    ```bash
    sudo setcap cap_net_admin,cap_net_raw+ep "$(anyhop version --singbox-path)"
    ```

    No restart step is needed: enabling tun re-execs sing-box automatically
    (file capabilities are acquired at exec time, so a plain reload would not
    pick them up), and the privilege gate checks the *running* process's
    capabilities, not just the binary's. Re-run the grant after any sing-box
    version bump (the pinned path changes). Verified in the Tier 2 sandbox.

  - **Any platform — sudo one-off (fallback).** If you haven't installed the
    helper (macOS) or setcap (Linux), sing-box must run as root for the
    toggle. Stop any user-level daemon first, then run under sudo against your
    normal state directory:

    ```bash
    anyhop stop
    sudo ANYHOP_HOME="$HOME/.anyhop" anyhop tun on
    ```

    The rest of the anyhop CLI is **not** sudo-only — only this one-off tun
    enable needs it, and the helper/setcap paths exist to avoid even that.

- **DNS is owned by anyhop in TUN mode.** Plain DNS from any app is hijacked
  and answered by sing-box; the upstream is `1.1.1.1` over UDP, dialed
  **direct** — never a LAN resolver, and (in v1) never a channel: with
  multiple channels there is no single "the tunnel" to prefer, so resolution
  goes direct even under the kill-switch (rule matching and endpoint dialing
  need it). Apps doing their own encrypted DNS (DoH/DoT) are ordinary traffic,
  subject to your rules like anything else.
- **IPv6 — explicit per-provider policy, never leaked.** IPv6 is enabled or
  disabled per provider based on whether that provider's WireGuard tunnel
  actually supports it: NordVPN (NordLynx) does not fully support IPv6, so
  anyhop strips it; Proton VPN supports IPv6 inside the tunnel (~80% of
  servers), so anyhop carries it when the server's config supplies a global v6
  address. A mixed fleet fails closed: v6 flows into v6-capable channels,
  while every rule targeting a v4-only channel gets a same-matcher v6 reject
  ahead of it, and any v6 matching no rule is rejected too — never leaked to
  the physical interface. With no v6-capable channel at all, the blanket
  block-all-v6 behavior holds (byte-identical to a v4-only setup). LAN-direct
  still passes local IPv6 (link-local/ULA) when enabled.
- **Kill-switch + tun blocks anyhop's own provider calls.** Only sing-box's own
  sockets bypass the tun; the anyhop daemon's provider API traffic (NordVPN
  server re-resolution on reconnect, `anyhop locations --refresh`) is ordinary
  direct egress, so with both tun **and** the kill-switch on it is blocked
  like any other unmatched traffic (verified live in the sandbox). Channels
  keep flowing — WireGuard runs inside sing-box — but automatic reconnect
  cannot fetch a replacement server until a rule allows it or the kill-switch
  is lifted.
- **Crash behavior (honest asterisk).** Enforcement lives in the sing-box
  process. If it crashes, the utun and its routes vanish and the kernel falls
  back to the physical route — traffic fails **open** for the ~2s supervision
  window until sing-box restarts. A firewall-anchored always-on kill-switch is
  future hardening.
- **Trying it safely: `anyhop tun on --trial <seconds>`.** Arms a detached
  watchdog *before* activation (the `iptables-apply` pattern): unless you run
  `anyhop tun confirm` within the window, TUN mode reverts off automatically —
  even if your SSH session died with the network. `anyhop tun` shows the
  pending trial; a plain `anyhop tun on`/`off` supersedes it.
- **Recovery.** `anyhop tun off` (reconciles the tun away); if the CLI is
  broken, `anyhop stop` — a cleanly killed sing-box always restores the routes.
  Do **not** `pkill sing-box`: the daemon restarts it with the same tun config
  within ~2s. Full ordered runbook (read it before the first activation):
  [docs/tun-runbook.md](tun-runbook.md).
- `anyhop status` shows a `TUN` line while active.

---

## `anyhop test`

`anyhop test [--channel <id>] [--speed] [--fail] [--json]`

**The** per-channel table: probe channels **now** (rather than waiting for the
next background cycle) and print each channel's fresh connectivity plus its
cumulative traffic: `LABEL`, `ID`, `PORT`, `COUNTRY`, `CITY`, `STATE`,
`LATENCY` (probe latency), `IPV4`/`IPV6` (exit IPs — v6 only for v6-capable channels), `SENT`, `RECV` (durable totals since
counters began). With `--channel`, test just one channel by id. `STATE` is
`Healthy`, or the failure reason (`Stopped` while the runtime is down,
otherwise the probe error — e.g. `Timeout`, `Failed`); a failing channel marks
its own row, it never aborts the rest of the run. A
[disabled](#anyhop-channels-enabledisable-channel) channel is listed too —
skipped with `STATE` `Disabled`, not probed (it has no inbound to probe) and
never counted as failed. Every channel table shares the same `LABEL` + `ID`
lead — `LABEL` is the display name (the id when no label is set), `ID` is the
provider-qualified ref commands take.

```text
LABEL           ID                        PORT    COUNTRY        CITY           STATE     LATENCY  IPV4            IPV6                  SENT      RECV
--------------  ------------------------  ------  -------------  -------------  --------  -------  --------------  --------------------  --------  --------
Tokyo           nordvpn/wg_jp_1           :53124  Japan          (Any City)     Healthy   398.0ms  93.118.43.151   -                     104.0 MB  396.7 MB
wg_us_seattle_1 nordvpn/wg_us_seattle_1   :53125  United States  Seattle        Disabled  -        -               -                     12.5 MB   88.0 MB
California      protonvpn/wg_us_ca_842    :53126  United States  California     Healthy   142.0ms  185.159.126.21  2a02:6ea0:c045::21   28.1 MB   141.8 MB
```

Add `--fail` for monitoring use: exit code 1 when any probed channel is
unhealthy — when nothing was probed at all (a monitor that watched nothing
must not report success), or when every channel is administratively disabled
(a fleet that cannot probe must not report success either). Without it,
`anyhop test` is informational and always
exits 0. The daemon-liveness counterpart is [`anyhop health`](#anyhop-health---json).

Add `--speed` to run the slower download/upload test after the fresh
connectivity probe; it appends `DOWNLOAD` and `UPLOAD` columns. Speed tests run
only for channels that were healthy in that same probe; an unhealthy or
disabled channel keeps its row (reason in `STATE`, `-` in the speed columns)
while the others proceed.

In an interactive terminal `anyhop test --speed` **streams**: the table header
prints up front and each channel's row appears the moment its own test completes
(with a live progress indicator on the channel under test), instead of waiting
for the whole batch to finish. Piped / non-TTY output and `--json` still produce
the complete table / a single JSON object at the end.

```bash
anyhop test
anyhop test --channel wg_us_ca_842
anyhop test --speed
anyhop test --speed --json
```

**Interpretation:** speed-test `LATENCY` is a min round trip through the tunnel and
bundles TCP/TLS setup, so it reads higher than raw ping — the *ordering* across channels
is what's meaningful. `DOWNLOAD` reads for about five seconds; `UPLOAD` sends up
to 8 MB in growing rounds, each counted only once the server confirmed it, and
stops near five seconds on a slow or congested link — so it still reports a low
number rather than `-`. `UPLOAD` is bounded by your machine's shared uplink, so
channels tend to converge there.

**Traffic accuracy note:** `SENT`/`RECV` are sampled from live connections
every couple of seconds. Transfers that open and finish entirely between two
samples are under-counted, and up to one sample interval is skipped when
sing-box or the daemon (re)starts (counters are re-baselined so nothing is
ever counted twice) — both inherent to the data source, not bugs. Use them for
cumulative usage trends, not exact accounting. (`--json` also carries a
`traffic_updated_at` epoch per row — when traffic last flowed.)

---

## `anyhop export [--out FILE]`

Write the entire setup — providers (with their credentials), channels of both
archetypes, rulesets, and the router toggles — as one declarative YAML
**bundle**, for backup, moving to another machine, or replaying after a
reinstall. Defaults to `anyhop-backup-<date>-<time>.yaml` in the current
directory, written `0600`; `--out -` prints to stdout instead (for scripts).

```bash
anyhop export                          # -> anyhop-backup-20260709-143022.yaml (0600)
anyhop export --out ~/setup.yaml
anyhop export --out - | wc -l          # stdout for scripts
```

- **The file is a secret.** It contains WireGuard private keys and provider
  tokens — everything needed to recreate the setup. Keep it private.
- **Runtime state never travels in a bundle**: no probe results, speed/latency
  history, traffic totals, reconnect bookkeeping, rule/ruleset ids — and **no
  ports** (see `import --replace` below).

The bundle is a **declarative startup config**, not a state dump — `export` is
a convenience; the same file can be hand-written from scratch. Token-provider
channels may omit the `wg` snapshot entirely (`{country: Sweden}` is enough):
their WireGuard params are derived state, resolved via the provider token at
apply time. Config-provider channels (Proton `.conf`) must include `wg` — it
*is* their configuration. Matchers in hand-written rulesets can be bare
strings (`netflix.com`, `10.8.0.0/16`, `all`), inferred exactly like
`anyhop routes ruleset create --domain`.

**Guides** — writing a setup from scratch, with per-provider how-to for
filling the YAML: [declarative-config.md](declarative-config.md). Format
reference, apply semantics, and caveats (including running one setup on two
machines): [bundle.md](bundle.md).

---

## `anyhop backup [on|off|now]`

Scheduled local backups of the setup bundle — the automatic flavor of
`anyhop export`. Run without an argument to show status; `on`/`off` toggles the
schedule (`on` also writes a first backup immediately, so you get instant
feedback that the destination works); `now` writes one backup on the spot,
whether or not the schedule is on.

```bash
anyhop backup                       # status: schedule + what's on disk
anyhop backup on                    # daily into <state dir>/backups, keep 7
anyhop backup on --every 6 --keep 4 # every 6 hours, keep the newest 4
anyhop backup on --dir ~/Backups/anyhop
anyhop backup now                   # one-shot into the rotation directory
anyhop backup off
```

- `--dir <path>` — destination directory (default: `backups/` inside anyhop's
  state directory). It must be user-owned and not group/world-writable; anyhop
  creates it `0700` and refuses symlinks. Backup files are written `0600`.
- `--every <hours>` — interval (default: 24).
- `--keep <n>` — retention: only the newest *n* `anyhop-backup-*.yaml` files are
  kept; older ones are pruned. Nothing else in the directory is ever touched.

How it runs:

- **Backups are written by the anyhop daemon** while it is running — anyhop
  installs no cron jobs or OS timers, and a backup pass is pure local file
  I/O (the no-background-traffic posture holds). If the daemon was down past
  a due time, the next daemon start catches up within a few minutes.
- Due-ness is derived from the newest backup file's timestamp, not stored
  state — delete the directory and the next check writes a fresh backup.
- **Backups are secrets**, exactly like `anyhop export` output: they contain
  WireGuard private keys and provider tokens. The directory permissions are
  the protection; treat the files like a password store.

---

## `anyhop import FILE [--replace] [--yes]`

Apply a bundle. Two modes, one command:

- **Default (merge)** — layer the bundle onto the current setup; nothing is
  removed:
  - Providers and credentials are added; a credential that differs from the
    stored one is replaced (called out explicitly in the summary — an old
    backup can overwrite a newer token).
  - Channels upsert by `(provider, channel id)` — an existing channel is
    updated in place (its local port kept), a new id is created (fresh port).
  - **Token channels resolve a fresh server via the provider token** when they
    are new to this machine (or their location changed); an existing channel
    with the same location keeps its live params (no API call, no churn); the
    bundle's `wg` snapshot is used only when fresh resolution fails (offline,
    API down) — reported in the summary, refreshed later by auto-reconnect.
    A pinned channel (`server:`) resolves exactly that server; one NordVPN no
    longer offers fails the apply. Config channels are applied exactly as written.
  - **Rulesets always append at the bottom of the priority order.** Under
    first-match-wins an appended block can never hijack existing routing; use
    `anyhop routes ls` (shadow lint) and `anyhop routes reorder` afterwards.
  - `killswitch` / `lan_direct`, when present in the bundle, are applied.

```bash
anyhop import anyhop-backup-20260709-143022.yaml                  # merge
anyhop import anyhop-backup-20260709-143022.yaml --replace --yes  # replace, non-interactive
```

- **`--replace`** — **overwrite the whole setup** instead of merging.
  Providers, channels, credentials, rulesets, and toggles not in the bundle are
  removed. Destructive: it prompts for confirmation, and requires `--yes` when
  not running on a TTY. The bundle must be self-contained (a ruleset target
  must reference a channel defined in the bundle). Ports are local allocations,
  so they don't survive a replace — a channel whose `(provider, id)` already
  exists keeps its current port, but new identities get fresh ports and the
  router entrypoint port is untouched; repoint apps at the ports from
  `anyhop status` after a cross-machine replace. Runtime state resets (fresh
  probes, no carried-over history).

The whole file is validated first — every WireGuard field, matcher, and target
reference — and rejected as a whole with a per-entry error list (path +
reason) on any problem. An import never half-applies. Full semantics and
caveats: [bundle.md](bundle.md).

---

## `anyhop sync FILE`

Converge on a bundle as the **managed desired state** — the startup-sync
apply mode. This is what the Docker entrypoint runs on every container start;
it works the same on a host for a version-controlled, repeatedly-applied
setup file.

Same upsert rules as a merge import (ports, labels, fresh token resolution,
the `enabled` tri-state — an *unstated* `enabled` still preserves an ad-hoc
`anyhop channels disable`), plus **provenance**: everything sync creates is
marked as owned by the bundle, and each sync updates/prunes only that owned
state:

- **Idempotent** — syncing the same bundle again changes nothing (state stays
  byte-identical; rulesets never duplicate, unlike repeated `import`).
- **Edits update in place** — a changed managed ruleset is rewritten at its
  existing priority position; a changed channel updates in place.
- **Removals prune** — a channel/ruleset/provider dropped from the bundle is
  removed (a dropped provider's credential too). Channels and rulesets
  created *outside* sync (CLI, Web UI, `anyhop import`) are never pruned or
  adopted. A managed channel that a hand-made rule still references is kept
  and reported instead of breaking the rule.

`anyhop import` keeps its append/merge semantics; use `sync` when the file is
the single source of truth, `import` when layering a backup or template onto
an existing setup.

```bash
anyhop sync my-setup.yaml     # converge: idempotent, prunes what the file dropped
```

---

## `anyhop gateway init`

Declare the container **gateway profile**'s fail-closed data plane: privilege-
check first (root mode, `/dev/net/tun`, `CAP_NET_ADMIN` — a gateway container
missing any of them fails its start loudly), then force the kill switch **on**
and enable TUN, so the first reconcile activates capture with reject-unmatched
already in force. Idempotent across restarts.

You normally never run this by hand — the container entrypoint runs it on every
start when `ANYHOP_GATEWAY=1` is set (see [docs/docker.md](docker.md) and the
gateway variant in [docs/docker-compose.md](docker-compose.md)). Readiness
(`anyhop health` under the profile) stays red until the declared data plane
actually holds.

---

## `anyhop validate FILE`

Check a bundle **without applying it** — a pre-import dry run. Reports **every**
problem in one pass (never stopping at the first), each with the **line number**
and reason, and exits non-zero if any are found.

```bash
anyhop validate my-setup.yaml
anyhop validate my-setup.yaml && anyhop import my-setup.yaml   # gate an import
```

It runs the self-contained (`--replace`-style) checks:

- `kind: anyhop-bundle` and a `bundle_version` this anyhop understands.
- Providers are among the supported set (`nordvpn`, `protonvpn`, `customized`).
- Token providers (NordVPN) carry a non-empty token; channel ids are unique
  within a provider; **country is required and checked against the provider's
  real country list, and city — if given — against that country's cities**
  (fetched or cached; skipped with a note if the provider API is unreachable).
- `wg` is optional for token providers (derived on apply) but **required for
  config providers** (Proton `.conf`); when present, its WireGuard fields are
  checked for presence and validity.
- If a `router` block is present, `killswitch` and `lan_direct` must be set
  explicitly; ruleset names are non-empty, each `target` is `direct`, `block`,
  or a `<provider>/<channel>` defined in the bundle, and every matcher type is
  one of the supported kinds (`domain_suffix`, `ip_cidr`, `all`; the legacy
  `domain` type is accepted and read as `domain_suffix`).

```text
$ anyhop validate broken.yaml
bundle rejected (3 problems) — nothing was changed:
  line 7   providers.nordvpn.credential — a non-empty token is required for NordVPN
  line 10  providers.nordvpn.channels.wg_us_1.country — 'Atlantis' is not a known NordVPN country
  line 14  router.lan_direct — must be set explicitly to true or false
```

---

## `anyhop logs`

`anyhop logs [-f|--follow] [-n|--lines N]`

Show `anyhop`'s operation log (default last 200 lines). `-f` streams new lines.

```bash
anyhop logs -n 50
anyhop logs -f
```

---

## `anyhop ui`

Open the Web UI dashboard in your browser. Ensures the daemon (which serves the
UI) is running, then opens a one-time sign-in link.

```bash
anyhop ui
anyhop ui --no-open    # print the sign-in URL instead of opening a browser
```

The UI has a **Dashboard**, a **Bundle** page, and a **Logs** page. The
Dashboard shows the router entrypoint address, a channels table (Location,
Port, Latency, IP, and Sent / Received / Down Speed / Up Speed), and the
router rules. Measured columns stay blank until you run a per-row or
all-channel **Probe** or **Speed Test** (spinner while running). Adding a
channel opens a provider-guided wizard: an icon-only provider row plus an
always-present "+" to add NordVPN, Proton VPN, or Customized;
token providers (NordVPN) pick a country and city from a searchable list, Proton
VPN uploads a WireGuard `.conf`, and Customized uploads a `.conf` under a required
name. Router rules can be added, deleted, and
drag-reordered (first match wins), with an **Allow Non-VPN Traffic** toggle
(Unmatched row) and a fixed **Priority 0 / LAN** row keeping local traffic
direct. Channels a routing rule still targets can't be removed — the
UI shows the exact rules to clear first, same as `anyhop channels rm`. A **Bundle**
page downloads the setup as a bundle (`anyhop export`) and uploads one to **merge**
or **replace** the whole setup (replace confirms) — same as `anyhop import` /
`anyhop import --replace` — plus a **Validate** button to dry-run-check a file. A
**Logs** page polls the local log tail. Lifecycle (start/stop/restart) is via the CLI;
the masthead links to the project on GitHub.

- The server binds to `127.0.0.1` only and is never exposed to the network (there
  is no `--bind` option, by design). The browser URL uses a per-installation
  `anyhop-<random>.localhost` hostname (browsers resolve it to loopback
  themselves) so the session cookie is scoped to anyhop alone, never shared with
  other local web apps. Reach it remotely over an SSH tunnel on the **same**
  port: `ssh -L <port>:127.0.0.1:<port> user@host`, then open the `anyhop ui`
  sign-in link locally (the `<port>` is shown by `anyhop status` / `anyhop start`).
  SSH provides encryption and access control; do not expose or reverse-proxy
  the anyhop Web UI port directly.
- Auth: `anyhop ui` mints a single-use login token (exchanged for an `HttpOnly`
  session cookie); the persistent secret never appears in a URL, and `anyhop ui`
  only sends the sign-in link after the listener proves (via an HMAC health
  challenge) that it really is anyhop. Manual sign-in: paste the `secret` from
  `~/.anyhop/control_api.json`. Sessions idle out after 30 minutes without an
  open tab (12 h absolute cap); the masthead's **Sign out** revokes every
  session. The full threat model: [docs/security.md](security.md).

---

## `anyhop daemon`

Manage whether anyhop's background daemon runs as a **user-level login service**.
Advanced and optional — without it the runtime auto-starts on first use and runs
for the session. Installing the service makes it start at login and be
supervised (auto-restarted on crash, and on an in-place upgrade). No `sudo`: it
is a per-user service, never system-wide.

- **macOS** — a LaunchAgent (`~/Library/LaunchAgents/io.github.anyhop.anyhop.plist`),
  managed with `launchctl`.
- **Linux** — a `systemd --user` unit (`~/.config/systemd/user/anyhop.service`),
  managed with `systemctl --user`.

Both auto-start at login and run for the login session. (A macOS LaunchAgent
cannot survive logout — that needs a root service, out of scope. On Linux,
`--linger` keeps it running after logout.)

### `anyhop daemon install [--linger]`

Register and start the login service. Pre-fetches the pinned sing-box binary so
the service starts ready. Idempotent — re-running refreshes the unit (e.g. after
a format change). `--linger` (Linux only) enables `loginctl enable-linger` so the
daemon keeps running after you log out.

A failed install rolls back: the previous unit (or no unit) is restored, and a
manually started daemon that was stopped for the handoff is brought back — you
never end up with less than you started with. If `--linger` itself fails, the
error says so explicitly; the service is installed and running at that point,
only logout survival is missing.

```bash
anyhop daemon install
anyhop daemon install --linger      # Linux: survive logout
```

(**Homebrew:** the `anyhop` formula in the `anyhop/tap` tap ships only the CLI and
bundled Web UI. On that channel let `brew services` own
registration instead of `anyhop daemon install`: `brew services start anyhop`.
`anyhop upgrade` recognizes a brew-owned install and delegates to `brew upgrade`.)

### `anyhop daemon uninstall`

Remove the login service and stop its supervised runtime. Your `~/.anyhop` state
(providers, channels, keys) is left untouched.

### `anyhop daemon status [--json]`

Show whether the login service is installed/active and whether the daemon is
running, with its version.

```text
Login service: active (launchd).
  Unit: /Users/you/Library/LaunchAgents/io.github.anyhop.anyhop.plist
Daemon: running, version 0.1.3.
```

**Upgrades:** the service unit execs a stable shim, so `anyhop upgrade` (or an
equivalent owning-manager command) never needs to touch it, and a supervised
daemon notices the new version and restarts itself onto it within ~30s. For an
unsupervised daemon, `anyhop status` prints a one-line warning when the running
daemon is older than the CLI (`run anyhop restart to pick up the upgrade`).

---

## `anyhop helper`

`anyhop helper install` · `anyhop helper uninstall` · `anyhop helper status`

The privileged TUN helper — macOS only (Linux uses `setcap`, no helper). It is
the one-time grant that makes [`anyhop tun on`](#anyhop-tun-onoffconfirm) need no sudo:
install once, and the helper (a root LaunchDaemon) owns sing-box while tun mode
is on, so `tun on`/`off` and the Web UI toggle run as your normal user with no
password, across reboots.

```bash
sudo anyhop helper install     # one-time; then `anyhop tun on` needs no sudo
anyhop helper status           # is it installed and answering?
sudo anyhop helper uninstall   # remove it (tun on then needs the sudo fallback)
```

- `install`/`uninstall` need root (they write `/Library/LaunchDaemons/`); run
  them under `sudo`. `status` does not. The helper serves the user behind
  `sudo` (`SUDO_UID`) over a unix socket, authenticated by peer uid.
- One helper serves one `ANYHOP_HOME` — the one active at install time
  (`anyhop helper status` reports it as `serves_home`). Commands from a
  different home are refused; to move the helper to another home, rerun
  `sudo anyhop helper install --takeover` from that home.
- There is **one helper per machine** (one label, one plist, one socket), so a
  second install — a second `ANYHOP_HOME`, or a GUI app alongside a CLI install —
  shares it rather than getting its own. Installing from a second home is
  therefore refused by default: it would silently take TUN away from the first.
  `--takeover` is the explicit opt-in, and the command reports which home it
  rebound from.
- Reinstalling is also refused while the installed helper is **currently
  running sing-box**, because the reinstall stops it and drops a live TUN
  session. Turn TUN off first, or pass `--takeover` to accept the interruption.
- The helper is deliberately minimal — it only launches/stops/reloads sing-box
  against the fixed config path; it never parses state or sees credentials. See
  `docs/security.md` for the trust model.
- The signed, GUI-installed variant (SMAppService inside the `.app`) is later
  signed-app distribution work; this launchd helper is the no-signing steady
  state.

---

## `anyhop version`

Print the installed package version. `--singbox-path` prints the pinned
sing-box binary path instead (e.g. for `setcap` on Linux — see the TUN
runbook).

```bash
anyhop version
anyhop version --singbox-path
```

---

## Output conventions

- **Tables** share one style: a header row, a dashed separator, then rows — columns
  left-aligned and joined by two spaces. Channel tables all lead with the same
  `LABEL` and `ID` columns; `ID` is the globally-unique `provider/id` ref.
- **Location placeholders** (always under a column titled `CITY`, even when the value
  is a state/region):
  - `(Any City)` — a token-provider channel pinned to a country but no specific city.
  - `(Unknown)` — a config channel whose country/city couldn't be parsed from the file
    name.
- **`--json`** mirrors the structured data behind the human tables and keeps the raw
  lowercase provider key (plus a display name where relevant).

## Exit codes

- `0` — success.
- `1` — a user-correctable error (bad input, unknown provider/channel, rejected
  credential, missing config file, etc.); the message explains what to fix.
  Two commands also use `1` as a deliberate monitoring signal: `anyhop health`
  (daemon/sing-box liveness) and `anyhop test --fail` (any probed channel
  unhealthy, nothing probed, or every channel disabled).
- `2` — argument/usage error (argparse); help is printed.
- `130` — interrupted (Ctrl-C).

## Environment variables

All optional; **every one unset = the behavior documented everywhere else in
this reference.** They exist for deployment profiles (the Docker image sets
several — see `docs/docker.md`) and for hermetic testing:

| Variable                 | Effect                                                                                                                                                                                                                                                                                                         |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ANYHOP_HOME`            | State directory (default `~/.anyhop`).                                                                                                                                                                                                                                                                         |
| `ANYHOP_LISTEN`          | Bind address for channel + router proxy inbounds (default `127.0.0.1`). The container image sets `0.0.0.0`; invalid values are logged and ignored, never widened.                                                                                                                                              |
| `ANYHOP_PORT_BASE`       | Allocate new ports sequentially from this number instead of the OS ephemeral pool — deterministic, publishable ports. Declared `--port`/bundle `port:` values still win.                                                                                                                                       |
| `ANYHOP_WG_MTU`          | Tunnel MTU for every generated WireGuard endpoint (default `1280` — safe under any encapsulation; sing-box's own 1408 default crashes with `sendmmsg: message too long` on sub-1500 paths, e.g. Docker on a GCP VM). Accepts 1280–9000; invalid values are logged and ignored.                                 |
| `ANYHOP_SINGBOX`         | Path to a pre-provisioned sing-box binary. Still verified against the pinned SHA-256 on every start; a mismatch is a hard error, never a re-download.                                                                                                                                                          |
| `ANYHOP_CONTAINER`       | Marks the process as containerized (guardrails + hint text only — never changes binds, ports, or lifecycle by itself).                                                                                                                                                                                         |
| `ANYHOP_API_LISTEN`      | Bind address (`host[:port]`) for the control API/Web UI server (default: loopback on the minted `control_api.json` port). Non-loopback values expose the Bearer-authenticated REST API — see `docs/api.md`; the browser cookie path stays loopback-only. Invalid values are logged and ignored, never widened. |
| `ANYHOP_API_SECRET`      | Replaces the minted API secret with this value (min 16 chars) — for handing the same credential to compose siblings. Set for the daemon *and* local CLI use.                                                                                                                                                   |
| `ANYHOP_API_SECRET_FILE` | Same, read from a file (compose/k8s secrets). Exactly one of the two; setting both, an unreadable file, or a weak value makes the API refuse to start.                                                                                                                                                         |
| `ANYHOP_BUNDLE`          | Read by the container entrypoint only: the bundle path applied at boot (default `/etc/anyhop/bundle.yaml`).                                                                                                                                                                                                    |

(`ANYHOP_SERVICE`, `ANYHOP_APPLIER`, `ANYHOP_SERVICE_OWNER`, `ANYHOP_SERVICE_PREFIX`,
`ANYHOP_EXECUTABLE`, `ANYHOP_HELPER_SOCKET`, and `ANYHOP_HELPER_ALLOWED_UID` are
internal markers — set by the login service, the image, `anyhop run`, and the
privileged helper; not user knobs.)

## Files

Everything lives under `~/.anyhop/` unless `$ANYHOP_HOME` is set (handy for hermetic
testing: `ANYHOP_HOME=/tmp/anyhop-test anyhop status`):

- `state.json` — providers, channels, WireGuard params, ports, probe + reconnect
  state, and the router section (entrypoint port, kill-switch, routing rules)
  (`0600`).
- `credentials.yaml` — token-provider credentials (`0600`).
- `metrics.db` — SQLite store of per-channel cumulative traffic counters.
- `providers/*.json` — cached provider location lists.
- `singbox.json` — generated sing-box config (`0400`, read-only).
- `clash_api.json` — generated address + secret for the internal stats API (`0600`).
- `control_api.json` — generated address + secret for the Web UI control server
  (`0600`); the contract port the dashboard is served on.
- `web_consumed.json` — digests of spent one-time login tokens, so a spent token
  cannot be replayed within its TTL (`0600`).
- `web_revocation.json` — the last logout time; revokes every session issued
  before it (`0600`).
- `setup-journal.json` — the rollback copy used while a compound setup change
  (provider add/remove, token replace, bundle import/restore) is in flight;
  exists only during such a change (`0600`).
- `restart-budget.json` — when auto-reconnect last restarted sing-box, so the
  limit under [Recovery](#recovery) survives a daemon restart (`0600`).
- `bin/sing-box@<version>` — pinned, checksum-verified sing-box binary.
- `anyhop.log` and `singbox.log` — rotated at 5 MB, five older files kept
  (`.1` is the newest).
- `applier.log`, `*.lock`, `*.pid`, and `applier.info.json` (daemon pid + version, read by
  `anyhop status` for the skew warning) — runtime files.

## Recovery

What anyhop does when things break, and what is yours to do:

- **Corrupt `state.json`.** A file that no longer parses is **quarantined
  loudly** — moved aside as `state.json.corrupt-<timestamp>-<pid>` (evidence
  kept, never overwritten) and anyhop continues from a fresh store. Restore from
  your latest [`anyhop export`](#anyhop-export---out-file) bundle. A state file
  written by a **newer** anyhop is different: it is *not* corruption, so nothing
  is quarantined — reads and mutations abort until you upgrade anyhop. An
  unreadable file (permissions, transient I/O) also aborts rather than
  proceeding from an empty view that the next write would persist.
- **Occupied / stolen ports.** If sing-box fails to start because a port is in
  use, anyhop looks up who holds it. A leftover sing-box of this home is
  stopped and the port kept. When another program holds an automatically
  allocated port, anyhop **moves to a free port and retries the apply on its
  own**, then returns to the original port once that is free again. When the
  holder cannot be identified (typically a process of another OS user),
  nothing moves and the apply is retried later. Ports you declared explicitly
  (`--port`, bundle `port:`) are a contract and are *not* silently moved; free
  the port or change the declaration.
- **Channels that keep failing.** Auto-reconnect re-resolves a token
  provider's channel, but recovering an imported `.conf` channel means
  restarting sing-box, which briefly drops every tunnel. Those restarts are
  limited to five in six hours; further ones are skipped and logged. A
  channel that recovers does not reset the limit — `anyhop restart` does.
- **Rejected config.** Every generated config passes `sing-box check` before
  it is applied; a rejection **keeps the last-known-good config running**
  (restarting it if the process was down) and reports the rejection. Nothing
  to recover — fix the state that produced it (the error names it), or
  `anyhop upgrade` if the rejection follows a sing-box version change.
- **Service-manager failures.** A failed `anyhop daemon install` rolls back the
  previous unit (or removes the fresh one) and brings back a manually running
  daemon — you are never left with less than you started with. A failed
  uninstall whose stop half did not land **keeps** the unit file for
  diagnosis; inspect `launchctl print gui/$UID/io.github.anyhop.anyhop` or
  `systemctl --user status anyhop.service`, then retry.
- **Daemon ↔ CLI version skew** (after an upgrade): `anyhop status` warns;
  `anyhop restart` moves the daemon onto the installed version (a supervised
  daemon does this itself within ~30s).

### Upgrade checklist

`anyhop upgrade` handles the mechanics (delegate to the owning tool and hand
restart to the right owner, or print the required command). Around a meaningful
version jump:

1. **Back up first**: `anyhop export` — the bundle is the full setup (it contains
   secrets; store it accordingly). You have now rehearsed restore-from-bundle
   the day you need it.
2. **Upgrade**: `anyhop upgrade` (or your tool's own `uv tool install --force
   anyhop` / `pipx upgrade anyhop` / `python -m pip install --upgrade
   anyhop` / `brew upgrade anyhop`; container: pull the new image tag).
3. **Verify**: `anyhop status` (no skew warning), `anyhop health`, and
   `anyhop test --fail` if channels should be up. State schema migrations are
   automatic and forward-only; an older anyhop refuses a newer state file rather
   than guessing (see Recovery above).
4. **Roll back if needed**: install the previous version through the same tool
   (e.g. `uv tool install anyhop==<old>`), then `anyhop import --replace`
   your pre-upgrade bundle if the newer version already migrated state.
