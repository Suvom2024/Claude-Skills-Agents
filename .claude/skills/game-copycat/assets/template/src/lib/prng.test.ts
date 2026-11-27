import { describe, expect, it } from 'vitest'
import { dailySeed, hashSeed, mulberry32, shuffle } from './prng'

describe('prng', () => {
  it('同一种子产出同一序列', () => {
    const a = mulberry32(42)
    const b = mulberry32(42)
    for (let i = 0; i < 100; i++) expect(a()).toBe(b())
  })

  it('hashSeed 稳定且区分输入', () => {
    expect(hashSeed('level-1')).toBe(hashSeed('level-1'))
    expect(hashSeed('level-1')).not.toBe(hashSeed('level-2'))
  })

  it('dailySeed 同一天恒定', () => {
    const day = new Date('2026-07-15T08:00:00Z')
    expect(dailySeed(day)).toBe(dailySeed(new Date('2026-07-15T23:59:59Z')))
    expect(dailySeed(day)).not.toBe(dailySeed(new Date('2026-07-16T00:00:01Z')))
  })

  it('shuffle 是同元素的排列', () => {
    const items = [1, 2, 3, 4, 5, 6, 7, 8]
    const out = shuffle(mulberry32(7), items)
    expect(out.slice().sort((x, y) => x - y)).toEqual(items)
  })
})
