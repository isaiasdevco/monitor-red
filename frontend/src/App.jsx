import { obtenerActivas } from './api'
import TablaActivas from './components/TablaActivas'
import { useConsulta } from './hooks/useConsulta'

export default function App() {
  const activas = useConsulta(obtenerActivas, 3000)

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

      <TablaActivas conexiones={activas.datos ?? []} />
    </main>
  )
}
