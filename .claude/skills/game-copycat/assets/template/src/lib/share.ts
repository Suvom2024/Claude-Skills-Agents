// Wordle 式分享：把结果映射成 emoji 网格拷贝到剪贴板，不泄露答案。
// 用法：shareResult(emojiGrid(cells, MAP) 拼上标题行)。

export function emojiGrid<T extends string | number>(rows: readonly (readonly T[])[], map: Record<T, string>): string {
  return rows.map((row) => row.map((cell) => map[cell]).join('')).join('\n')
}

export async function shareResult(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    // 剪贴板 API 不可用（http / 旧浏览器）：textarea 兜底
    const ta = document.createElement('textarea')
    ta.value = text
    ta.style.position = 'fixed'
    ta.style.opacity = '0'
    document.body.appendChild(ta)
    ta.select()
    try {
      return document.execCommand('copy')
    } finally {
      ta.remove()
    }
  }
}
