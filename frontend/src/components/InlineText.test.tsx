/**
 * Tests für die Darstellung von Inline-Code in kurzen Texten.
 */
import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { InlineText } from './InlineText'

describe('InlineText', () => {
  it('stellt Text in Backticks als Code dar und lässt die Backticks weg', () => {
    render(
      <p>
        <InlineText text="Was liefert `1.82` als Typ?" />
      </p>,
    )

    const code = screen.getByText('1.82')
    expect(code.tagName).toBe('CODE')
    expect(screen.getByText(/Was liefert/)).toHaveTextContent('Was liefert 1.82 als Typ?')
  })

  it('stellt mehrere Code-Stücke dar', () => {
    render(
      <p>
        <InlineText text="`null` oder `false`?" />
      </p>,
    )

    expect(screen.getByText('null').tagName).toBe('CODE')
    expect(screen.getByText('false').tagName).toBe('CODE')
  })

  it('lässt Text ohne Backticks unverändert', () => {
    render(
      <p>
        <InlineText text="Einfacher Text" />
      </p>,
    )

    expect(screen.getByText('Einfacher Text')).toBeInTheDocument()
    expect(document.querySelector('code')).toBeNull()
  })

  it('behandelt einzelne oder leere Backticks als normalen Text', () => {
    render(
      <>
        <p>
          <InlineText text="Nur ein ` Zeichen" />
        </p>
        <p>
          <InlineText text="Leer `` hier" />
        </p>
      </>,
    )

    expect(document.querySelector('code')).toBeNull()
    expect(screen.getByText('Nur ein ` Zeichen')).toBeInTheDocument()
    expect(screen.getByText('Leer `` hier')).toBeInTheDocument()
  })
})
