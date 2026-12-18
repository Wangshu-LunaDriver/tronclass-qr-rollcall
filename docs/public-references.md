# 公开资料对照

本仓库最初只根据历史照片做黑盒解码，曾把两个 base36 编号误写成“语义未确认的短字段”。补充检索后找到以下公开资料，它们已经解析过同一套 TronClass 扫码载荷。这里记录出处、结论，以及与本仓库七枚样例的交叉核对。

## 1. 公开解析实现

- 仓库：[gaojunran/tronclass-signin-api-cqupt](https://github.com/gaojunran/tronclass-signin-api-cqupt)
- 文件：[src/utils/parse.ts](https://github.com/gaojunran/tronclass-signin-api-cqupt/blob/main/src/utils/parse.ts)，函数 `parseSignQrCode`
- 观察版本：`main` 分支，仓库元数据 `pushed_at` 为 2026-11-04；文件内测试串以 `/j?p=0~` 开头。

它给出的解码规则：

- 以 `!` 分隔各字段，每段以第一个 `~` 分隔键和值。
- 键名是 base36 下标的紧凑写法：`0=courseId`、`1=activityId`、`2=activityType`、`3=data`、`4=rollcallId`、`5=groupSetId`、`6=accessCode`、`7=action`、`8=enableGroupRollcall`、`9=createUser`、`a=joinCourse`。
- 值以 `0x10`（DLE）开头时，后面是 base36 数值（可含 `.` 表示小数段）。其他控制字符用于布尔值、枚举或转义。
- 本仓库样例只出现三个业务部分：开头的 `courseId`、键 `3` 的 `data`、键 `4` 的 `rollcallId`；没有其他可选字段。

注意：该实现输出字典时第一段保留字面键 `/j?p=0`（其值是 base36 数值）；要得到业务字段名 `courseId`，是结合下面报告里的字段映射与教师端课程号核对结果。

## 2. 公开安全评估报告

- 仓库：[CPotatoShreds/xuezaicy-rollcall](https://github.com/CPotatoShreds/xuezaicy-rollcall)
- 文件：[docs/qr-rollcall-security-report.md](https://github.com/CPotatoShreds/xuezaicy-rollcall/blob/main/docs/qr-rollcall-security-report.md)
- 报告日期：2026-09-20；2026-09-21 补充“二维码内容结构（已实测验证）”。评估对象为学在重邮（CQUPT）的 TronClass 部署，方法是本人账号一次扫码的 HAR 被动分析加离线检查，不是厂商文档，也未在本仓库独立复现其服务端结论。

报告写明的结构与本仓库七枚完全一致：

```text
/j?p=0~\x10<base36 courseId>!3~<10位秒级时间戳><32位十六进制>!4~\x10<base36 rollcallId>
```

报告给出的例子解码为：

- `courseId=119836`，与该部署教师端地址栏的课程号一致；
- `rollcallId=867175`，是这次点名的 ID；
- `data` 是真正提交给二维码签到接口的签到凭据，共 42 字符：前 10 位是 Unix 秒级时间戳，后 32 位十六进制是随每轮变化的尾段。
- 报告测试了尾段与时间戳、课程 ID 的常见 md5/sha1/sha256 弱派生组合，均不匹配；认为它更可能是服务端随机 nonce 或带密钥的 MAC，离线伪造不可行。生成公式未公开。

## 3. 与本仓库七枚样例的交叉核对

按公开规则把 `\x10` 后面的 base36 转十进制：

| 样例 | courseId（base36 → 十进制） | rollcallId（base36 → 十进制） | data 时间（UTC+8） |
|---|---|---|---|
| `sample-01` | `30r8` → 140948 | `ev58` → 693548 | 2026-06-05 14:02:51 |
| `sample-02` | `2y18` → 137420 | `ewgt` → 695261 | 2026-06-09 14:02:06 |
| `sample-03` | `39jn` → 152339 | `fy65` → 744125 | 2026-11-18 07:59:52 |
| `sample-04` | `39jn` → 152339 | `fy65` → 744125 | 2026-11-18 08:00:22 |
| `sample-05` | `34lw` → 145940 | `fyan` → 744287 | 2026-11-18 09:42:35 |
| `sample-06` | `39jn` → 152339 | `g6i2` → 754922 | 2026-12-02 08:01:22 |
| `sample-07` | `34qw` → 146120 | `gck8` → 762776 | 2026-12-14 08:40:42 |

交叉核对结果：

- 六月的 `rollcallId` 是 69 万级，十二月是 76 万级，随时间递增，与 TronClass 签到 ID 的形态一致；本机 2026-12-17 实际收到的二维码签到原始 `rollcall_id` 是 `765620`，也在同一量级与递增趋势上。
- `sample-03`、`sample-04` 的 `courseId` 与 `rollcallId` 完全相同，`data` 时间相差 30 秒、尾段几乎全变；这正好符合“同一场点名每轮换一张码”的行为，而不是随机短盐。
- `sample-06` 的 `courseId` 仍为 `152339`，`rollcallId` 却是更大的新值 `754922`，符合“同一门课的另一场点名使用新 rollcallId”。
- 因此公开规则不是勉强套用：三个业务字段、数值形态、同场关系和 ID 随时间增长全部对得上。

## 4. 仍然没有公开说明的部分

- `data` 后 32 位十六进制的具体生成算法、是否含密钥、是 nonce 还是 MAC/密文的一部分。
- 服务端是否以及如何校验 `data` 与 `courseId`、`rollcallId`、账号、课堂场次或地理位置的绑定关系。公开报告只基于客户端流量和离线分析，没有服务端源码。
- USST 当前部署是否在所有签到类型上逐字节采用同一编码。本仓库的七枚历史样例与公开格式一致，但这不等于平台承诺永不调整。

## 5. 另一类公开记录：接口权限

- [HITCON ZeroDay ZD-2026-00839](https://zeroday.hitcon.org/vulnerability/ZD-2026-00839) 描述 TronClass 多支 API 只验证登录、不验证资源归属，其中列出 `/api/course/{courseId}/rollcall/{rollcallId}/qr_code`。这是其他环境披露的权限问题，不是载荷格式解析；本机对 USST 的历史已结束二维码记录请求该路径得到 HTTP 403，未据此推断所有租户或所有时段。
