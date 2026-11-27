# data/

关卡数据目录。关卡不在运行时生成——由 `npm run gen:levels` 离线生成
`levels.ts`（静态 TS，`satisfies Level[]` 保型），App 直接 import。
生成逻辑改动后必须重跑生成并让 vitest 门禁（唯一解/不变量）全绿。
