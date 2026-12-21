import { useEffect, useState } from 'react'
import { formatoClCr } from './formato.js'
import Asistente from './Asistente.jsx'

const VACIO = { paciente: '', edad: '', peso_kg: '', creatinina_mg_dl: '', sexo: 'H' }

export default function App() {
  const [form, setForm] = useState(VACIO)
  const [filas, setFilas] = useState(null)   // null = no lo sé todavía; [] = vacío de verdad
  const [error, setError] = useState('')

  async function cargar() {
    try {
      const r = await fetch('/api/clcr')
      if (!r.ok) throw new Error(`La API respondió ${r.status}`)
      setFilas(await r.json())
    } catch (e) {
      setFilas(null)
      setError(`No se pudo leer la lista: ${e.message}`)
    }
  }

  useEffect(() => { cargar() }, [])

  async function enviar(ev) {
    ev.preventDefault()
    setError('')
    const r = await fetch('/api/clcr', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...form, edad: +form.edad, peso_kg: +form.peso_kg,
                             creatinina_mg_dl: +form.creatinina_mg_dl }),
    })
    if (!r.ok) { setError('Revise los datos: alguno no es válido.'); return }
    setForm(VACIO)
    cargar()
  }

  const campo = (k) => ({ value: form[k], onChange: (e) => setForm({ ...form, [k]: e.target.value }) })

  return (
    <main>
      <header>
        <h1>Mi aplicación SPFC</h1>
        <p className="aviso">Ejemplo docente con pacientes inventados. No validado para uso clínico.</p>
      </header>

      <section className="tarjeta">
        <h2>Aclaramiento de creatinina (Cockcroft-Gault)</h2>
        <form onSubmit={enviar}>
          <label>Paciente (inventado)<input required {...campo('paciente')} /></label>
          <label>Edad (años)<input required type="number" {...campo('edad')} /></label>
          <label>Peso (kg)<input required type="number" step="any" {...campo('peso_kg')} /></label>
          <label>Creatinina (mg/dL)<input required type="number" step="any" {...campo('creatinina_mg_dl')} /></label>
          <label>Sexo
            <select {...campo('sexo')}><option value="H">Hombre</option><option value="M">Mujer</option></select>
          </label>
          <button type="submit">Calcular y guardar</button>
        </form>
        {error && <p className="error">{error}</p>}
      </section>

      <section className="tarjeta">
        <h2>Cálculos guardados</h2>
        {filas === null && !error && <p>Cargando…</p>}
        {filas && filas.length === 0 && <p>Todavía no hay cálculos.</p>}
        {filas && filas.length > 0 && (
          <div className="tabla-scroll"><table>
            <thead><tr><th>Paciente</th><th>Edad</th><th>Peso</th><th>Cr</th><th>Sexo</th><th>ClCr</th></tr></thead>
            <tbody>
              {filas.map((f) => (
                <tr key={f.id}>
                  <td>{f.paciente}</td><td>{f.edad}</td><td>{f.peso_kg} kg</td>
                  <td>{f.creatinina_mg_dl} mg/dL</td><td>{f.sexo}</td><td><b>{formatoClCr(f.clcr_ml_min)}</b></td>
                </tr>
              ))}
            </tbody>
          </table></div>
        )}
      </section>
      <Asistente />
    </main>
  )
}
