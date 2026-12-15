import { useCallback, useEffect, useState } from 'react'

// Llama a `consultar` al montar y luego cada `cadaMs` milisegundos.
// Devuelve los datos, el último error y una función para recargar a mano.
export function useConsulta(consultar, cadaMs) {
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState(null)

  const recargar = useCallback(async () => {
    try {
      setDatos(await consultar())
      setError(null)
    } catch (e) {
      setError(e)
    }
  }, [consultar])

  useEffect(() => {
    recargar()
    const id = setInterval(recargar, cadaMs)
    return () => clearInterval(id)
  }, [recargar, cadaMs])

  return { datos, error, recargar }
}
