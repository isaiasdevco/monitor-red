import { obtenerActivas, obtenerProgramas } from './api'
import GraficoBarras from './components/GraficoBarras'
import TablaActivas from './components/TablaActivas'
import { useConsulta } from './hooks/useConsulta'

const formatoFecha = new Intl.DateTimeFormat('es', {
  dateStyle: 'short',
  timeStyle: 'short',
})

export default function App() {
  const activas = useConsulta(obtenerActivas, 3000)
  const programas = useConsulta(obtenerProgramas, 10000)

  const filasProgramas = (programas.datos ?? []).map((p) => ({
    etiqueta: p.programa,
    valor: p.destinos,
    detalle: `Última vez: ${formatoFecha.format(new Date(p.ultima_vez))}`,
  }))

  return (
    <main>
      <header>
        <h1>Monitor de Red</h1>
        <p>Qué programas de esta PC se conectan a internet</p>
      </header>

      {activas.error && (
        <p className="error" role="alert">
          No se pudo conectar con la API. ¿Está corriendo{' '}
          <code>uv run python manage.py runserver</code>?
        </p>
      )}

      <div className="graficos">
        <GraficoBarras
          titulo="Destinos por programa"
          unidad="destinos distintos"
          filas={filasProgramas}
        />
      </div>

      <TablaActivas conexiones={activas.datos ?? []} />
    </main>
  )
}
