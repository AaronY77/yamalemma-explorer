import { fireEvent, render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import { SummaryTable } from './SummaryTable'

const rate = { hits: 1, n: 2, rate: 0.5, wilson95: [0.1, 0.9] as [number, number] }

it('selects a defect type when its row is clicked', () => {
  const onSelect = vi.fn()
  render(
    <SummaryTable
      groups={[
        { role: 'mutant', operator: null, reader: rate, evidence_checked: rate },
        { role: 'mutant', operator: 'missing_hyp', reader: rate, evidence_checked: rate },
      ]}
      onSelect={onSelect}
    />,
  )
  fireEvent.click(screen.getByText('missing hyp'))
  expect(onSelect).toHaveBeenCalledWith('mutant', 'missing_hyp')
  expect(screen.getByText('All mutants')).toBeInTheDocument()
})
