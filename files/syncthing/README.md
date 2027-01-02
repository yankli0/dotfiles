# Optional private Syncthing HTTPS

Run these steps on the machine hosting Syncthing as the user running the
service. Keep the GUI on HTTP at `127.0.0.1:8384`, enable host checks and
set a username and password. Never open the GUI port in firewalld.

## Existing installations

The former `syncthing-web` task no longer manages the user service, Caddyfile
or Tailscale route. Check the installed unit and routes before changing them.

```sh
systemctl --user cat syncthing-proxy.service
sudo tailscale serve status --json
sudo tailscale funnel status
```

The previous defaults were HTTPS port 8384 and a root proxy to
`http://127.0.0.1:18384`. Check for custom ports. If the private route,
unit and Caddyfile match the files here and pass the checks below, keep
them in place. You now maintain them manually.

To retire access or replace an unsafe configuration, remove the route first.
Use the following commands only if the HTTPS listener belongs exclusively
to this proxy. For a shared listener, remove only the Syncthing handler.
Never reset Serve or remove another application's routes.

```sh
sudo tailscale serve --https=8384 off
sudo tailscale serve status
systemctl --user disable --now syncthing-proxy.service
```

Keep your Syncthing data and configuration. Back up any customized proxy
files before replacing them. If Funnel is enabled, remove public exposure
before proceeding.

## Install the proxy

From the repository root, after configuring Syncthing and signing in to
Tailscale, install the [Caddyfile](Caddyfile) and [user unit](syncthing-proxy.service).
Caddy binds only to loopback, restricts the Host header to tailnet names and
checks authentication before forwarding each request. Keep these protections
even after the initial setup.

```sh
sudo dnf install caddy
install -Dm644 files/syncthing/Caddyfile ~/.config/syncthing-proxy/Caddyfile
install -Dm644 files/syncthing/syncthing-proxy.service ~/.config/systemd/user/syncthing-proxy.service
systemctl --user daemon-reload
systemctl --user enable --now syncthing-proxy.service
```

For operation after logout, enable lingering for this user if needed.
Server deployments already do this.

## Verify before publishing

In a fresh private browser window, check that the GUI requires login.
From the host, manually check the proxy without credentials.

```sh
curl -q --noproxy '*' -i -H 'Host: check.tailnet.ts.net:8384' http://127.0.0.1:18384/meta.js
sudo tailscale serve status --json
sudo tailscale funnel status
```

Proceed only with HTTP 401 or 403, no Funnel exposure and an unused HTTPS
port 8384. A 503 means Caddy blocked the request. Fix the GUI configuration
before continuing. Never point Serve directly at the GUI.

```sh
sudo tailscale serve --bg --https=8384 http://127.0.0.1:18384
sudo tailscale serve status
```

Open the reported HTTPS URL from another authorized tailnet device in a
private browser window. Confirm that login is required. Remove the route
before disabling authentication or changing the proxy.
