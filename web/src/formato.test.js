import { test } from 'node:test'
import assert from 'node:assert/strict'
import { formatoClCr } from './formato.js'

test('sin dato no se pinta como cero', () => {
  assert.equal(formatoClCr(null), 'sin dato')
  assert.equal(formatoClCr(''), 'sin dato')
})

test('un decimal y unidad', () => {
  assert.match(formatoClCr(77.777), /77[.,]8 mL\/min/)
})
