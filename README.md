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
  <a href="#核心功能">核心功能</a> &nbsp;·&nbsp; <a href="#技术架构">技术架构</a> &nbsp;·&nbsp; <a href="#版本进展与后续计划">版本进展与后续计划</a> &nbsp;·&nbsp; <a href="#快速开始">快速开始</a> &nbsp;·&nbsp; <a href="#配置说明">配置说明</a>
</p>

## 核心功能

### 行程概览

展开任意一天，就能沿着时间线从酒店读到最后一站。比如准备上午参观博物馆、下午去海边，可以先看建议停留多久，再看两站之间要花多少时间，判断午饭和换乘是否来得及。

- **按天读路书**。封面汇总城市顺序、日期、天数和景点数。每天单独展开，跨城当天会标记「换城日」，方便确认当晚住在哪座城市。
- **把交通放回行程里**。景点卡片列出计划到达时间、建议停留时长和预约提醒。相邻站点之间穿插交通方式与已核验的预计耗时，衔接过紧时标出「时间偏紧」。
- **补上自己的安排**。查看当日餐饮、酒店推荐理由和人均消费参考。可以修改单个景点的说明，也可以把集合地点、订票提醒写进整趟旅行共用的备注。
- **从文字跳到地图**。点「查看路线」直接定位到相应路段，或打开当天地图看完整动线。确定安排后，选择一天或多天导出 PNG，可附每日路线图。

### 景点地图

地图和当日路线列表联动。选中一站，就能看到从上一站怎么到这里；切回「查看全天」，可以检查一天里有没有来回折返。

| 想确认什么 | 在地图上怎么做 |
| --- | --- |
| 这段路怎么走？ | 查看步行、公交地铁或驾车路段的距离和预计用时。有换乘信息时可展开逐步查看，也可跳转高德导航。 |
| 同名景点选对了吗？ | 查看匹配到的地点，使用「更换定位」手动选择。未定位的站点可单独重试，也可以重新核验当天路线。 |
| 换了酒店怎么办？ | 选择酒店或分别指定起点、终点，可将设置应用到同城其他日期。换城日只把新酒店作为当晚住宿。 |
| 下车后去哪里吃饭？ | 在站点旁点「查周边」，按餐饮、停车场或公交地铁筛选，查看距离并在地图上定位。 |

未核验的路段会明确标注。即使底图加载失败，仍可通过已有坐标查看路线示意。

### 更多旅行工具

- **攻略检索**。可选小红书或 Tavily 公开网页检索，为规划提供目的地资料。[查看来源与优先级](docs/TRAVEL-SEARCH.md)
- **预算与天气**。展开预算分类查看逐项估算，按日期查看天气、温度区间和风力。天气信息来自规划时的查询。
- **知识图谱与 TT 助手**。按天浏览景点关系，或围绕当前路书提问，例如「第二天哪些景点需要预约？」

## 技术架构

当前 `main` 分支采用 Vue 3 前端与 FastAPI 后端。Docker 构建时由 Vite 打包前端，运行时由 FastAPI 同时提供页面和接口。

```mermaid
flowchart TD
    UI["Vue 3 · TypeScript"] <-->|HTTP / WebSocket| API["FastAPI · Pydantic"]
    API --> Planner["HelloAgents 多智能体规划"]
    Planner --> Model["OpenAI 兼容模型"]
    Planner --> Search["攻略检索 · 天气 · 酒店"]
    Planner --> Maps["地点匹配与路线核验"]
    API --> Maps
    API --> Data["单人版 JSON / 亲友版 SQLite"]
```

| 模块 | 职责与源码入口 |
| --- | --- |
| 前端交互 | [Result.vue](frontend/src/views/Result.vue) 管理日期和视图切换，[TripStory.vue](frontend/src/components/TripStory.vue) 渲染每日时间线，[MapRouteHop.vue](frontend/src/components/MapRouteHop.vue) 展示交通分段。 |
| 任务与接口 | [trip.py](backend/app/api/routes/trip.py) 接收规划请求，提供 WebSocket 进度推送和任务状态查询。备注编辑、起终点修改和单日路线核验都有独立接口。 |
| 智能体协作 | [MultiAgentTripPlanner](backend/app/agents/trip_planner_agent.py) 协调天气查询、酒店推荐和行程规划，结合攻略资料生成按天组织的行程。 |
| 地图与存储 | [地图服务](backend/app/services/map_dispatcher.py) 负责分发地图请求。单人版以 JSON 保存行程任务，亲友版通过 [SQLite 存储层](backend/app/club/store.py) 管理用户与行程。 |

## 版本进展与后续计划

### OpenTrip 2.0 · 开发中

**当前仓库提供的是现行版本，尚未包含 OpenTrip 2.0。** 我们正在对项目进行整体重构，采用 **LangChain + LangGraph** 重新设计核心智能体架构，目标是让智能体根据旅行需求自主拆解任务、选择工具，并根据查询结果调整行程。

本轮重构重点改进三个环节。

- **酒店选择**。结合每日路线和跨城安排，比较不同住宿区域的通勤成本。
- **攻略检索**。围绕具体行程查找目的地资料，提取与游览顺序、预约和时间安排有关的信息。
- **美食规划**。结合用餐时段与景点位置，优先推荐顺路的餐饮选择。

### 下一步 · Deep Agents 深度规划

计划引入 **Deep Agents**，让复杂行程可以分步研究、比较方案，再根据限制条件反复检查。例如规划一次多城亲子游时，先拆分每天的游览任务，再比较不同住宿区域的通勤时间，最后检查预约时段、用餐和换城交通能否衔接。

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
