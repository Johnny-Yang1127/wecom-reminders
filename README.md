# 企业微信群机器人 + GitHub Actions 云端定时提醒

## 工作原理
- `reminders.json` 存所有提醒（时间 + 内容）。
- GitHub Actions 每 5 分钟跑一次 `check_reminders.py`，发现到点的提醒就 POST 到企业微信群机器人 Webhook。
- 发送成功后把该条标记为 `sent`，不会重复发送。
- 全程在 GitHub 云端执行，**电脑关机也能收到**。

## 一次性配置（约 3 分钟）

### 1. 拿到企业微信群机器人 Webhook
1. 手机/电脑企业微信 → 新建一个只有自己的群（拉一个同事再移除，或拉自己的小号）。
2. 群右上角 → 群机器人 → 添加机器人 → 新创建一个 → 复制 **Webhook 地址**（形如 `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxx`）。

### 2. 建 GitHub 仓库并上传文件
1. 打开 https://github.com/new ，仓库名 `wecom-reminders`，选 **Private**，创建。
2. 把本文件夹里的三个文件按原目录结构上传：
   - `reminders.json`
   - `check_reminders.py`
   - `.github/workflows/remind.yml`
   （在 GitHub 页面 "uploading an existing file" 直接拖整个文件夹也可以）

### 3. 配置 Secret
仓库 → Settings → Secrets and variables → Actions → New repository secret
- Name: `WECOM_WEBHOOK`
- Value: 第 1 步复制的 Webhook 地址

### 4. 测试
仓库 → Actions → wecom-reminders → Run workflow。
先在 `reminders.json` 里加一条 1 分钟后的提醒测试，例如：
```json
[{"id":"test1","at":"2026-12-24T15:00:00+08:00","text":"测试提醒","sent":false}]
```

## 添加提醒
往 `reminders.json` 里加一条即可，`at` 用带时区的 ISO 时间：
```json
{"id":"r1","at":"2026-12-25T09:00:00+08:00","text":"上午 9 点开会","sent":false}
```

## 注意
- GitHub Actions 的 cron 最小间隔 5 分钟，实际触发可能有 1–10 分钟延迟，不适合精确到分钟的场景。
- 仓库 60 天无提交会被自动停用 schedule，重新启用即可（或偶尔手动 Run workflow 一次）。
