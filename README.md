# 畅课 / TronClass 签到二维码与平台接口研究笔记

> 非官方研究笔记 · 含历史样例清晰重建版与全零占位模板

课堂大屏上的畅课（TronClass）签到二维码，扫出来到底是什么？这个仓库公开了 **7 枚历史二维码样本的清晰重建版**及完整解码字段，并给出它们共用的 65 字节载荷格式、全零占位模板、结构示意图和安全性分析。字段语义已经与公开的扫码解析实现和安全评估报告交叉核对。

除了二维码载荷结构，这里也记录对畅课学生端接口的只读核对：[平台接口清单与本地接入情况](docs/api-inventory.md)（2026-12-17）。

> [!IMPORTANT]
> 仓库里有两类二维码图片：`samples/` 是 **7 枚真实但已失效的历史令牌**的清晰重建版，只供研究；`assets/rollcall-qr-template-zero.png` 是**全零占位模板**，只是可以正常解码的格式占位码。两类都不能用于现在的签到。仓库只做格式观察和教学示意，不包含密钥推导、伪造、爆破或绕过考勤的代码。

## 一张图看懂

![签到码载荷的共用结构：全零占位模板](assets/rollcall-qr-shared-structure.png)

## 历史样例清晰重建版

[`samples/`](samples/README.md) 公开了七枚历史课堂签到二维码的清晰重建版：逐枚从原始课堂照片解码出 65 字节完整载荷，再用统一的 Version 4 / M、掩码 2、每模块 16 px 重新编码为 656 × 656 PNG，并用解码器回读确认与原照片载荷逐字节一致。原始手机照片不公开。编号按二维码载荷里的时间从早到晚排列。

> [!WARNING]
> 以下都是过去已经结束的签到轮次留下的历史令牌，早已被轮换或失效，仅用于格式研究和校验，不能用于签到。

| 编号 | data 时间（UTC+8） | courseId（base36 → 十进制） | rollcallId（base36 → 十进制） | data 尾段（32 位十六进制） | 清晰版 |
|---|---|---|---|---|---|
| `sample-01` | 2026-06-05 14:02:51 | `30r8` → `140948` | `ev58` → `693548` | `1feb207eeda9205cfbcfd931bf594e0a` | [PNG](samples/sample-01.png) |
| `sample-02` | 2026-06-09 14:02:06 | `2y18` → `137420` | `ewgt` → `695261` | `7f80e21b6bee4e1025bf9e7fd28faf3d` | [PNG](samples/sample-02.png) |
| `sample-03` | 2026-11-18 07:59:52 | `39jn` → `152339` | `fy65` → `744125` | `626479efef8474a0bb53e3560d534edc` | [PNG](samples/sample-03.png) |
| `sample-04` | 2026-11-18 08:00:22 | `39jn` → `152339` | `fy65` → `744125` | `cc8bfa326c2ddf332cb91d0453de6d7c` | [PNG](samples/sample-04.png) |
| `sample-05` | 2026-11-18 09:42:35 | `34lw` → `145940` | `fyan` → `744287` | `efc2ea7ad1707cb09a28ebb065c0d43c` | [PNG](samples/sample-05.png) |
| `sample-06` | 2026-12-02 08:01:22 | `39jn` → `152339` | `g6i2` → `754922` | `d0533b78546b896f70dd9dfc06f70310` | [PNG](samples/sample-06.png) |
| `sample-07` | 2026-12-14 08:40:42 | `34qw` → `146120` | `gck8` → `762776` | `834931be4e48126b84ff1d7cb607e748` | [PNG](samples/sample-07.png) |

![历史样例 sample-01 清晰重建版](samples/sample-01.png)

七张清晰版和完整字节清单见 [samples/README.md](samples/README.md)，可运行 `python tools/verify_samples.py` 逐枚离线校验。

## 快速开始

### 65 字节全零占位模板

```text
/j?p=0~ [0x10] 0000 !3~ 0000000000 00000000000000000000000000000000 !4~ [0x10] 0000
```

- `[0x10]` 是一个不可打印的控制字节，不是四个字符 `0x10`。
- 空格和方括号只是帮助阅读的分组符号，实际载荷中不存在这些分隔空格。
- 这是一个 65 字节的模板；courseId、rollcallId、data 时间戳与尾段全部用 0 占位。

### 占位码预览

![全零占位模板二维码](assets/rollcall-qr-template-zero.png)

仓库中的 [全零模板二维码](assets/rollcall-qr-template-zero.png) 是真实可解码的二维码：

| 项目 | 值 |
|---|---|
| 外层符号 | QR Code |
| 版本 / 尺寸 | Version 4，33 × 33 模块 |
| 纠错级别 | M |
| 掩码 | 0（占位码自己的编码参数，不是格式的一部分） |
| 编码内容 | 上面的 65 字节全零占位载荷 |
| 本地回读 | 有效 QR，解出 65 字节，与模板逐字节一致 |
| 签到可用性 | **无效**。平台需要真实签发的动态内容，全零占位不是有效签到码 |

## 共用结构

对 7 枚历史样本解码，并结合公开的解析实现与安全评估报告，65 字节载荷结构为：

```text
/j?p=0~ [0x10] <courseId base36 4位> !3~ <10位Unix秒级时间戳><32位小写十六进制 data 尾段> !4~ [0x10] <rollcallId base36 4位>
```

| 字节偏移（从 0 起） | 长度 | 字段 | 样例中的形态 | 全零占位 |
|---|---:|---|---|---|
| `0–6` | 7 | 固定前缀 | ASCII `/j?p=0~` | `/j?p=0~` |
| `7` | 1 | 数值标记 A | `0x10`（DLE） | `0x10` |
| `8–11` | 4 | `courseId`（base36 整数） | 数字、小写字母，例 `30r8` 表示 140948 | `0000` |
| `12–14` | 3 | 固定分隔符 A | ASCII `!3~` | `!3~` |
| `15–24` | 10 | `data` 的 Unix 时间戳 | 10 位十进制 ASCII，秒级 | `0000000000` |
| `25–56` | 32 | `data` 尾段 | 32 位小写十六进制 = 16 字节 = 128 bit | 32 个 `0` |
| `57–59` | 3 | 固定分隔符 B | ASCII `!4~` | `!4~` |
| `60` | 1 | 数值标记 B | `0x10`（DLE） | `0x10` |
| `61–64` | 4 | `rollcallId`（base36 整数） | 数字、小写字母，例 `ev58` 表示 693548 | `0000` |

- **固定 15 字节**：固定前缀 7 + 两个 `0x10` 控制字节 2 + 固定分隔符 `!3~` / `!4~` 共 6。
- **可变 50 字节**：4 位 courseId + 10 位时间戳 + 32 位 data 尾段 + 4 位 rollcallId。
- `15 + 50 = 65` 字节。

时间戳占位 `0000000000` 表示 Unix epoch `0`，即 `1970-01-01 08:00:00 UTC+8`。全零模板里的 `courseId=0`、`rollcallId=0`、全零 data 都不是平台会签发的有效值。

## 字段语义：公开资料已经解析过

公开的 [TronClass 扫码解析实现](https://github.com/gaojunran/tronclass-signin-api-cqupt/blob/main/src/utils/parse.ts) 和 [学在重邮二维码签到安全评估报告](https://github.com/CPotatoShreds/xuezaicy-rollcall/blob/main/docs/qr-rollcall-security-report.md) 说明了这套紧凑编码：`!` 分隔字段，`~` 分隔键和值，`` 开头的值是 base36 数字；键 `3` 是 `data`，键 `4` 是 `rollcallId`，第一段的数值是 `courseId`。键表还定义了 `activityId`、`activityType`、`groupSetId`、`accessCode`、`action` 等可选字段，但本仓库七枚样例只出现下面三个业务字段：

| 业务字段 | 载荷位置 | 含义 |
|---|---|---|
| `courseId` | 开头 `/j?p=0~` 后的 `` + 4 位 base36 | 课程 ID，例如 `30r8` → 140948 |
| `data` | `!3~` 后、`!4~` 前 | 真正用于签到的 42 字符凭据：10 位 Unix 秒级时间戳 + 32 位十六进制尾段 |
| `rollcallId` | `!4~` 后的 `` + 4 位 base36 | 本次点名/签到 ID，例如 `ev58` → 693548 |

例如 `sample-01` 解码为：`courseId=140948`，`rollcallId=693548`，`data = 1780639371 + 1feb207eeda9205cfbcfd931bf594e0a`。公开出处、版本时间和交叉核对见 [公开资料对照](docs/public-references.md)。

> 这些字段名和编码规则来自公开解析实现与第三方安全报告，不是厂商正式规范；七枚样例的 base36 解值与 ID 随时间递增、同场关系全部对得上。

## 从样本观察到的规律

1. **七枚骨架一致。** 长度均为 65 字节，前缀、两个 `0x10`、`!3~` / `!4~` 位置相同；原始照片里外层均为 QR Code Version 4、M 纠错，掩码见过 2、5、6，它属于二维码编码参数。
2. **`courseId` 与 `rollcallId` 是明文数字 ID。** 它们只是 base36 编码，不是随机盐：`rollcallId` 从六月的 693548 递增到十二月的 762776，与本机 2026-12-17 平台下发的 765620 同一量级和趋势。
3. **同场相邻两轮只换 `data`。** `sample-03` 与 `sample-04` 的 `courseId=152339`、`rollcallId=744125` 完全相同；`data` 时间戳正好相差 30 秒（07:59:52 → 08:00:22），尾段 32 位中有 31 个字符位置不同。`sample-06` 仍是课程 152339，但 `rollcallId=754922`，是另一场点名。
4. **`data` 尾段每枚不同。** 7 枚的 32 位十六进制互不相同，形态像随机数、nonce、密文或签名的一部分。公开报告测试过时间戳、课程 ID 的常见 md5/sha1/sha256 弱派生组合，均不匹配，认为更可能是服务端随机 nonce 或带密钥 MAC；具体生成公式未公开。
5. **不再把两个 ID 当“未知短字段”。** 它们是课程和点名的标识，不承担秘密随机量的角色；把它们当随机空间去估算没有意义。

## 安全性怎么看

| 部分 | 形式 | 性质 |
|---|---|---|
| `courseId` | base36 整数，4 字符 | 明文课程标识 |
| `data` 前 10 位 | 十进制 Unix 秒 | 明文时间，可预测 |
| `data` 尾段 | 32 位小写十六进制 | 16 字节 = 128 bit 不透明动态值，每轮变化 |
| `rollcallId` | base36 整数，4 字符 | 明文点名标识，随时间递增 |

有效码的难点不在两个明文 ID 的组合，而在服务器签发的 `data`：它不是由 `courseId`、`rollcallId`、时间戳简单拼接就能算出的值。若尾段相当于均匀随机 128 bit、带密钥 MAC 或密文，盲猜期望在 `2^128` 量级；公开报告的离线派生检验也未发现弱生成规律。这还不是密码学证明——尾段究竟是纯随机数、带密钥 MAC 还是密文，只有服务端实现能确认。

实际在线猜测还受约 30 秒轮换、旧码过期、账号会话、服务端频率限制和审计影响。**格式和历史样例都不能生成当前有效签到码，穷举不是可行的签到方案。**

## 图形资料

### 载荷字段条带图

![全零占位模板的 65 字节布局](assets/rollcall-qr-shared-structure.png)

用颜色区分固定骨架（深蓝 / 金色）、courseId / rollcallId（橙色）、明文时间戳（绿色）和 128 位 data 尾段（紫色）。图中文字仍沿用早期“短串”“核心变量区”的名称，对应关系以本文表格为准。

### 二维码外形版结构示意

![二维码外形版共用结构示意图](assets/rollcall-qr-shared-schematic.png)

这张图把二维码外层的 33 × 33 模块网格作为版面，用颜色示意解码后的 65 字节分别属于哪些字段。**颜色只是概念映射**：真实编码会做位流排列、纠错编码和数据掩码，字段不会像色带一样直接连续分布在模块上。这只是示意图，不是有效的签到码。

### Version 4 通用解剖图

![Version 4 二维码功能图案结构示意](assets/qr-structure-v4.png)

作为对照：三个定位图案、分隔符、时序图案、右下角校正图案、格式信息、固定暗模块和数据区的真实相对位置。这张图使用功能模块色块占位，不编码业务载荷。

## 文件结构

```text
.
├── README.md
├── docs/
│   ├── api-inventory.md
│   ├── payload-format.md
│   ├── public-references.md
│   └── qr-token-risk-notes.md
├── samples/
│   ├── README.md
│   ├── manifest.json
│   ├── sample-01.png
│   ├── sample-02.png
│   ├── sample-03.png
│   ├── sample-04.png
│   ├── sample-05.png
│   ├── sample-06.png
│   └── sample-07.png
├── tools/
│   ├── make_zero_template.py
│   └── verify_samples.py
└── assets/
    ├── qr-structure-v4.png
    ├── rollcall-qr-template-zero.png
    ├── rollcall-qr-shared-structure.png
    └── rollcall-qr-shared-schematic.png
```

## 重新生成全零占位码

占位码使用标准 `qrcode` 库（带 Pillow 图片后端）生成，再用 `zxing-cpp` 重新读取图片校验：

```bash
python -m pip install "qrcode[pil]" zxing-cpp
python tools/make_zero_template.py
```

脚本只会写入固定全零模板，不接受外部令牌，也不访问网络；生成后会重新读取图片验证内容是否为那 65 个占位字节。

历史样例的校验只读取本地图片和清单：

```bash
python -m pip install Pillow zxing-cpp
python tools/verify_samples.py
```

## 范围与说明

- 记录日期：2026-12-16；2026-12-18 补录七枚历史样例的清晰重建版、完整解码字段和校验脚本，并按公开解析实现与安全报告把字段语义修正为 `courseId`、`data`、`rollcallId`。格式与公开实例一致，但平台仍可能调整实现。
- 外层 QR 的掩码、是否压缩、纠错级别等编码细节可以变化；本仓库只描述观察到的业务载荷格式。
- 请仅用于本人已获授权的系统兼容性研究、二维码编码教学或负责任的安全披露，遵守学校考勤规定和平台条款。

## 相关风险观察：签发权比随机性更关键

调研其他畅课自动签到项目时，看到一个第三方项目在 README 中声称：用具有教师权限的账号临时发起虚拟 QR 点名，取得平台当期签发的有效动态 Token，再用于学生端签到并关闭临时点名。这只是该项目的公开描述，本仓库没有独立复现或验证其在任何学校租户上可用。

若该说法成立，原因不是二维码或 `data` 的 128 位尾段被破解，而是服务端可能把“Token 真伪与时效有效”当成了“这次签到由正确的签发者、课程和点名产生”。账号拥有合法签发权时，动态轮换也挡不住它现场取得真 Token。

详细分析见 [二维码签到的权限边界](docs/qr-token-risk-notes.md)。该笔记不含利用步骤或代码。

## 许可证

本仓库的脚本、文档、示意图和二维码图片统一采用 [MIT License](LICENSE) 授权。

Copyright (c) 2026 Wangshu-LunaDriver
