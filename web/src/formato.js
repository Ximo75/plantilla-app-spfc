// Funciones puras de la pantalla: se prueban con «npm test» (node --test).
export function formatoClCr(valor) {
  if (valor === null || valor === undefined || valor === '') return 'sin dato'
  return `${Number(valor).toLocaleString('es-PE', { maximumFractionDigits: 1 })} mL/min`
}
