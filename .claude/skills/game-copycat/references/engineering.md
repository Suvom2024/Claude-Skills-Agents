# 工程范式与内核可验证性（④ 阶段）

核心思想：**游戏内核是纯函数库，正确性用测试证明，不靠玩出来发现。** UI 只是内核的渲染器。这套范式来自多次复刻实战（如 80 关全部唯一解、E2E 一次通关的逻辑谜题复刻），照做能避开已知的所有坑。

## 分层与单向依赖

```
types.ts      数据契约：Level / GameState / Settings / Progress
   ↑
lib/prng.ts   种子化随机（模板已提供，勿用 Math.random）
   ↑
engine.ts     纯函数规则引擎：apply(state, move) → state；零 DOM/React 依赖
   ↑
solver.ts     （逻辑谜题类）回溯求解 + 唯一解判定
   ↑
generator.ts  确定性关卡生成：generateLevel(id) 同 id 永远同关卡
   ↑
data/levels.ts  构建期固化的静态关卡数据
   ↑
App/screens   React 渲染层，只消费上面各层
```

依赖只能向上，engine 及以下必须能在 Node 里裸跑（vitest 直接测）。

## 确定性随机

- 一律 `mulberry32(seed)`，种子来自 `hashSeed("level-" + id)` 或 `dailySeed()`。
- 同一关卡 id 永远生成同一题面；每日挑战按 UTC 日期派生种子，全球同题。
- 这让"生成→验证→固化"可复现，也让 bug 可稳定重放。

## 唯一解类游戏（Queens/数织/Zip/数独变体）

**solver 先于 generator**：先写能判定"这题有几个解"的求解器，再写生成器。

```ts
// 回溯计数，数到 limit 就剪枝——判唯一解只需 limit=2，
// 区分 0/1/2+ 三种情况，绝不数完全部解。
function countSolutions(puzzle: Puzzle, limit = 2): number
```

生成器套路（按游戏调整，骨架不变）：
1. 先生成一个**合法完整解**（约束放置/随机游走/哈密顿路径……视规则而定）。
2. 从解反推题面（挖洞/扩张区域/摆线索）。
3. 局部搜索调整题面直到 `countSolutions(puzzle) === 1`；调整若干次仍多解就换种子重来。
4. 失败重试要设上限——大尺寸关卡可能在既定尝试内找不到唯一题面，这正是要构建期生成的原因。

**非唯一解类**（2048/消除/合成/纸牌）没有 solver，改用状态机不变量测试：
- 守恒性：合并前后总和/牌数守恒。
- 合法性：任何 `apply(state, move)` 产出的状态不违反规则；非法 move 返回原状态。
- 终局判定：可移动检测与实际可行移动一致。
- 随机批量验证：几十个种子 × 几百步随机 move，全程断言不变量。

**终局必须是 engine 的显式状态**：rules.md 里写了的胜利*和失败*条件（生命耗尽、时间到、死局）都要建模成 `GameState` 的状态并有测试驱动到达——失败逻辑如果只是 UI 层顺手扣个数字，测试覆盖不到，实战中出现过生命值扣到 0 后什么也不发生的成品。

## 构建期固化关卡

运行时生成关卡 = 首屏卡顿 + 大尺寸偶发失败。规矩：

1. `scripts/gen-levels.ts`（模板已给骨架）离线调 generator，产出 `src/data/levels.ts`——静态 TS，`satisfies Level[]` 保型。
2. App 直接 `import { LEVELS }`，运行时零生成开销。
3. vitest 属性式门禁：对**全部**固化关卡断言唯一解（或不变量）+ 结构合法（区域连通、线索一致等），跑进 `npm run check`。
4. 改 generator 后必须重跑 `npm run gen:levels` 并让门禁全绿。

## 关卡与难度

- 难度曲线：从小尺寸/少约束起步（教学关），平滑爬升；首关必须 30 秒内能被新手解出。
- 关卡数量做到"像成品"：50-100 关，或每日一题 + 无尽随机。
- 关卡数据 JSON 化、与逻辑解耦——AI/脚本可批量生成，也便于人工校对。

## 渲染层惯例

- **无路由库/状态库/UI 组件库**。View 联合类型 + useState 做路由（模板 App.tsx 已示范）。
- **稳定 id + FLIP 动画**：每个 tile/卡牌带不变的 id，位移动画对 id 做 transform 补间（CSS transition 足够），不要靠数组索引——索引会在增删时错位。
- **手势**：点选类用 pointer events；滑动类（2048）自写 pointerdown/up 方向判定（阈值 ~24px）；拖拽画线类监听 pointermove 命中格子。模板 global.css 已设 `touch-action: manipulation` 防双击缩放。
- **双击陷阱**：浏览器双击会先派发一次 click。若单击/双击是不同操作，单击要延迟 ~250ms 判定、双击取消之，保证一次手势只进一条历史记录（否则撤销要按两次）。
- **持久化**：`usePersistentState`（模板已提供），key 带版本号 `<slug>.progress.v1`；存进度、最佳成绩、设置、streak。
- **i18n**：中英双语，字典内联在各屏组件旁，`lib/i18n.ts` 管语言开关。
- **响应式**：clamp() 为主 + 少量断点；390×844 必须无横向滚动。
- **锁一屏，页面永不滚动**：模板 `.screen` 已设 `height: 100dvh; overflow: clip`，任何视口下页面都不出滚动条。且**内部滚动只是无界长列表（关卡选择）的特权**，放 `.page-body`（模板已提供）、header 钉在顶部；首页/游戏/设置/玩法这类固定内容屏必须一屏内完整放下，内滚兜底也不行——间距、装饰图、字号用 dvh clamp 随视口高度伸缩，放不下就收纳（设置收进角落图标、玩法说明收进弹窗），不是加滚动条（实战：一个首页塞了吉祥物+四按钮+说明卡+排行榜，桌面矮窗口溢出 400px，靠收纳而非滚动解决）。
- **hover 一律包 `@media (hover: hover)`**：裸 `:hover` 在触屏上点击后样式粘在原地不消退。
- **多主题**：默认主题写 `:root`，备选主题用 `[data-theme="<name>"]` 覆盖同名变量；settings 切换 `document.documentElement.dataset.theme` 并持久化。组件只消费 var()，所以主题变体零组件改动。**组件里禁止出现字面量颜色**（`white`/`#hex`/`rgba(...)`，含 JSX 内联 style）——默认主题下看不出问题，换主题必炸（实战：暗色主题下白底计时器配白字直接隐形）。**文字色与结构色分开建 token**：文字用 `--ink`，描边/硬阴影用 `--edge`，小控件底色用 `--chip`——暗色主题文字变浅时，描边阴影必须保持深色，否则满屏白粗边。
- **控件精度**：同一行的控件同高、同描边、同阴影档位（如顶栏 44px 图标钮与计时器 chip）；跳动的数字（计时/分数/步数）加 `font-variant-numeric: tabular-nums`，防止每秒抖动；圆角、描边宽、硬阴影偏移只用 tokens 里那几档，不写一次性魔法值。
- **棋盘必须整板入屏**：棋盘外包模板的 `.board-wrap`（flex:1 + container-type:size），棋盘自身 `width: min(100cqw, 100cqh)`——由剩余空间实际决定尺寸，任意窗口高度都整板入屏。禁止 `calc(100dvh - 估算的顶栏高度)` 这类硬编码预算：提示条、banner 一多预算就穿帮（实战中矮窗口出滚动条的真实 bug 就是这么来的）。非正方形棋盘（如试管排布）让高度类尺寸受 dvh/cqh 约束即可。提示条等时有时无的元素给固定占位（min-height），棋盘不随之跳动。

## 自验入口

`npm run check` = vitest + tsc + vite build，一条命令。任何阶段结束前跑一次，红了不进下一阶段。
