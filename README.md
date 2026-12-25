# MoonTV 影视源订阅

复制下方地址到 MoonTV 的配置订阅栏，保存并刷新。没有订阅栏时，可打开链接复制 JSON，备份原配置后在配置文件编辑页导入。

https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.json

[查看源列表](dist/moontv.json) · [检测报告](dist/validation.json) · [运行记录](https://github.com/RookieRoll/moontv-family/actions/workflows/family.yml)

订阅使用直连 HTTPS 接口，无需本机程序。只排除识别出的成人专站，保留综合站。静态配置不限制搜索片名，无法过滤站内单片或广告。请仅使用有权访问的内容。

## 更新方式

- 北京时间每天 03:37 计划验证已发布和初始源。周六加查公开清单及 GitHub 仓库。手动运行和代码变更也会收集。
- 按接口地址去重，通过来源标记、站名、域名、常规分类和样本检测筛选。按顺序尝试哪吒、西游记、流浪地球，抽查详情、HLS 清单和首分片响应。样片同名同编号按重复处理。抽查未解码媒体，不能保证所有地区或片目可播放。
- 无有效收集清单、无通过源或通过数不足上版一半时，不覆盖订阅。报告中的 SHA-256 对应订阅文件。工作流只更新上述两个 JSON。
- 原有 start.cmd、family.py、片名表、旧说明和 MoonTV-family 文件仅作历史留存，勿使用旧代理配置。自动化只需 refresh.py、sources.json、测试和工作流。
