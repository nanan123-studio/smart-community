# API 接口说明

## 通用约定

路径前缀为 /api/v1，请求和响应使用 JSON；日期时间使用 ISO 8601 UTC。私有接口使用 Authorization: Bearer &lt;动态会话令牌&gt;。错误统一为 `{ "error": { "code": "...", "message": "...", "details": ... } }`，不返回内部堆栈。未登录 401、无授权 403、资源不存在或不可见 404、非法状态转换 409、输入校验失败 422。

演示注册、会话和核验接口仅在 APP_ENV=development 与 ENABLE_DEMO_AUTH=true 同时满足时可用；该会话不是正式登录凭证。开发环境的演示会话使用随机令牌，数据库仅保存其摘要及有效期。

## 系统、认证和社区

| 方法与路径 | 输入 | 响应/权限 |
| --- | --- | --- |
| GET /health | 无 | 服务状态。 |
| POST /dev/register | display_name、community_id、building、unit、room、resident_type | 创建居民、未核验资料与待审核成员资格，返回账号编号；仅演示模式。 |
| POST /dev/session | account_code | 返回短期 token、到期时间及角色；仅演示模式。 |
| POST /dev/verify-identity | 当前会话 | 将当前居民标为 demo 核验；仅演示模式。 |
| DELETE /session | 当前会话 | 注销当前会话。 |
| GET /me | 当前会话 | 用户资料、身份状态及所属社区成员资格和审核状态。 |
| GET /communities | 无 | 可选择的启用社区，不包含居民私人信息。 |

## 居民工单

| 方法与路径 | 输入 | 响应/权限 |
| --- | --- | --- |
| POST /requests | membership_id、category、title、description；报修 location/type；送餐 meal_count/preferred_time/delivery_details | 服务端验证当前居民的身份及该成员资格，创建 submitted 工单。 |
| GET /requests | 可选类别、状态 | 仅列出本人工单。 |
| GET /requests/{id} | 工单 id | 仅本人可见，含事件历史。 |
| POST /requests/{id}/cancel | 可选说明 | 仅本人可取消 submitted 工单，其他状态返回 409。 |

## 社区管理

| 方法与路径 | 输入 | 响应/权限 |
| --- | --- | --- |
| GET /admin/requests | 可选 category、status | 仅授权社区的工单列表。 |
| GET /admin/requests/{id} | 工单 id | 仅授权社区的工单及事件。 |
| PATCH /admin/requests/{id}/status | status、note | 只允许 submitted→accepted→in_progress→completed；完成时要求说明。 |
| GET /admin/memberships | 可选 review_status | 仅授权社区的居民资格。 |
| PATCH /admin/memberships/{id}/review | review_status、可选 note | 授权社区待审核资格可批准或拒绝。 |
| GET /admin/stats | 无 | 授权社区居民、待审核、今日申请及各工单状态统计和最近工单。 |

GET /api/v1/health 和自动生成的 /docs 可用于本地检查。Swagger UI 资源由项目安装的 swagger-ui-dist 本地提供，避免运行时依赖外部 CDN；若资源缺失，执行项目根目录的 `npm.cmd install`，也可直接读取 `/openapi.json`。这种本地资源方式参照 [FastAPI 官方说明](https://fastapi.tiangolo.com/how-to/custom-docs-ui-assets/)。具体字段类型以 FastAPI 的 OpenAPI 为准；管理权限由数据库授权表决定，不能通过修改社区参数获取未授权数据。

## 请求示例

以下均为虚构演示内容。先创建会话并从响应读取 token，后续私人请求将其放入 Bearer 请求头；不要把返回的令牌写入源代码。

```json
POST /api/v1/dev/session
{ "account_code": "resident_a" }
```

`GET /api/v1/me` 中的 `memberships[].id` 是当前用户的成员资格编号。提交报修示例：

```json
POST /api/v1/requests
{
  "membership_id": 1,
  "category": "repair",
  "title": "厨房水龙头漏水",
  "description": "演示：水龙头持续滴水",
  "repair_type": "水电维修",
  "repair_location": "虚构厨房"
}
```

送餐使用 `category: "meal"`，并提供正整数 `meal_count`、带时区的 `preferred_time`（例如 `2026-12-01T04:30:00Z`）和虚构 `delivery_details`。管理员接单示例：

```json
PATCH /api/v1/admin/requests/1/status
{ "status": "accepted", "note": "" }
```

完成时状态为 `completed` 且必须填写非空 `note`。失败响应示例：

```json
{ "error": { "code": "HTTP_409", "message": "不允许此工单状态变更", "details": null } }
```

管理员统计中的 `resident_count` 为授权社区审核通过的不重复居民数；`today_requests` 按北京时间自然日计算；`in_progress` 只统计状态为 `in_progress` 的工单。当前列表最多返回 200 条，后续需增加分页。
