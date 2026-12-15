import { useEffect, useRef, useState } from 'react'
import { marcarAlertaVista, marcarTodasVistas } from '../api'

const formatoHora = new Intl.DateTimeFormat('es', {
  dateStyle: 'short',
  timeStyle: 'short',
})

const hayNotificaciones = typeof Notification !== 'undefined'

// Muestra los programas que se conectaron por primera vez. Si el usuario lo
// permite, también lanza una notificación del navegador por cada alerta nueva.
export default function Alertas({ alertas, alCambiar }) {
  const [permiso, setPermiso] = useState(
    hayNotificaciones ? Notification.permission : 'denied',
  )
  const yaAvisadas = useRef(null)

  useEffect(() => {
    const ids = new Set(alertas.map((a) => a.id))
    // La primera carga solo guarda lo que ya había, para no notificar alertas viejas
    if (yaAvisadas.current === null) {
      yaAvisadas.current = ids
      return
    }
    for (const alerta of alertas) {
      if (!yaAvisadas.current.has(alerta.id) && permiso === 'granted') {
        new Notification('Programa nuevo conectado', {
          body: `${alerta.programa} se conectó a ${alerta.ip_remota}`,
        })
      }
    }
    yaAvisadas.current = ids
  }, [alertas, permiso])

  async function pedirPermiso() {
    setPermiso(await Notification.requestPermission())
  }

  async function marcar(id) {
    await marcarAlertaVista(id)
    alCambiar()
  }

  async function marcarTodas() {
    await marcarTodasVistas()
    alCambiar()
  }

  if (alertas.length === 0) {
    return permiso === 'default' ? (
      <p className="aviso-permiso">
        <button type="button" onClick={pedirPermiso}>
          Activar notificaciones de programas nuevos
        </button>
      </p>
    ) : null
  }

  return (
    <section className="alertas" aria-label="Programas nuevos">
      <div className="tarjeta-titulo">
        <h2>
          {alertas.length === 1
            ? '1 programa nuevo se conectó a internet'
            : `${alertas.length} programas nuevos se conectaron a internet`}
        </h2>
        <button type="button" onClick={marcarTodas}>
          Marcar todas como vistas
        </button>
      </div>
      <ul>
        {alertas.map((a) => (
          <li key={a.id}>
            <span>
              <strong>{a.programa}</strong> → {a.ip_remota}:{a.puerto_remoto}
              <span className="tenue"> · {formatoHora.format(new Date(a.creada))}</span>
            </span>
            <button type="button" onClick={() => marcar(a.id)}>
              Vista
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
