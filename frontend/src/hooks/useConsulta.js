import { useCallback, useEffect, useState } from 'react'

// Llama a `consultar` al montar y luego cada `cadaMs` milisegundos.
// Devuelve los datos, el último error y una función para recargar a mano.
export function useConsulta(consultar, cadaMs) {
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState(null)
  const [vuelta, setVuelta] = useState(0)

  useEffect(() => {
    // Si el componente se desmonta mientras espera la respuesta, no se
    // actualiza el estado (evita el aviso de React y datos de otra consulta).
    let cancelada = false

    async function ejecutar() {
      try {
        const resultado = await consultar()
        if (!cancelada) {
          setDatos(resultado)
          setError(null)
        }
      } catch (e) {
        if (!cancelada) setError(e)
      }
    }

    ejecutar()
    const id = setInterval(ejecutar, cadaMs)
    return () => {
      cancelada = true
      clearInterval(id)
    }
  }, [consultar, cadaMs, vuelta])

  const recargar = useCallback(() => setVuelta((v) => v + 1), [])

  return { datos, error, recargar }
}
