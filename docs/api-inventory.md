# 畅课 / TronClass 平台接口清单

> 非官方观察笔记 · 核对日期：2026-12-17 · 只读核对，不含凭据或个人数据

本文整理上海理工大学「一网畅学」（`1906.usst.edu.cn`）当前租户上观察到的业务接口，并标注本地增强签到程序 [usst-rollcall-enhanced](https://github.com/Wangshu-LunaDriver/usst-rollcall-enhanced) 是否已经接入。

接口线索来自公开项目 [gucheng212/usst-rollcall](https://github.com/gucheng212/usst-rollcall) 的代码和官方 App 的公开行为描述；下表的状态与响应结构是在本机上用已有学生会话实际请求复核的结果，不是平台官方文档。**平台随时可能修改或下线接口。**

## 核对方式与边界

- 只对查询接口发送了 `GET`；对作答接口只发送 `OPTIONS` 查看路由是否注册。没有提交任何数字、二维码或雷达答案。
- 核对期间没有进行中的签到，因此两个「进行中」接口都返回空列表。不能据此比较哪一路发现得更多。
- 只记录 HTTP 状态、顶层结构和字段名；不记录 Cookie、会话头、学号、姓名、课程名或签到码。
- 本地状态列：✅ 已在本地签到程序中调用；❌ 未接入；△ 不直接调用但有间接能力。

## 只读查询接口

| 方法 | 路径与参数 | 观察到的响应 | 本地 |
|---|---|---|---:|
| GET | `/api/profile` | 200；个人资料对象。登录后的会话探针会用到 | ✅ |
| GET | `/api/my-courses?per_page=1000` | 200；`{"courses":[...]}`，每项含 `id`、`name`、`course_code`、`semester` 等 | ✅ |
| GET | `/api/courses?role=student&per_page=1000` 或 `/api/courses?per_page=1000` | 两个备用写法当前均返回 **403**。上游把它们当课程列表备用路径，本租户的学生会话不能依赖 | ❌ |
| GET | `/api/semesters` | 200；`{"semesters":[...]}` | ❌ |
| GET | `/api/courses/{id}?fields=id,name,course_code,timetables,classroom_schedule,instructors(id,name)` | 200；对象包含 `timetables`、`classroom_schedule`、`instructors` 等 | ❌ |
| GET | `/api/courses/{id}/homework-activities?page=1&page_size=100` | 200；含 `homework_activities`、`page`、`page_size`、`pages`、`total`、`start`、`end` | ❌ |
| GET | `/api/course/{cid}/student/{sid}/rollcalls?page=1&page_size=100` | 200；`{"rollcalls":[...]}`，出勤历史记录 | ❌ |
| GET | `/api/radar/rollcalls`，可带 `api_version=1.1.0` | 200；`{"rollcalls":[...]}`。核对时为空，带不带版本参数结果相同 | ✅ |
| GET | `/api/timetable_rollcalls?course_ids[]=…&course_ids[]=…&rollcall_date=YYYY-MM-DD` | 200；`{"rollcalls":[...]}`。按当天课程查询活动签到，`rollcall_date` 可省略 | ✅ |
| GET | `/api/rollcall/{id}/student_rollcalls` | 200；含 `number_code`、`is_number`、`is_radar`、`status`、`end_time`、`title`、`student_rollcalls` 等 | ✅ |
| GET | `/api/todos` | 200；`{"todo_list":[...]}`，待办项含 `id`、`title`、`course_id`、`end_time`、`type` 等 | ❌ |
| GET | `/api/activities/{id}` | 200；作业/活动详情对象，含 `title`、`course_id`、`end_time`、`completion_criterion`、`data` 等 | ❌ |
| GET | `/api/activities/{id}/students/{sid}/submission_list` | 200；`{"list":[...]}`，本次抽查为空列表 | ❌ |
| GET | `/api/captcha-code` | 200、`image/jpeg`；响应头带 `x-session-id`，官方 App 风格请求会带它 | △ |
| GET | `/api/rollcall/{id}` | **500**，返回 HTML。旧版单条详情路径，改用 `/student_rollcalls` | 两边均不使用 |

### 类型与历史字段的实际观察

抽查的出勤历史行包含两套状态字段：`rollcall_status` 更像整场活动的状态（如 `finished`），`status` 是个人结果（如 `on_call_fine`、`absent`）。同一行还可能同时带 `is_number`、`is_radar`、`is_expired`、`source`、`type`。

- 数字签到样本：`type=another`、`source=number`、`is_number=true`。只看 `type` 会把它误判成未知类型。
- 二维码签到样本：`type=qr_rollcall`、`source=qr`。
- 上游提供的识别方式是综合布尔标记与 `source`、`type`、`rollcall_type` 等字符串；本地增强版新增第二路时也补了从字符串标记识别数字/雷达类型的逻辑。

## 作答接口

作答属于写操作。本轮只发了 `OPTIONS`，没有发送 `PUT`，所以下表只能说明路由是否注册，不能证明请求体一定能被接受。

| 方法与路径 | 用途 | 真实路由核对 | 本地 |
|---|---|---|---:|
| `PUT /api/rollcall/{id}/answer_number_rollcall` | 数字签到 | OPTIONS 200，`Allow: PATCH, OPTIONS, PUT` | ✅ |
| `PUT /api/rollcall/{id}/answer_qr_rollcall` | 二维码签到 | OPTIONS 200，`Allow: OPTIONS, PUT` | ❌ |
| `PUT /api/rollcall/{id}/answer_radar_rollcall` | 上游尝试的雷达专用路径 | OPTIONS **404**，当前租户未注册，不必接入 | ❌ |
| `PUT /api/rollcall/{id}/answer` | 通用/旧版作答；本地用它提交雷达 | OPTIONS 200，`Allow: OPTIONS, PATCH, PUT` | ✅ |

作答请求体线索（来自上游代码和官方 App，不是本轮实测）：

- 数字：本地目前发送 `{deviceId, numberCode}`；上游还带 `number_code`、`code` 两个同义字段。
- 二维码：`{deviceId, data}`，其中 `data` 来自扫码得到的真实二维码内容。平台查询接口不会下发它；纯自动二维码仍不可行，手动贴码提交是另一条路径。
- 雷达：上游候选路径使用 `?api_version=1.76`（部分回退用 `1.1.0`），本地当前路径不带版本参数，已有成功记录。
- 上游注释还提到 `answer_self_registration_rollcall`，但上游代码没有调用，这份笔记也没有验证。

## 登录相关线索

以下来自上游项目对登录链路的描述，本轮因已有缓存会话没有重新登录验证：登录入口 `https://1906.usst.edu.cn/login` 会经多跳到统一身份认证；是否出现图形验证码由 `/authserver/needCaptcha.html?username=…` 决定，验证码图片为 `/authserver/captcha.html`，最终向认证表单提交账号密码。这里的 `captcha.html` 与畅课业务域的 `/api/captcha-code` 不是同一个东西。

## 对本地签到程序的影响

本地增强版本次只接入 `/api/timetable_rollcalls` 作为第二路发现：先读当前账号的课程 id（缓存 30 分钟），再查当天课表签到，和 `/api/radar/rollcalls` 按平台签到 id 合并去重。课表来源查询失败时退回只用雷达结果并提示原因。其余接口目前只是确认存在，出勤统计、课表、作业、待办与手动二维码提交都还没有接入签到程序。

## 仍未验证的部分

- 真实进行中的签到从两路返回时，是否同一结构、是否会有一路独有的记录。
- `/api/timetable_rollcalls` 非空时每条记录的完整字段；当前只核实了空列表响应和参数写法。
- 任何真实作答提交；`OPTIONS` 允许某方法不等于平台接受某种请求体。
- `/api/courses` 的两条备用路径是否在别的会话、角色或租户下可用。
