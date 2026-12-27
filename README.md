<p align="center">
  <img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/wordmark.svg" alt="anyhop" width="320">
</p>

<p align="center">
  <a href="https://github.com/anyhop/anyhop/actions/workflows/ci.yml"><img alt="CI (last completed run)" src="https://raw.githubusercontent.com/anyhop/anyhop/main/.github/badges/ci.svg"></a>
  <a href="https://pypi.org/project/anyhop/"><img alt="PyPI" src="https://raw.githubusercontent.com/anyhop/anyhop/main/.github/badges/pypi.svg"></a>
  <a href="https://github.com/anyhop/homebrew-tap"><img alt="Homebrew" src="https://raw.githubusercontent.com/anyhop/anyhop/main/.github/badges/homebrew.svg"></a>
  <a href="https://github.com/anyhop/anyhop/pkgs/container/anyhop"><img alt="ghcr.io" src="https://raw.githubusercontent.com/anyhop/anyhop/main/.github/badges/ghcr.svg"></a>
  <a href="https://github.com/anyhop/anyhop/blob/main/LICENSE"><img alt="License: MITNC-1.0" src="https://raw.githubusercontent.com/anyhop/anyhop/main/.github/badges/license.svg"></a>
</p>

# anyhop

A universal VPN client that manages multiple VPN connections with rule-based routing, with interfaces for human (Web UI and CLI) and programs (REST API and Docker image). Works with commercial VPN services and with your own self-hosted WireGuard servers.

## Platforms

### Supported

<table>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/docker.svg" alt="" height="56"><br>Docker</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/terminal.svg" alt="" height="56"><br>macOS/Linux CLI</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/browser.svg" alt="" height="56"><br>Web UI</td>
  </tr>
</table>

### Planned — native apps

<table>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/apple.svg" alt="" height="56"><br>macOS app</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/tux.svg" alt="" height="56"><br>Linux GUI</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/windows.svg" alt="" height="56"><br>Windows app</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/platforms/openwrt.svg" alt="" height="56"><br>OpenWrt&nbsp;(LuCI)</td>
  </tr>
</table>

## VPN Providers

### Supported

<table>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/nordvpn.png" alt="" height="56"><br>NordVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/protonvpn.png" alt="" height="56"><br>Proton VPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/customized.png" alt="" height="56"><br><code>customized</code></td>
  </tr>
</table>

Not only commercial VPNs: the **`customized`** provider takes any WireGuard
server — one you host yourself, or a provider not listed here. Import its
standard `.conf` under a name you choose (optionally with a country/city), and
it becomes a channel like any other:

```bash
anyhop providers add customized
anyhop channels add customized --name home --config ~/wg/home.conf --country Germany
```

### Planned

<table>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/expressvpn.png" alt="" height="56"><br>ExpressVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/surfshark.png" alt="" height="56"><br>Surfshark</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/cyberghost.png" alt="" height="56"><br>CyberGhost</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/pia.png" alt="" height="56"><br>PIA</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/windscribe.png" alt="" height="56"><br>Windscribe</td>
  </tr>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/ipvanish.png" alt="" height="56"><br>IPVanish</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/mullvad.png" alt="" height="56"><br>Mullvad</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/purevpn.png" alt="" height="56"><br>PureVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/vyprvpn.png" alt="" height="56"><br>VyprVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/hidemyass.png" alt="" height="56"><br>HideMyAss</td>
  </tr>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/vpnunlimited.png" alt="" height="56"><br>VPN&nbsp;Unlimited</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/privadovpn.png" alt="" height="56"><br>PrivadoVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/torguard.png" alt="" height="56"><br>TorGuard</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/privatevpn.png" alt="" height="56"><br>PrivateVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/fastestvpn.png" alt="" height="56"><br>FastestVPN</td>
  </tr>
  <tr>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/ivpn.png" alt="" height="56"><br>IVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/airvpn.png" alt="" height="56"><br>AirVPN</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/vpnac.png" alt="" height="56"><br>VPN.ac</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/vpnsecure.png" alt="" height="56"><br>VPNSecure.me</td>
    <td align="center" width="160"><img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/providers/slickvpn.png" alt="" height="56"><br>SlickVPN</td>
  </tr>
</table>

See [VPN provider research](docs/vpn-provider-research.md) for setup archetypes,
provider-specific constraints, and excluded providers.

<p align="center">
  <img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/webui.png" alt="anyhop Web UI dashboard" width="900">
  <br>
  <em>Web UI</em>
</p>

## Why anyhop

### For people

You already pay for a commercial VPN (or run your own WireGuard servers) — but a
VPN client connects to one location at a time. Switching countries means disconnecting, reconnecting, and
breaking whatever was using the old exit. Two locations at once is not on offer.

`anyhop` keeps several exits live simultaneously, from one provider or mixed across
providers and your own servers. Different traffic leaves through different VPN servers, decided by
anyhop's routing rules:

<p align="center">
  <img src="https://raw.githubusercontent.com/anyhop/anyhop/main/src/anyhop/assets/readme/why-anyhop.svg" alt="Three apps routed through anyhop to three different VPN exits at the same time" width="720">
</p>

### For programs

Every action the CLI performs is also a REST call, and each exit is a stable
`127.0.0.1:<port>` proxy. So another program can drive the whole lifecycle of
many VPN connections — create, probe, rotate, retire — on its own schedule,
with no human clicking a client. That is what makes proxy rotation across
regions, and reaching geofenced resources from wherever they are served,
something you can script.

It also ships as a container image ([`ghcr.io/anyhop/anyhop`](https://github.com/anyhop/anyhop/pkgs/container/anyhop))
so a compose stack can add it as one service and let sibling containers reach
the internet through whichever exit the rules pick.

You may also have heard of [gluetun](https://github.com/qdm12/gluetun) or
[vopono](https://github.com/jamesmcm/vopono) — [anyhop and
gluetun](docs/gluetun-comparison.md) and [anyhop and
vopono](docs/vopono-comparison.md) compare anyhop to each.

## What anyhop does

`anyhop` runs multiple VPN exits side by side, each its own local HTTP+SOCKS
proxy. One router entrypoint sends traffic by rule to an exit, straight out, or
nowhere at all — see [Rule-based routing](docs/routing.md). For a whole-machine
VPN through those same rules there is an optional **TUN mode** (`anyhop tun on`,
one-time privilege grant): [CLI reference](docs/cli-reference.md#anyhop-tun-onoffconfirm),
[runbook](docs/tun-runbook.md).

The runtime model — one `sing-box` process, state, ports, probes — is in
[How it works](docs/how-it-works.md). What is supported today is in
[Current status](docs/status.md).

## For AI Coding Agents

**[anyhop for agents](docs/for-agents.md)** — copy-paste to your coding agent to
teach them how to use anyhop. It carries the model, the facts that change how the
code is written, and links it can fetch on demand.

## Quick Start

For macOS + Linux: installs anyhop and its user-level login service

```bash
curl -LsSf https://github.com/anyhop/anyhop/releases/latest/download/install.sh | sh
```

Then add a VPN provider (use NordVPN as example) and create a connection ("channel").

```bash
anyhop providers add nordvpn      # will ask you for NordVPN token
anyhop channels add nordvpn --country "United States"
anyhop start
anyhop channels ls                # prints each channel's local proxy port
```

Homebrew, `uv`, `pipx`, Docker, the checksum-verified manual install, and the
uninstaller are all in **[Getting started](docs/getting-started.md)**; container
deployments are in **[Docker](docs/docker.md)**.

## Documentation

### Using anyhop

- **[Getting started](docs/getting-started.md)** — install, quick start,
  provider setup, everyday commands, channel enable/disable.
- **[Rule-based routing](docs/routing.md)** — the router entrypoint: rulesets,
  first-match priority, kill-switch, built-in LAN bypass.
- **[Web UI](docs/web-ui.md)** — the browser dashboard (`anyhop ui`): pages,
  sign-in, remote access over SSH.
- **[CLI reference](docs/cli-reference.md)** — every command, flag, and
  environment variable.

### Automating anyhop

- **[anyhop for agents](docs/for-agents.md)** — the entry point to hand a coding
  agent: model, minimal call set, failure modes, progressive links.
- **[REST API](docs/api.md)** — the `/api/v1` contract: everything the CLI can
  do, over HTTP with Bearer auth. Loopback by default; opt-in network exposure
  for compose siblings. Machine-readable spec:
  [openapi.yaml](docs/openapi.yaml).
- **[Declarative setup](docs/declarative-config.md)** and the
  **[bundle format](docs/bundle.md)** — the whole setup (providers, channels,
  rules) as one YAML file: backup/restore, startup config, secret indirection.

### Deploying anyhop

- **[Docker](docs/docker.md)** — image design, proxy hub, VPN gateway
  container (tun), trust boundaries.
- **[Docker Compose walkthrough](docs/docker-compose.md)** — bundle authoring,
  secrets, managing anyhop from a sibling container, day-2 operations,
  troubleshooting.
- **[TUN runbook](docs/tun-runbook.md)** — whole-machine capture: privilege
  models per platform, verification, rollback.

### Understanding anyhop

- **[How it works](docs/how-it-works.md)** — the runtime model: one sing-box,
  state, ports, probes.
- **[Current status](docs/status.md)** — supported providers and platforms,
  feature matrix, what is planned, and the non-goals.
- **[Security model](docs/security.md)** — trust boundaries, credential
  handling, Web UI/API hardening, fail-closed routing.
- **[VPN provider research](docs/vpn-provider-research.md)** — which providers
  can be supported next, and why some can't.
- **[anyhop and gluetun](docs/gluetun-comparison.md)** — how the two differ, and
  how to choose between them.
- **[anyhop and vopono](docs/vopono-comparison.md)** — request-level routing vs.
  per-process network-namespace isolation.

## Security and privacy

See the **[Security model](docs/security.md)**.

## License

[MITNC-1.0](https://github.com/anyhop/anyhop/blob/main/LICENSE) (MIT + NO CLAUDE) · Source-available. All rights are reserved against Anthropic, PBC and its affiliates for any use of this work, including training, evaluation and distillation; independent users may use anyhop with their own chosen tools (section 2(c)). See [LICENSE](https://github.com/anyhop/anyhop/blob/main/LICENSE) for the complete terms, [AI_POLICY.md](https://github.com/anyhop/anyhop/blob/main/AI_POLICY.md) for the AI use policy, and [THIRD_PARTY_NOTICES.md](https://github.com/anyhop/anyhop/blob/main/THIRD_PARTY_NOTICES.md) for third-party components.
