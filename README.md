# cf-tunnel-node

GitHub Actions 托管的自续型 Cloudflare Tunnel 节点（public 仓库）。

## 组成

- `.github/workflows/node.yml`：自续式节点工作流。cloudflared 隧道 + sing-box 同时启动，单次保持约 5.5 小时，结束前调用 GitHub API 重新触发下一轮，保证节点不断线。
- `.github/workflows/keepalive.yml`：定时保活工作流。每 20 分钟检查 node 是否在跑，没有就补发；每天做一次 heartbeat commit，避免仓库 60 天无活动导致 schedule 被禁用。

## 节点信息

- 地址：`vpn.lumenbay.online`（走 Cloudflare 代理，443/TLS）
- 协议一：VLESS + WebSocket + TLS，path `/ws`，UUID 见 secret `VLESS_UUID`
- 协议二：Trojan + WebSocket + TLS，path `/tr`，账号 `ADMIN`，密码见 secret `TROJAN_PASSWORD`

## Cloudflare 隧道

- 隧道：cf-tunnel-node（fb224994-810e-407b-b55a-a87b532363ae）
- ingress：`vpn.lumenbay.online/tr` → 127.0.0.1:8081，`vpn.lumenbay.online/ws` → 127.0.0.1:8080，其余 404

## Secrets

`CF_TUNNEL_TOKEN` `VLESS_UUID` `TROJAN_PASSWORD` `GH_RENEW_TOKEN` `CF_API_TOKEN` `CF_ACCOUNT_ID` `CF_TUNNEL_ID`
