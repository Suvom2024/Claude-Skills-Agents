import confetti from 'canvas-confetti'

// 视觉/触觉反馈封装。所有 juice 必须尊重系统减少动态设置——
// 这里统一做门禁，调用方不需要各自判断。
export function prefersReducedMotion(): boolean {
  return typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches
}

export function vibrate(pattern: number | number[] = 15) {
  if (prefersReducedMotion()) return
  navigator.vibrate?.(pattern)
}

// 过关彩带：canvas-confetti 复用同一个 canvas，性能开销可忽略。
export function celebrate() {
  if (prefersReducedMotion()) return
  void confetti({ particleCount: 90, spread: 70, origin: { y: 0.7 } })
  setTimeout(() => {
    void confetti({ particleCount: 45, angle: 60, spread: 55, origin: { x: 0 } })
    void confetti({ particleCount: 45, angle: 120, spread: 55, origin: { x: 1 } })
  }, 200)
}
