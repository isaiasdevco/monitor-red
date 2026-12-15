// Funciones para hablar con la API de Django (ver src/monitor_red/urls.py)

async function pedir(ruta, opciones) {
  const respuesta = await fetch(`/api/${ruta}`, opciones)
  if (!respuesta.ok) {
    throw new Error(`La API respondió ${respuesta.status} en /api/${ruta}`)
  }
  return respuesta.json()
}

export const obtenerActivas = () => pedir('activas/')
export const obtenerProgramas = () => pedir('programas/')
export const obtenerPaises = () => pedir('paises/')
export const obtenerAlertasPendientes = () => pedir('alertas/?pendientes=1')

export const marcarAlertaVista = (id) =>
  pedir(`alertas/${id}/vista/`, { method: 'POST' })

export const marcarTodasVistas = () => pedir('alertas/vistas/', { method: 'POST' })
