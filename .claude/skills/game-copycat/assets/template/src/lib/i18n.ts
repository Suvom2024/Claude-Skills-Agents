import { usePersistentState } from './usePersistentState'

// 极简中英 i18n：每屏的文案字典内联在组件旁，这里只提供语言开关与取词。
export type Lang = 'zh' | 'en'

export interface Dict<T> {
  zh: T
  en: T
}

export function useLang(storageKey: string) {
  const initial: Lang = navigator.language.startsWith('zh') ? 'zh' : 'en'
  return usePersistentState<Lang>(storageKey, initial)
}

export function pick<T>(dict: Dict<T>, lang: Lang): T {
  return dict[lang]
}
