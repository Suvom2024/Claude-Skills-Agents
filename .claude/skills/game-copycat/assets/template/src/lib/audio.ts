// Web Audio 合成音效：不引任何音频文件，运行时生成。
// 用法：交互回调里直接 playTone / playCombo；App 里用 setMuted 接静音设置。

let ctx: AudioContext | null = null
let muted = false

export function setMuted(value: boolean) {
  muted = value
}

// AudioContext 必须在用户手势后创建/恢复，浏览器才允许出声。
function ensureContext(): AudioContext | null {
  if (typeof AudioContext === 'undefined') return null
  ctx ??= new AudioContext()
  if (ctx.state === 'suspended') void ctx.resume()
  return ctx
}

export interface ToneOptions {
  freq: number
  duration?: number
  type?: OscillatorType
  gain?: number
}

export function playTone({ freq, duration = 0.08, type = 'sine', gain = 0.12 }: ToneOptions) {
  if (muted) return
  const ac = ensureContext()
  if (!ac) return
  const osc = ac.createOscillator()
  const amp = ac.createGain()
  osc.type = type
  osc.frequency.value = freq
  // 短 attack + 指数衰减，避免爆音
  amp.gain.setValueAtTime(0, ac.currentTime)
  amp.gain.linearRampToValueAtTime(gain, ac.currentTime + 0.005)
  amp.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + duration)
  osc.connect(amp).connect(ac.destination)
  osc.start()
  osc.stop(ac.currentTime + duration + 0.02)
}

// 连击音高上升：step 从 0 递增，五声音阶爬升，连击感来自音高而非音量。
const PENTATONIC = [523.25, 587.33, 659.25, 783.99, 880.0]

export function playCombo(step: number) {
  const octave = Math.floor(step / PENTATONIC.length)
  const freq = PENTATONIC[step % PENTATONIC.length] * 2 ** Math.min(octave, 2)
  playTone({ freq, duration: 0.1, type: 'triangle' })
}

export function playError() {
  playTone({ freq: 180, duration: 0.15, type: 'square', gain: 0.06 })
}

export function playWin() {
  ;[0, 1, 2, 4].forEach((step, i) => {
    setTimeout(() => playCombo(step), i * 90)
  })
}
