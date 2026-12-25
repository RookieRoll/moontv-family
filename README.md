# MoonTV 影视源订阅

默认订阅（合并版）

https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.json

将链接填入 MoonTV / LunaTV 的订阅栏。若应用使用 Base58，请复制下表的编码链接。无订阅栏时可备份原配置后导入 JSON。

| 版本 | JSON | Base58 |
|---|---|---|
| 上游全量加增补 | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.json) | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.txt) |
| 播放抽测通过 | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/recommended.json) | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/recommended.txt) |

[健康报告](dist/validation.json) · [最近 100 次发布](dist/history.json) · [运行记录](https://github.com/RookieRoll/moontv-family/actions/workflows/family.yml)

## 合并规则

以 [hafrey1/LunaTV-config](https://github.com/hafrey1/LunaTV-config) 的 [jin18.txt](https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.txt) 为底本。保留上游配置、源键、名称、接口和详情地址，包括原有 HTTP 及转发地址。上游同键更新以最新内容为准，消失的键继续保留。出现风险标记或读取异常时暂停发布。检测不通过不会删除上游源。合并版的 full、merged 为相同内容的兼容别名。

仅对新增来源做准入筛选。按地址去重，检查常规分类、搜索、详情及播放地址，键名冲突时为新增源另取键名。推荐版再检查 HLS 清单与首分片响应，并对同名同编号样本去重。抽测不包含媒体解码。检测时尝试将 HTTP 升级为 HTTPS，已知转发地址按原站抽测，因此检测状态不代表转发服务的可用性。

北京时间每天 03:37 计划同步参考源和复测，周六另查公开清单和 GitHub。报告中 retained 是保留数，added 是增补数，merged 是合计，recommended 是推荐数。历史中的早期报告采用旧版字段。

排除识别出的成人专站，保留综合站，静态订阅无法逐片过滤。请仅使用有权访问的内容。根目录旧代理文件和旧版 MoonTV-family 文件仅作历史留存。
