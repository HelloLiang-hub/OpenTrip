# OpenTrip 亲友测试版

和单人版使用不同的 Compose 项目名称、端口和卷。**不要在单人版原来的项目名下套用覆盖配置。** 新数据库从零开始，不自动导入任何本机历史。默认计划每天 3 次（北京时间），同账号只允许一个处理中任务，全站一个并行、最多八个未完成。TT 每人每天最多 30 条，停用会撤销会话。重启后已有行程、用量和账号保留；中断的生成显示失败，可重新提交，不在后台偷偷重新扣费。

## 仅在本机测试

需要支持 Compose `!override` 的 Docker Compose。用当前目录下的 `.env` 或独立维护的部署变量配置上游模型、地图和 Tavily，不要提交实际密钥。亲友版不启用旧小红书 Cookie、旧图片代理和用户偏好记忆。准备独立私密文件，不把加密钥匙放在数据卷、源码或备份目录内：

```sh
install -d -m 700 "$HOME/.config/opentrip"
(umask 077; set -C; python3 -c 'import secrets,base64;print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())' > "$HOME/.config/opentrip/club-local.key")
export OPENTRIP_CLUB_KEY_FILE="$HOME/.config/opentrip/club-local.key"
export OPENTRIP_CLUB_ORIGIN=http://127.0.0.1:7861
export OPENTRIP_CLUB_LOCAL_HTTP=1
docker compose -p opentrip-club -f docker-compose.yaml -f docker-compose.club.yaml up -d --build
docker compose -p opentrip-club -f docker-compose.yaml -f docker-compose.club.yaml exec trip-planner python -m backend.app.club.manage create-admin my_admin
```

已有密钥时跳过生成，不覆盖现有文件。初始管理员密码在终端隐藏输入，不放到命令行或聊天。打开 http://127.0.0.1:7861 登录，进「管理后台」，创建一次性邀请码。用独立浏览器或无痕窗口，验证普通账号只看自己的行程，不能打开别人的链接、管理功能或配置接口。

仅回环地址的临时测试：若初始化的是 `admin`，可显式设置 `OPENTRIP_CLUB_LOCAL_ADMIN_SHORT=1`，启动和重新创建本机容器时保持同一开关。该例外不会随业务数据自动启用，普通用户不受影响。服务器若有公开管理入口，不启用该开关，首次初始化用不同的长密码。

新邀请码以加密形式存入 SQLite，仅管理员能从记录中再次查看或复制。之前只保存过校验值的旧码不能恢复，但仍然按原有效期和剩余使用次数生效。数据库恢复时需要配套的私密密钥文件，勿将其和备份放在一起。

## 服务器部署时再做

1. 使用独立 `.env`、独立加密密钥文件和 `opentrip-club` 项目名。验证服务器能连模型、地图、Tavily，不复制本机行程数据。
2. 设置 `OPENTRIP_CLUB_ORIGIN=https://实际域名` 和 `OPENTRIP_CLUB_LOCAL_HTTP=0`。保持应用只监听本机，反向代理保留原始 Host、转发 WebSocket，API 请求体限制约 500 KiB，不对 /api 或会话响应做反向代理缓存。申请 HTTPS 和备案（如适用）后才开放亲友实际账号使用。没有 HTTPS 时只在 SSH 隧道等受保护的方式下使用 localhost 测试，不给公网开放应用端口。
3. 安全组只开实际需要的 HTTPS/HTTP 端口，SSH 限可信来源。高德 JS Key 是给浏览器使用的独立凭据，部署时设域名白名单；地图 Web 服务 Key 勿用 Vite 变量打包进页面。配置和行程正文不进公开日志。确认手机网络能登录、生成、看地图和导出。
4. 旧单人版无需启动到服务器。恢复演练完成后再发邀请码。

## 备份与恢复

管理员在线时也可用下方命令做一致的 SQLite 快照；不要直接复制运行中的数据库文件。把此命令纳入服务器的定时任务时，按需加密传到另一处并设置保留周期。

```sh
umask 077
c() { docker compose -p opentrip-club -f docker-compose.yaml -f docker-compose.club.yaml "$@"; }
stamp=$(date -u +%Y%m%dT%H%M%SZ)
c exec -T trip-planner python -m backend.app.club.manage backup "/tmp/opentrip-$stamp.db"
c cp "trip-planner:/tmp/opentrip-$stamp.db" "./opentrip-$stamp.db"
c exec -T trip-planner rm -f "/tmp/opentrip-$stamp.db"
```

如使用在线配置，另备份数据卷中的加密文件 `settings.enc`，把解密密钥单独保管。恢复时先停旧服务，使用**新测试卷**恢复数据库和配套密码文件，避免覆盖运行中的 SQLite WAL；验证历史、管理员权限和额度后再切换。生产应用备份含个人行程，应限制访问并安全存储。
