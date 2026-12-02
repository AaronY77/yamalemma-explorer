import { render, screen } from '@testing-library/react'
import { formatRate, RateBar } from './RateBar'

describe('formatRate', () => {
  it('shows hits, percent and the Wilson interval', () => {
    expect(formatRate({ hits: 19, n: 40, rate: 0.475, wilson95: [0.3263, 0.6283] })).toBe('19/40 (48%, 95% CI 33–63%)')
  })

  it('shows a dash for an empty group', () => {
    expect(formatRate({ hits: 0, n: 0, rate: null, wilson95: null })).toBe('—')
  })
})

describe('RateBar', () => {
  it('labels the chart for screen readers', () => {
    render(<RateBar rate={{ hits: 1, n: 40, rate: 0.025, wilson95: [0.004, 0.1288] }} />)
    expect(screen.getByRole('img')).toHaveAccessibleName('1/40 (3%, 95% CI 0–13%)')
  })
})
