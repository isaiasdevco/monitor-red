// Deja los primeros `maximo - 1` y suma el resto en una barra "Otros",
// para que el gráfico no crezca sin fin.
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
