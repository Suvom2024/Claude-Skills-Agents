import { useState } from 'react'

// 手写路由：View 联合类型 + 一个 useState，不引路由库。
// 每款游戏按需扩展（levels / daily / howto / settings …）。
// .screen 锁死一屏、页面永不滚动；超出一屏的内容放 .page-body 内部滚动。
type View = 'menu' | 'game' | 'win'

export default function App() {
  const [view, setView] = useState<View>('menu')

  return (
    <div className="screen">
      {view === 'menu' && (
        <main>
          <h1>__GAME_SLUG__</h1>
          <p>模板占位：游戏内核与界面按 SKILL.md ④⑤ 阶段实现。</p>
          <button onClick={() => setView('game')}>开始</button>
        </main>
      )}
      {view === 'game' && (
        <main>
          <p>游戏画面占位</p>
          <button onClick={() => setView('win')}>过关</button>
        </main>
      )}
      {view === 'win' && (
        <main>
          <p>过关庆祝占位</p>
          <button onClick={() => setView('menu')}>回到首页</button>
        </main>
      )}
    </div>
  )
}
