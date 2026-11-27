# Cloudflare 部署（⑦ 阶段）

**先确认再部署**：`wrangler whoami` 的账号就是部署目标——本机可能认证的是公司账号（环境变量 `CLOUDFLARE_API_TOKEN`）。把账号名报给用户、拿到明确同意后才执行部署；用户没要求部署就交付本地 `npm run dev`。误部了就 `wrangler delete` 干净撤掉。

纯静态产物走 **Workers static assets**（官方当前推荐，Pages 已是维护态）。模板自带的 `wrangler.jsonc` 已是最简完整配置，正常情况下不需要改：

```jsonc
{
  "name": "<slug>",                 // 即 workers.dev 子域名前缀
  "compatibility_date": "2026-07-15",  // 新项目可更新为当天日期；纯静态资产对此不敏感
  "assets": {
    "directory": "./dist",
    "not_found_handling": "single-page-application"
  }
}
```

纯前端游戏**不需要 `main` 字段**——那是要写 Worker 代码（API/后端逻辑）时才加的。localStorage 存档的游戏没有后端，也不要创建 D1/R2/KV 任何资源。

## 流程

```bash
npm run deploy        # = npm run build && wrangler deploy
```

成功后 wrangler 输出形如 `https://<slug>.<account>.workers.dev` 的 URL。冒烟验证：

```bash
curl -sI https://<slug>.<account>.workers.dev | head -1   # 期待 HTTP/2 200
```

然后必须在真实浏览器打开 URL 玩一局——部署产物和 dev server 的行为偶有差异（路径、缓存）。首次部署后短时间内可能遇到 523（DNS 传播中），等一分钟重试即可，不是配置错误。

## 兜底

**认证失败**（`Authentication error` / `10000`）：
1. 先 `wrangler whoami` 看当前身份。
2. 未认证时**提示用户**二选一，不要代做：设置 `CLOUDFLARE_API_TOKEN` 环境变量，或运行交互式 `wrangler login`（让用户在提示符输入 `! wrangler login` 自己跑）。

**name 冲突**（worker 已存在且不属于本项目）：改 `wrangler.jsonc` 的 `name`（如加后缀 `-game`）重新 deploy，不要覆盖别人的 worker。

**找不到 wrangler**：优先全局安装版；没有则 `npx wrangler deploy`，不必把 wrangler 加进项目依赖。
