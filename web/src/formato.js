// Funciones puras de la pantalla: se prueban con «npm test» (node --test).
export function formatoClCr(valor) {
  if (valor === null || valor === undefined || valor === '') return 'sin dato'
  return `${Number(valor).toLocaleString('es-PE', { maximumFractionDigits: 1 })} mL/min`
}

// Markdown mínimo de las respuestas del asistente: **negrita** y `código`, sin HTML (no se inyecta nada).
export function trozosMarkdown(texto) {
  return String(texto ?? '').split(/(\*\*[^*]+\*\*|`[^`]+`)/g).filter(Boolean).map((t) =>
    t.startsWith('**') ? { tipo: 'b', texto: t.slice(2, -2) }
      : t.startsWith('`') ? { tipo: 'code', texto: t.slice(1, -1) } : { tipo: 'txt', texto: t })
}
