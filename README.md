# MoonTV 影视源订阅

默认订阅（完整版）

https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.json

将链接填入 MoonTV / LunaTV 的订阅栏。若应用使用 Base58，请复制下表的编码链接。无订阅栏时可备份原配置后导入 JSON。

| 版本 | JSON | Base58 |
|---|---|---|
| 完整版 | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.json) | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/moontv.txt) |
| 推荐版 | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/recommended.json) | [订阅](https://raw.githubusercontent.com/RookieRoll/moontv-family/main/dist/recommended.txt) |

[健康报告](dist/validation.json) · [最近 100 次发布](dist/history.json) · [运行记录](https://github.com/RookieRoll/moontv-family/actions/workflows/family.yml)

每天北京时间 03:37 计划检测。综合站可能包含成人影片，静态订阅无法逐片过滤。

<!-- health:start -->
## 影视源健康报告

北京时间 2026-12-25 10:26 更新 · [检测数据](dist/health.json)

| 全部接口 | 🟢 列表正常 | 🔴 列表异常 | 搜索通过 | 播放抽测通过 / 已测 | 平均可用率 |
|---:|---:|---:|---:|---:|---:|
| 97 | 92 | 5 | 89 | 18 / 89 | 94.1% |

🟢 通过　🔴 未通过　⚪ 未检测或无记录。近 7 天从左到右，最右为今天。

| 接口 | 资源名称 | 地址 | 搜索 | 播放抽测 | 成功 | 失败 | 可用率 | 近 7 天 |
|:---:|---|---|:---:|:---:|---:|---:|---:|:---:|
| 🟢 | 爱奇艺 | iqiyizyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🔴 | 豆瓣资源 | caiji.dbzy5.com | 🔴 | ⚪ | 0 | 5 | 0.0% | ⚪⚪⚪⚪⚪⚪🔴 |
| 🟢 | 茅台资源 | caiji.maotaizy.cc | 🔴 | ⚪ | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🔴 | 卧龙资源 | wolongzyw.com | 🔴 | ⚪ | 0 | 5 | 0.0% | ⚪⚪⚪⚪⚪⚪🔴 |
| 🟢 | iKun资源 | ikunzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 电影天堂 | caiji.dyttzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🔴 | 猫眼资源 | api.maoyanapi.top | 🔴 | ⚪ | 0 | 5 | 0.0% | ⚪⚪⚪⚪⚪⚪🔴 |
| 🟢 | 量子资源 | cj.lzcaiji.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360 资源 | 360zyzz.com | 🟢 | 🟢 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 极速资源 | jszyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 魔都资源 | www.mdzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 非凡资源 | api.ffzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 暴风资源 | bfzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 最大资源 | api.zuidapi.com | 🔴 | ⚪ | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 无尽资源 | api.wujinapi.me | 🔴 | ⚪ | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 新浪资源 | api.xinlangapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🔴 | 旺旺资源 | api.wwzy.tv | 🔴 | ⚪ | 0 | 5 | 0.0% | ⚪⚪⚪⚪⚪⚪🔴 |
| 🟢 | 速播资源 | subocaiji.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 金鹰点播 | jyzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🔴 | 飘零资源 | p2100.net | 🔴 | ⚪ | 0 | 5 | 0.0% | ⚪⚪⚪⚪⚪⚪🔴 |
| 🟢 | U酷影视 | api.ukuapi88.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 光速资源 | api.guangsuapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 红牛资源 | www.hongniuzy2.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 魔都动漫 | caiji.moduapi.cc | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 如意资源 | cj.rycjapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 豪华资源 | hhzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 百度云zy | pz.v88.qzz.io | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 艾旦影视 | pz.v88.qzz.io | 🟢 | 🔴 | 4 | 1 | 80.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | api.changzhang.tv | api.changzhang.tv | 🟢 | 🟢 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy.com | 360zy.com | 🟢 | 🟢 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | caiji.xgzyapi.com | caiji.xgzyapi.com | 🟢 | 🟢 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | cdn.dzzyapi.com | cdn.dzzyapi.com | 🟢 | 🟢 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy8.com | lzizy8.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | api.ukuapi.com | api.ukuapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | api.zeqaht.com | api.zeqaht.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | cj.ffzyapi.com | cj.ffzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | dd.jzcbed.xyz | dd.jzcbed.xyz | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | ffzy5.tv | ffzy5.tv | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | huyazy.net | huyazy.net | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jinyingzy.com | jinyingzy.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jyzyapi.com | jyzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | mdzyapi.com | mdzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | subocj.com | subocj.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.hongniuzy3.com | www.hongniuzy3.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.huyaapi.com | www.huyaapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | api.dyttcj.com | api.dyttcj.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | caiji.jjzyapi.com | caiji.jjzyapi.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | dyttzy5.tv | dyttzy5.tv | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | haohuazy.com | haohuazy.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | hongniuzy2.com | hongniuzy2.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.haohuazy.com | www.haohuazy.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.iqiyizyapi.com | www.iqiyizyapi.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.jisuziyuan.com | www.jisuziyuan.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | bycj.rytvapi.com | bycj.rytvapi.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | ffzy3.tv | ffzy3.tv | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | ffzy4.tv | ffzy4.tv | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jisuziyuan.com | jisuziyuan.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jisuzy.com | jisuzy.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jisuzy.tv | jisuzy.tv | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | jszyapicj.com | jszyapicj.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | qp.69mini.com | qp.69mini.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.cmov.cn | www.cmov.cn | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.moduzy.com | www.moduzy.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.suboziyuan.net | www.suboziyuan.net | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | xifanys.com | xifanys.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | ffzy.tv | ffzy.tv | 🟢 | 🔴 | 3 | 1 | 75.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | ffzy1.tv | ffzy1.tv | 🟢 | 🔴 | 3 | 1 | 75.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.ffzy.tv | www.ffzy.tv | 🟢 | 🔴 | 2 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.ikunzy.com | www.ikunzy.com | 🟢 | 🔴 | 2 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | app.bfzyapi.com | app.bfzyapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | bfzy2.tv | bfzy2.tv | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | apibfzy.com | apibfzy.com | 🟢 | 🔴 | 4 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | bf.xoxowin86cisyap.com | bf.xoxowin86cisyap.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | bfzy1.tv | bfzy1.tv | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | by.bfzyapi.com | by.bfzyapi.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy.net | lzizy.net | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy1.com | lzizy1.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy2.com | lzizy2.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy3.com | lzizy3.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy4.com | lzizy4.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzizy5.com | lzizy5.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | lzzyapi.com | lzzyapi.com | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | www.lzzy.tv | www.lzzy.tv | 🟢 | 🔴 | 3 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | cj.lziapi.com | cj.lziapi.com | 🟢 | 🔴 | 5 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy.net | 360zy.net | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy.tv | 360zy.tv | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy1.com | 360zy1.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy2.com | 360zy2.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy3.com | 360zy3.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy4.com | 360zy4.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy5.com | 360zy5.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy6.com | 360zy6.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy8.com | 360zy8.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | 360zy9.com | 360zy9.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | caiji.360zy.com | caiji.360zy.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | dzzy.com | dzzy.com | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |
| 🟢 | xiguazy.tv | xiguazy.tv | 🟢 | 🟢 | 1 | 0 | 100.0% | ⚪⚪⚪⚪⚪⚪🟢 |

接口以返回有效影片列表为准。成功、失败和可用率按历次列表检测统计，平均值按接口等权计算。每日趋势取当天最后一次列表检测。

搜索独立检测。播放抽测检查详情、HLS 清单和首个分片响应，不解码影片。结果反映 GitHub 运行环境，受网络和地区限制影响。
<!-- health:end -->
