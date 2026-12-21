import { test } from 'node:test'
import assert from 'node:assert/strict'
import { formatoClCr, trozosMarkdown } from './formato.js'

test('sin dato no se pinta como cero', () => {
  assert.equal(formatoClCr(null), 'sin dato')
  assert.equal(formatoClCr(''), 'sin dato')
})

test('un decimal y unidad', () => {
  assert.match(formatoClCr(77.777), /77[.,]8 mL\/min/)
})

test('markdown mínimo: negrita y código, sin HTML', () => {
  assert.deepEqual(trozosMarkdown('a **b** `c` <i>'), [
    { tipo: 'txt', texto: 'a ' }, { tipo: 'b', texto: 'b' }, { tipo: 'txt', texto: ' ' },
    { tipo: 'code', texto: 'c' }, { tipo: 'txt', texto: ' <i>' }])
})
