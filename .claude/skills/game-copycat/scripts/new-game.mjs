#!/usr/bin/env node
// 从模板生成新游戏项目：复制 → 替换占位名 → 安装 → 自验。
// 纯 Node 零依赖（脚手架运行时还没有任何 node_modules 可用），macOS/Linux/Windows 通用。
// 维护约定：改 ../assets/template/ 后必须用本脚本生成 sandbox 跑 check，验证模板仍绿再提交。
// 用法: node new-game.mjs <slug> [target-dir]
//   slug        游戏标识（小写字母/数字/连字符），同时作为 Cloudflare worker 名
//   target-dir  产出父目录，默认 ./games
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from "node:fs";
import { execSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const [slug, targetDir = "games"] = process.argv.slice(2);

if (!slug) {
  console.error("用法: node new-game.mjs <slug> [target-dir]");
  process.exit(1);
}
if (!/^[a-z][a-z0-9-]*$/.test(slug)) {
  console.error("错误: slug 必须是小写字母开头，仅含小写字母/数字/连字符（会用作 workers.dev 子域名）");
  process.exit(1);
}

const templateDir = join(dirname(fileURLToPath(import.meta.url)), "..", "assets", "template");
const dest = join(targetDir, slug);

if (existsSync(dest)) {
  console.error(`错误: ${dest} 已存在，不覆盖`);
  process.exit(1);
}

mkdirSync(targetDir, { recursive: true });
cpSync(templateDir, dest, { recursive: true });
renameSync(join(dest, "README.template.md"), join(dest, "README.md"));

// 递归替换占位名（模板全部是文本文件）
const walk = (dir) =>
  readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]
  );
for (const file of walk(dest)) {
  const text = readFileSync(file, "utf8");
  if (text.includes("__GAME_SLUG__")) {
    writeFileSync(file, text.replaceAll("__GAME_SLUG__", slug));
  }
}

// shell: true 让 Windows 能解析 npm.cmd
const run = (cmd) => execSync(cmd, { cwd: dest, stdio: "inherit", shell: true });
run("npm install");
run("npm run check");

console.log(`
✅ ${dest} 就绪（npm run check 已通过）
下一步:
  1. 按 references/engineering.md 在 src/engine/ 实现游戏内核（④ 阶段）
  2. 从参考截图提取设计令牌到 src/styles/tokens.css（⑤ 阶段）
  3. npm run dev 本地开发；npm run deploy 部署到 workers.dev
`);
