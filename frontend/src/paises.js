// La API guarda el código del país (US, EC, ...). Aquí se convierte a su
// nombre en español y a la bandera, sin depender de otra librería.

const nombres = new Intl.DisplayNames(['es'], { type: 'region' })

export function nombrePais(codigo, respaldo) {
  if (!codigo) return respaldo || 'Desconocido'
  try {
    return nombres.of(codigo)
  } catch {
    return respaldo || codigo
  }
}

// Cada letra del código se convierte en un "símbolo indicador regional";
// dos juntos forman el emoji de la bandera.
export function bandera(codigo) {
  if (!codigo || codigo.length !== 2) return ''
  return String.fromCodePoint(
    ...[...codigo.toUpperCase()].map((letra) => 0x1f1a5 + letra.charCodeAt(0)),
  )
}
