# engine/

游戏内核目录，每款游戏现写，不预置。要求：

- 纯函数 + 不可变数据，零 DOM/React 依赖（可在 Node 里跑测试）。
- 分层单向依赖：types → engine →（唯一解类再加）solver → generator。
- 随机一律走 `src/lib/prng.ts` 的种子化 PRNG，保证确定性。

写法范式见 skill 的 `references/engineering.md`。
