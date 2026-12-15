import { useState } from 'react'
import { bandera, nombrePais } from '../paises'

function destino(c) {
  // Las IPv6 llevan corchetes para no confundir el puerto (igual que la CLI)
  const ip = c.ip_remota.includes(':') ? `[${c.ip_remota}]` : c.ip_remota
  return `${ip}:${c.puerto_remoto}`
}

export default function TablaActivas({ conexiones }) {
  const [filtro, setFiltro] = useState('')

  const buscado = filtro.trim().toLowerCase()
  const visibles = conexiones.filter((c) =>
    c.programa.toLowerCase().includes(buscado),
  )

  return (
    <section className="tarjeta">
      <div className="tarjeta-titulo">
        <h2>Conexiones activas</h2>
        <input
          type="search"
          placeholder="Filtrar por programa"
          aria-label="Filtrar por programa"
          value={filtro}
          onChange={(e) => setFiltro(e.target.value)}
        />
      </div>

      <div className="tabla-contenedor">
        <table>
          <thead>
            <tr>
              <th>Programa</th>
              <th>PID</th>
              <th>Proto</th>
              <th>Destino</th>
              <th>País</th>
              <th>Estado</th>
            </tr>
          </thead>
          <tbody>
            {visibles.map((c) => (
              <tr key={`${c.pid}-${c.ip_local}-${c.puerto_local}-${destino(c)}`}>
                <td>{c.programa}</td>
                <td className="numero">{c.pid ?? '-'}</td>
                <td>{c.protocolo}</td>
                <td className="mono">{destino(c)}</td>
                <td>
                  {c.pais ? (
                    <>
                      <span aria-hidden="true">{bandera(c.codigo_pais)} </span>
                      {nombrePais(c.codigo_pais, c.pais)}
                    </>
                  ) : (
                    <span className="tenue">Sin consultar</span>
                  )}
                </td>
                <td>{c.estado}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {visibles.length === 0 && (
          <p className="vacio">No hay conexiones que mostrar.</p>
        )}
      </div>
      <p className="pie">
        {visibles.length} de {conexiones.length} conexiones
      </p>
    </section>
  )
}
