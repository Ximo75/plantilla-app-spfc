import { test, expect } from '@playwright/test'

test('calcular y guardar un aclaramiento', async ({ page }, info) => {
  const nombre = `Paciente inventado E2E ${info.project.name} ${Date.now()}`
  await page.goto('/')
  await expect(page.getByText('No validado para uso clínico')).toBeVisible()
  await page.getByLabel('Paciente (inventado)').fill(nombre)
  await page.getByLabel('Edad (años)').fill('60')
  await page.getByLabel('Peso (kg)').fill('70')
  await page.getByLabel('Creatinina (mg/dL)').fill('1')
  await page.getByRole('button', { name: 'Calcular y guardar' }).click()
  const fila = page.getByRole('row', { name: new RegExp(nombre) })
  await expect(fila).toContainText(/77[.,]8 mL\/min/)
})

test('en el móvil no hay desplazamiento lateral', async ({ page }) => {
  await page.goto('/')
  const ancho = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
  expect(ancho).toBeLessThanOrEqual(0)
})

test('el asistente se abre', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('button', { name: 'Abrir el asistente' }).click()
  await expect(page.getByPlaceholder('Escriba su pregunta')).toBeVisible()
})
