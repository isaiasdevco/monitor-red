import { describe, expect, it } from 'vitest'
import { agruparResto } from '../graficos'
import { bandera, nombrePais } from '../paises'

describe('agruparResto', () => {
  const filas = [5, 4, 3, 2, 1].map((valor, i) => ({ etiqueta: `p${i}`, valor }))

  it('no cambia nada si caben todas', () => {
    expect(agruparResto(filas, 5)).toEqual(filas)
  })

  it('suma el resto en "Otros"', () => {
    const resultado = agruparResto(filas, 3)

    expect(resultado.map((f) => f.etiqueta)).toEqual(['p0', 'p1', 'Otros (3)'])
    expect(resultado[2].valor).toBe(6)
  })
})

describe('países', () => {
  it('traduce el código al español', () => {
    expect(nombrePais('US')).toBe('Estados Unidos')
    expect(nombrePais('EC')).toBe('Ecuador')
  })

  it('usa el respaldo si no hay código', () => {
    expect(nombrePais('', 'Red local')).toBe('Red local')
    expect(nombrePais(null)).toBe('Desconocido')
  })

  it('arma la bandera con el código', () => {
    expect(bandera('ec')).toBe('🇪🇨')
    expect(bandera('')).toBe('')
  })
})
