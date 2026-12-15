import {
  obtenerActivas,
  obtenerAlertasPendientes,
  obtenerPaises,
  obtenerProgramas,
} from './api'
import Alertas from './components/Alertas'
import GraficoBarras from './components/GraficoBarras'
import TablaActivas from './components/TablaActivas'
import { useConsulta } from './hooks/useConsulta'
import { bandera, nombrePais } from './paises'

const formatoFecha = new Intl.DateTimeFormat('es', {
  dateStyle: 'short',
  timeStyle: 'short',
})

export default function App() {
  const activas = useConsulta(obtenerActivas, 3000)
  const programas = useConsulta(obtenerProgramas, 10000)
  const paises = useConsulta(obtenerPaises, 10000)
  const alertas = useConsulta(obtenerAlertasPendientes, 5000)

  const filasProgramas = (programas.datos ?? []).map((p) => ({
    etiqueta: p.programa,
    valor: p.destinos,
    detalle: `Última vez: ${formatoFecha.format(new Date(p.ultima_vez))}`,
  }))

  const filasPaises = (paises.datos ?? []).map((p) => ({
    etiqueta: `${bandera(p.codigo_pais)} ${nombrePais(p.codigo_pais, p.pais)}`.trim(),
    valor: p.destinos,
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

      <Alertas alertas={alertas.datos ?? []} alCambiar={alertas.recargar} />

      <div className="graficos">
        <GraficoBarras
          titulo="Destinos por programa"
          unidad="destinos distintos"
          filas={filasProgramas}
        />
        <GraficoBarras
          titulo="Destinos por paÃ­s"
          unidad="destinos"
          filas={filasPaises}
        />
      </div>

      <TablaActivas conexiones={activas.datos ?? []} />
    </main>
  )
}
