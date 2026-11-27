// 构建期关卡生成骨架：离线跑昂贵的生成/求解，产出静态 TS 供 App 直接 import。
// 每款游戏把 TODO 换成真实的 generator 调用（见 references/engineering.md）。
//
// 运行：npm run gen:levels
import { writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

// TODO: import { generateLevel } from '../src/engine/generator'
// TODO: const levels = Array.from({ length: 80 }, (_, i) => generateLevel(i + 1))
const levels: unknown[] = []

const out = `// 由 scripts/gen-levels.ts 生成，勿手改。重跑：npm run gen:levels
// TODO: import type { Level } from '../engine/types'
export const LEVELS = ${JSON.stringify(levels, null, 2)} // TODO: satisfies Level[]
`

const target = fileURLToPath(new URL('../src/data/levels.ts', import.meta.url))
writeFileSync(target, out)
console.log(`已生成 ${levels.length} 个关卡 → src/data/levels.ts`)
