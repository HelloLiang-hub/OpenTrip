<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="frontend/public/art/opentrip-wordmark-light.svg">
    <img src="frontend/public/art/opentrip-wordmark.svg" alt="OpenTrip" width="262" height="64">
  </picture>
</h1>

<p align="center">
  <strong>可自托管的 AI 旅行路书</strong><br>
  按天规划行程，在地图上核对路线，一键导出路书分享给同行的人。
</p>

<p align="center"><strong>简体中文</strong> · <a href="README_en.md">English</a></p>

<p align="center">
  <strong><a href="https://120.26.5.224:7861/intro">亲友版在线体验</a></strong><br>
  如需注册体验或有其他意向，请联系 <a href="mailto:15327550950@163.com">15327550950@163.com</a>
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp; <a href="#配置说明">配置说明</a> &nbsp;·&nbsp; <a href="#数据与密钥">数据与密钥</a> &nbsp;·&nbsp; <a href="#许可与致谢">许可与致谢</a>
</p>

## 从规划到出发

| 场景 | 功能 |
| --- | --- |
| 安排行程 | 按天查看景点、交通和天气，编辑景点说明与旅行备注。 |
| 核对路线 | 在地图上查看已核验的路线，点开单段交通，确认每天从哪里出发、在哪里结束。 |
| 了解目的地 | 查看预算明细（Beta）和知识图谱，向助手 TT 询问当前行程。 |
| 分享路书 | 选择一天或多天导出 PNG，可附每日路线图。配置公开的平台首页后，还能在图末添加二维码。 |

## 快速开始

安装 Git 和 Docker Compose，在终端执行以下命令。

```bash
git clone https://github.com/wangliangjava/OpenTrip.git
cd OpenTrip
cp -n .env.example .env
```

编辑根目录的 `.env`，按下方[配置说明](#配置说明)填写后启动服务。

```bash
docker compose up -d --build
```

打开 [OpenTrip](http://127.0.0.1:7860)，选择目的地和日期，生成第一份路书。开发者可访问 [API 文档](http://127.0.0.1:7860/docs)。

## 配置说明

高德 Web 服务和浏览器地图使用两种不同的 Key。

| 用途 | 配置项 | 填写内容 |
| --- | --- | --- |
| AI 规划 | `LLM_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL_ID` | 兼容 OpenAI 接口的服务地址、密钥和模型名 |
| 地点、天气与路线 | `VITE_AMAP_WEB_KEY` | 高德 Web 服务 Key，供后端调用 |
| 浏览器地图 | `VITE_AMAP_WEB_JS_KEY`、`VITE_AMAP_SECURITY_JS_CODE` | 高德 Web 端（JS API）Key 和配套安全密钥 |
| 公开网页攻略（可选） | `TAVILY_API_KEY` | 填写 Tavily Key，并将 `XHS_COOKIE` 留空 |

模型服务和高德 Web 服务也可在「运行配置」中填写。浏览器地图配置在构建时写入前端，修改后需重新执行上面的构建命令。排查启动问题可运行 `docker compose logs --tail=100`，停止服务用 `docker compose down`。

## 数据与密钥

- 默认仅监听本机。单人版的历史行程和运行配置由访问者共享，请勿直接暴露到公网。需要多人使用时，按[亲友版指南](docs/CLUB-DEPLOY.md)配置邀请码、独立数据卷和管理员后台。
- 运行配置保存在 Docker 数据卷中。升级时保留数据卷和本地 `.env`，避免使用 `docker compose down -v`。
- 仅提交 `.env.example` 模板。浏览器可以读取打包进前端的地图配置，请限制允许访问的域名，避免在前端填写后端凭据。
- 如使用小红书检索，请在本机配置 `XHS_COOKIE`，需要时通过环境变量 `XHS_B1` 提供本地存储中的 b1 值。来源优先级见[攻略检索说明](docs/TRAVEL-SEARCH.md)。

## 许可与致谢

OpenTrip 基于 [TripStar](https://github.com/1sdv/TripStar) 修改，采用 [GPL-2.0](LICENSE) 许可证。详见[源码来源与版权声明](NOTICE.md)和[图片署名](docs/PHOTO-CREDITS.md)。
