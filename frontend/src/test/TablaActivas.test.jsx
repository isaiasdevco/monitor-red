import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import TablaActivas from '../components/TablaActivas'

function conexion(programa, ip, extra = {}) {
  return {
    pid: 10,
    programa,
    protocolo: 'TCP',
    ip_local: '192.168.1.2',
    puerto_local: 50000,
    ip_remota: ip,
    puerto_remoto: 443,
    estado: 'ESTABLISHED',
    codigo_pais: 'US',
    pais: 'United States',
    ...extra,
  }
}

const conexiones = [
  conexion('chrome.exe', '142.250.0.1'),
  conexion('Spotify.exe', '2600:1901::1', { codigo_pais: null, pais: null }),
]

describe('TablaActivas', () => {
  it('muestra cada conexión con su destino y país', () => {
    render(<TablaActivas conexiones={conexiones} />)

    expect(screen.getByText('142.250.0.1:443')).toBeInTheDocument()
    expect(screen.getByText('[2600:1901::1]:443')).toBeInTheDocument()
    expect(screen.getByText('Estados Unidos')).toBeInTheDocument()
    expect(screen.getByText('Sin consultar')).toBeInTheDocument()
    expect(screen.getByText('2 de 2 conexiones')).toBeInTheDocument()
  })

  it('filtra por programa sin importar mayúsculas', async () => {
    render(<TablaActivas conexiones={conexiones} />)

    await userEvent.type(screen.getByLabelText('Filtrar por programa'), 'SPOT')

    expect(screen.queryByText('chrome.exe')).not.toBeInTheDocument()
    expect(screen.getByText('Spotify.exe')).toBeInTheDocument()
    expect(screen.getByText('1 de 2 conexiones')).toBeInTheDocument()
  })
})
