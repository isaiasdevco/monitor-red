// Gráfico de barras horizontales hecho con HTML y CSS.
// Se eligieron barras horizontales porque los nombres de programas son largos
// y así se leen completos. Se muestran los primeros `maximo` y el resto se
// suma en "Otros" para que el gráfico no crezca sin fin.

export function agruparResto(filas, maximo) {
  if (filas.length <= maximo) return filas
  const primeras = filas.slice(0, maximo - 1)
  const resto = filas.slice(maximo - 1)
  const total = resto.reduce((suma, f) => suma + f.valor, 0)
  return [
    ...primeras,
    { etiqueta: `Otros (${resto.length})`, valor: total, detalle: 'Suma del resto' },
  ]
}

export default function GraficoBarras({ titulo, unidad, filas, maximo = 10 }) {
  const visibles = agruparResto(filas, maximo)
  const mayor = Math.max(1, ...visibles.map((f) => f.valor))

  return (
    <section className="tarjeta">
      <div className="tarjeta-titulo">
        <h2>{titulo}</h2>
      </div>
      {visibles.length === 0 ? (
        <p className="vacio">
          Todavía no hay historial. Corre <code>uv run monitor-red vigilar</code>.
        </p>
      ) : (
        <ul className="barras" aria-label={titulo}>
          {visibles.map((f) => (
            <li key={f.etiqueta} className="barra-fila">
              <span className="barra-etiqueta" title={f.etiqueta}>
                {f.etiqueta}
              </span>
              <span className="barra-pista">
                <span
                  className="barra"
                  style={{ width: `${(f.valor / mayor) * 100}%` }}
                />
              </span>
              <span className="barra-valor">{f.valor}</span>
              <span className="tooltip" role="tooltip">
                <strong>{f.etiqueta}</strong>
                <br />
                {f.valor} {unidad}
                {f.detalle && (
                  <>
                    <br />
                    {f.detalle}
                  </>
                )}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
