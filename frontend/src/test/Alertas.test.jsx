import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import Alertas from '../components/Alertas'

const alertas = [
  { id: 1, programa: 'raro.exe', ip_remota: '45.1.2.3', puerto_remoto: 443, creada: '2026-12-15T10:00:00', vista: false },
  { id: 2, programa: 'otro.exe', ip_remota: '8.8.8.8', puerto_remoto: 80, creada: '2026-12-15T11:00:00', vista: false },
]

afterEach(() => vi.unstubAllGlobals())

describe('Alertas', () => {
  it('no muestra nada si no hay alertas', () => {
    const { container } = render(<Alertas alertas={[]} alCambiar={() => {}} />)

    expect(container.querySelector('.alertas')).toBeNull()
  })

  it('lista los programas nuevos', () => {
    render(<Alertas alertas={alertas} alCambiar={() => {}} />)

    expect(
      screen.getByText('2 programas nuevos se conectaron a internet'),
    ).toBeInTheDocument()
    expect(screen.getByText('raro.exe')).toBeInTheDocument()
  })

  it('marca una alerta como vista y pide recargar', async () => {
    const fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) })
    vi.stubGlobal('fetch', fetch)
    const alCambiar = vi.fn()
    render(<Alertas alertas={alertas} alCambiar={alCambiar} />)

    await userEvent.click(screen.getAllByRole('button', { name: 'Vista' })[0])

    expect(fetch).toHaveBeenCalledWith('/api/alertas/1/vista/', { method: 'POST' })
    expect(alCambiar).toHaveBeenCalled()
  })
})
