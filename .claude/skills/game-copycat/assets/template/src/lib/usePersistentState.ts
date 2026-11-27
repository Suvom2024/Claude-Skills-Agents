import { useEffect, useState } from 'react'

// localStorage 持久化 state。key 必须带版本号（如 "mygame.progress.v1"），
// 数据结构变更时升版本号即自然作废旧数据，避免迁移代码。
export function usePersistentState<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => {
    try {
      const raw = localStorage.getItem(key)
      if (raw !== null) return JSON.parse(raw) as T
    } catch {
      // 隐私模式或损坏数据：退回初始值
    }
    return initial
  })

  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch {
      // 存储不可用时静默降级为内存态
    }
  }, [key, value])

  return [value, setValue] as const
}
