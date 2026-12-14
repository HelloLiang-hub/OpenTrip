# 攻略检索来源

- 当前生效的小红书 Cookie 非空时，沿用原有景点检索。Cookie 失效或原检索失败时，不尝试 Tavily。
- Cookie 留空且配置 `TAVILY_API_KEY` 时，提交规划表单就会按城市调用 Tavily Search 的 `basic` 模式，同一次规划中的同一城市最多调用一次，每次最多取六条网页摘要。只向 Tavily 发送城市名称和固定攻略关键词，不附带酒店、日期、个人偏好或其他凭据。
- Tavily 网页资料交给原规划助手参考，不替换天气、酒店和地图核验。不把网页摘要当实时核验结果；配置错误、超时、限流和无可用结果会在规划页提示，不会回退到其他来源。

## 配置

在「运行配置 → 攻略检索」填写 Tavily API Key，保存后下一次生成即生效，无需重启。密钥不会回显，已配置时留空表示保留。Docker 部署会将运行配置写到数据卷中。

也可以在 Docker 项目根目录的 `.env`（直接启动后端时为 `backend/.env`）配置：

```dotenv
XHS_COOKIE=
TAVILY_API_KEY=在本机填写你的密钥
```

不要把密钥写在 Vite 变量、提交到 Git 或发到聊天中。若「运行配置」已保存小红书 Cookie，它会覆盖 `.env`，切换前请确认生效的 Cookie 确实为空。

首次升级代码需要 `docker compose up -d --build trip-planner`；已构建最新版之后，仅修改 `.env`，运行 `docker compose up -d --force-recreate trip-planner` 即可，不需要重新构建。

[Tavily Search 官方接口](https://docs.tavily.com/documentation/api-reference/endpoint/search)

从旧版 Docker 升级时，如果运行配置已保存在旧容器的 `/app/backend/runtime_settings.json`，请在重建容器前迁移到卷中的 `/app/backend/data/runtime_settings.json`，并限制文件权限。无旧配置则无需迁移。
