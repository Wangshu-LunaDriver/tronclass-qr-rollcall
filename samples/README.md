# 历史二维码样例（清晰重建版）

> [!WARNING]
> 下面七枚都是**过去已经结束的课堂签到轮次留下的历史令牌**，早已被平台轮换或失效，不能用于签到。这里公开的是历史样本本身，仅供格式研究、二维码编码教学和离线校验。

## 样例一览

每张图片都由原始课堂照片里解码出的 **65 字节完整载荷**重新编码，不是占位码，也不是示意图。编号按 `data` 里的时间**从早到晚**排列。`courseId`、`rollcallId` 在载荷里是 `0x10` 前缀的 base36 整数，表中同时给出解出的十进制值。

| 编号 | 清晰版图片 | data 时间（UTC+8） | courseId（base36 → 十进制） | rollcallId（base36 → 十进制） | data 尾段（32 位十六进制） |
|---|---|---|---|---|---|
| `sample-01` | [sample-01.png](sample-01.png) | 2026-06-05 14:02:51 | `30r8` → `140948` | `ev58` → `693548` | `1feb207eeda9205cfbcfd931bf594e0a` |
| `sample-02` | [sample-02.png](sample-02.png) | 2026-06-09 14:02:06 | `2y18` → `137420` | `ewgt` → `695261` | `7f80e21b6bee4e1025bf9e7fd28faf3d` |
| `sample-03` | [sample-03.png](sample-03.png) | 2026-11-18 07:59:52 | `39jn` → `152339` | `fy65` → `744125` | `626479efef8474a0bb53e3560d534edc` |
| `sample-04` | [sample-04.png](sample-04.png) | 2026-11-18 08:00:22 | `39jn` → `152339` | `fy65` → `744125` | `cc8bfa326c2ddf332cb91d0453de6d7c` |
| `sample-05` | [sample-05.png](sample-05.png) | 2026-11-18 09:42:35 | `34lw` → `145940` | `fyan` → `744287` | `efc2ea7ad1707cb09a28ebb065c0d43c` |
| `sample-06` | [sample-06.png](sample-06.png) | 2026-12-02 08:01:22 | `39jn` → `152339` | `g6i2` → `754922` | `d0533b78546b896f70dd9dfc06f70310` |
| `sample-07` | [sample-07.png](sample-07.png) | 2026-12-14 08:40:42 | `34qw` → `146120` | `gck8` → `762776` | `834931be4e48126b84ff1d7cb607e748` |

每枚载荷的完整字节十六进制、`courseId`、`rollcallId`、`data`、图片 SHA-256 等机器可读字段在 [manifest.json](manifest.json)。

## 字段怎么读

公开的 [TronClass 扫码解析实现](https://github.com/gaojunran/tronclass-signin-api-cqupt/blob/main/src/utils/parse.ts) 和 [学在重邮二维码签到安全评估报告](https://github.com/CPotatoShreds/xuezaicy-rollcall/blob/main/docs/qr-rollcall-security-report.md) 已经说明这套紧凑编码的规则：`!` 分隔字段，`~` 分隔键和值，`\x10` 开头的值是 base36 数字；样例里的三个业务字段是：

| 业务字段 | 在样例载荷里的位置 | 含义 |
|---|---|---|
| `courseId` | 开头 `/j?p=0~` 后面的 `\x10` + 4 位 base36 | 课程 ID，例如 `30r8` → `140948` |
| `data` | `!3~` 后面、`!4~` 前面 | 真正用于签到的 42 字符凭据：10 位 Unix 秒级时间戳 + 32 位十六进制尾段 |
| `rollcallId` | `!4~` 后面的 `\x10` + 4 位 base36 | 本次点名/签到 ID，例如 `ev58` → `693548` |

因此完整的 65 字节结构是：

```text
/j?p=0~ [0x10] <courseId base36 4位> !3~ <10位Unix秒级时间戳><32位小写十六进制 data 尾段> !4~ [0x10] <rollcallId base36 4位>
```

`[0x10]` 是单个不可打印控制字节，方括号、空格只是分组说明。例如 `sample-01` 解码为：

```text
courseId   = 140948           （载荷中写作 30r8）
data       = 1780639371 + 1feb207eeda9205cfbcfd931bf594e0a
data 时间  = 2026-06-05 14:02:51 +08:00
rollcallId = 693548           （载荷中写作 ev58）
```

公开资料没有给出 `data` 尾段的生成公式；能确认的是它每轮都变、看起来高熵。字段名和编码规则来自公开解析实现与安全报告，不是厂商正式规范，也不代表 USST 当前版本在所有签到类型上都完全相同。

## 清晰版怎么重建

原始材料是手机拍摄的课堂大屏照片，受拍摄角度、反光、遮挡和清晰度影响。发布前逐枚从原始照片重新解码出 65 字节载荷，再按统一参数编码为干净的 PNG：

| 项目 | 重建参数 |
|---|---|
| 外层符号 | QR Code |
| 版本 / 纠错 | Version 4 / M |
| 掩码 | 2（统一编码参数，不属于业务载荷） |
| 模块尺寸 / 静区 | 每模块 16 px / 4 个模块 |
| 图片尺寸 | 656 × 656，RGB PNG |
| 内容 | 原始照片解码出的同一份 65 字节载荷，逐字节一致 |

每张清晰版都已用 `zxing-cpp` 回读，解码结果与原照片载荷逐字节比较一致。

## 从样本能看到什么

- **骨架固定。** 七枚都是 7 字节固定前缀、两个 `0x10` 控制字节、`!3~` / `!4~` 分隔符，加上两个 4 位 base36 ID 和 42 字符 data，共 65 字节。
- **课程和点名编号是明文字段。** `courseId`、`rollcallId` 只是 base36 编码的数字 ID，不是随机盐或会话密钥。解出的 `rollcallId` 从 6 月的 `693548` 递增到 12 月的 `762776`，与平台签到 ID 随时间递增一致。
- **同场相邻两轮只换 data。** `sample-03` 与 `sample-04` 的 `courseId` 都是 `152339`、`rollcallId` 都是 `744125`；`data` 时间戳相差 30 秒（07:59:52 → 08:00:22），32 位尾段有 31 个字符位置不同。`sample-06` 的 `courseId` 仍为 `152339`，但 `rollcallId` 是新的 `754922`，是另一场点名。
- **data 尾段每枚不同。** 七枚尾段的 32 位十六进制互不相同。公开报告测试过常见弱派生（时间戳、课程 ID 的 md5/sha1/sha256 组合）不匹配，认为更可能是服务端随机 nonce 或带密钥的 MAC；离线伪造不可行，生成公式未公开。

更完整的字段布局、编码说明和资料出处见 [载荷格式笔记](../docs/payload-format.md) 与 [公开资料对照](../docs/public-references.md)。

## 逐枚预览

### sample-01 · 2026-06-05 14:02:51 · courseId 140948 · rollcallId 693548

![sample-01 清晰重建版](sample-01.png)

### sample-02 · 2026-06-09 14:02:06 · courseId 137420 · rollcallId 695261

![sample-02 清晰重建版](sample-02.png)

### sample-03 · 2026-11-18 07:59:52 · courseId 152339 · rollcallId 744125

![sample-03 清晰重建版](sample-03.png)

### sample-04 · 2026-11-18 08:00:22 · courseId 152339 · rollcallId 744125

![sample-04 清晰重建版](sample-04.png)

### sample-05 · 2026-11-18 09:42:35 · courseId 145940 · rollcallId 744287

![sample-05 清晰重建版](sample-05.png)

### sample-06 · 2026-12-02 08:01:22 · courseId 152339 · rollcallId 754922

![sample-06 清晰重建版](sample-06.png)

### sample-07 · 2026-12-14 08:40:42 · courseId 146120 · rollcallId 762776

![sample-01 清晰重建版](sample-07.png)

## 本地校验

安装依赖并运行仓库自带校验脚本：

```bash
python -m pip install Pillow zxing-cpp
python tools/verify_samples.py
```

脚本会按清单把 `courseId`、`data`、`rollcallId` 拼回 65 字节并核对 `payload_hex`；核对 base36 数值、时间戳与 UTC+8 时间；核对 PNG 的 SHA-256 与尺寸；逐张解码 PNG 要求字节完全一致，并确认样例按时间升序。脚本只读本地图片，不访问网络或任何平台接口。
