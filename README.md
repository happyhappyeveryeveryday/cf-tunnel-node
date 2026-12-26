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

## 状态页（GitHub Pages）

- `docs/index.html`：状态页，竖条表示最近 288 次（约 48 小时）的上报，绿色全部可达、黄色部分不可达、红色为上报中断（页面按最近一次上报时间判断）、灰色无数据，下方还有实例续期的倒计时。
- `docs/data.json`：上报数据，由 `status/probe.py` 写入。
- 上报在 `node.yml` 的 `Run node` 步骤内部每 10 分钟跑一次，探针走的就是节点自身网络，结果直接提交回仓库。
