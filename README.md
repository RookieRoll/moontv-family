# MoonTV 家庭点播

本项目是 MoonTV 的本地过滤程序。使用 Python 3.10 或以上版本，无需安装第三方依赖。

1. 在运行 MoonTV 的同一台电脑上双击 start.cmd，保持窗口打开。
2. 备份 MoonTV 当前配置，按 [使用说明](使用说明.txt) 替换 api_site，停用其他未过滤的来源。
3. 搜索“哪吒”验证结果。按 Ctrl+C 停止程序。

## 自动更新

[查看运行记录](https://github.com/RookieRoll/moontv-family/actions/workflows/family.yml) · [最新整包](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/MoonTV-family.zip) · [配套配置](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/MoonTV-family.json) · [检测报告](dist/report.json)

首次发布成功后以上文件可用。更新时解压新版整包到新目录，停用旧程序，再启动新版并同步替换 MoonTV 的 api_site。不要单独更新配置。根目录保留初始样例，自动发布只更新 dist。自定义片单请先备份。

北京时间每天 03:37 计划验证上版和初始源，周六同时收集公开清单并搜索 GitHub 上的 LibreTV 源仓库。主分支代码更新和手动运行也执行收集。若需手动更新，在 Actions 的 MoonTV family 页面选择 main 运行。

候选按地址去重，排除标记为成人的来源。检查常规分类、白名单样片搜索与详情、HLS 清单和首分片 HEAD 响应。样片同名同编号按重复处理，无法代表全库可用性。网络故障和地区差异可能导致漏收。未下载或解码媒体。

收集时无有效清单、通过数为零或不足上版一半时停止发布。失败详情见运行日志。成功时一次提交发布配置、过滤程序压缩包和含 SHA-256 的报告。工作流不修改片名白名单。

## 配置

- MoonTV-family.json 供 MoonTV 使用，指向本机 127.0.0.1 的 18765 端口。
- sources.json 仅供 family.py 读取，直接导入会绕过过滤。
- titles.json 按片名和年份放行。修改后重启程序。

## 使用限制

只处理经由本程序的搜索和详情请求。节目内容、广告及外部推荐不在过滤范围内。Docker 和远程部署无法直接使用本机地址。

[检测报告](检测报告.txt) 记录原交付包的抽测结果。上游可用性可能变化。
