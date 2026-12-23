
import { useState } from 'react'
import axios from 'axios'
import {
  Calculator as CalculatorIcon,
  ArrowRight,
  LoaderCircle,
  Activity,
  Ruler,
  Atom,
  ShieldCheck,
  Waves,
  RotateCw,
  CheckCircle2,
  AlertCircle
} from 'lucide-react'
const API_URL = `${import.meta.env.VITE_API_URL}/api`
const calculatorOptions = [
  {
    name: 'Stress Calculator',
    shortName: 'Stress',
    endpoint: '/stress',
    formula: 'σ = F / A',
    description: 'Calculate normal stress from applied force and cross-sectional area.',
    icon: Activity,
    category: 'Mechanics',
    fields: [
      { name: 'force', label: 'Applied Force', unitKey: 'force_unit', options: ['N', 'kN'] },
      { name: 'area', label: 'Cross-sectional Area', unitKey: 'area_unit', options: ['mm2', 'm2'] }
    ]
  },
  {
    name: 'Strain Calculator',
    shortName: 'Strain',
    endpoint: '/strain',
    formula: 'ε = ΔL / L₀',
    description: 'Determine the deformation of a material relative to its original length.',
    icon: Ruler,
    category: 'Mechanics',
    fields: [
      { name: 'change_length', label: 'Change in Length', unitKey: 'change_length_unit', options: ['mm', 'm'] },
      { name: 'original_length', label: 'Original Length', unitKey: 'original_length_unit', options: ['mm', 'm'] }
    ]
  },
  {
    name: "Young's Modulus",
    shortName: 'Elastic Modulus',
    endpoint: '/youngs-modulus',
    formula: 'E = σ / ε',
    description: 'Calculate the elastic modulus and understand material stiffness.',
    icon: Atom,
    category: 'Material Properties',
    fields: [
      { name: 'stress', label: 'Stress', unitKey: 'stress_unit', options: ['MPa', 'GPa'] },
      { name: 'strain', label: 'Strain', unit: 'Dimensionless' }
    ]
  },
  {
    name: 'Factor of Safety',
    shortName: 'Safety Factor',
    endpoint: '/factor-of-safety',
    formula: 'FOS = S / σ',
    description: 'Evaluate the safety margin of an engineering component.',
    icon: ShieldCheck,
    category: 'Design',
    fields: [
      { name: 'failure_strength', label: 'Failure Strength', unitKey: 'failure_strength_unit', options: ['MPa', 'GPa'] },
      { name: 'working_stress', label: 'Working Stress', unitKey: 'working_stress_unit', options: ['MPa', 'GPa'] }
    ]
  },
  {
    name: 'Spring Stiffness',
    shortName: 'Spring Stiffness',
    endpoint: '/spring-stiffness',
    formula: 'k = F / δ',
    description: 'Determine spring stiffness using applied force and deflection.',
    icon: Waves,
    category: 'Mechanics',
    fields: [
      { name: 'force', label: 'Applied Force', unitKey: 'force_unit', options: ['N', 'kN'] },
      { name: 'deflection', label: 'Deflection', unitKey: 'deflection_unit', options: ['mm', 'm'] }
    ]
  },
  {
    name: 'Torsion Calculator',
    shortName: 'Torsion',
    endpoint: '/torsion',
    formula: 'J = πd⁴/32, τmax = Tr/J, θ = TL/JG',
    description: 'Calculate polar moment of inertia, maximum shear stress, and angle of twist in a solid circular shaft.',
    icon: RotateCw,
    category: 'Mechanics',
    fields: [
      { name: 'torque', label: 'Applied Torque', unitKey: 'torque_unit', options: ['N.m', 'kN.m'] },
      { name: 'diameter', label: 'Shaft Diameter', unitKey: 'diameter_unit', options: ['mm', 'm'] },
      { name: 'length', label: 'Shaft Length', unitKey: 'length_unit', options: ['mm', 'm'] },
      { name: 'shear_modulus', label: 'Shear Modulus', unitKey: 'shear_modulus_unit', options: ['MPa', 'GPa'] }
    ]
  }
]

const defaultUnits = {
  force_unit: 'N',
  area_unit: 'mm2',
  change_length_unit: 'mm',
  original_length_unit: 'mm',
  stress_unit: 'MPa',
  failure_strength_unit: 'MPa',
  working_stress_unit: 'MPa',
  deflection_unit: 'mm',
  torque_unit: 'N.m',
  diameter_unit: 'mm',
  length_unit: 'mm',
  shear_modulus_unit: 'MPa'
}

function Calculator() {
  const [selectedCalculator, setSelectedCalculator] = useState(0)
  const [inputs, setInputs] = useState({})
  const [selectedUnits, setSelectedUnits] = useState(defaultUnits)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const currentCalculator = calculatorOptions[selectedCalculator]
  const CurrentIcon = currentCalculator.icon

  function handleInputChange(fieldName, value) {
    setInputs(previous => ({
      ...previous,
      [fieldName]: value
    }))
    setResult(null)
    setError('')
  }

  function handleUnitChange(unitKey, value) {
    setSelectedUnits(previous => ({
      ...previous,
      [unitKey]: value
    }))
    setResult(null)
    setError('')
  }

  async function handleCalculate(event) {
    event.preventDefault()
    setLoading(true)
    setResult(null)
    setError('')

    try {
      const requestData = {
        ...Object.fromEntries(
          currentCalculator.fields.map(field => [
            field.name,
            Number(inputs[field.name])
          ])
        ),
        ...Object.fromEntries(
          currentCalculator.fields
            .filter(field => field.unitKey)
            .map(field => [
              field.unitKey,
              selectedUnits[field.unitKey]
            ])
        )
      }

      const response = await axios.post(
  `${API_URL}/calculate${currentCalculator.endpoint}`,
  requestData
)

      setResult(response.data)
    } catch (err) {
      if (err.response?.data?.detail) {
        setError(
          typeof err.response.data.detail === 'string'
            ? err.response.data.detail
            : 'Please enter valid positive numbers in all fields.'
        )
      } else {
        setError(
          'Unable to connect to the backend. Please check whether the Python server is running.'
        )
      }
    } finally {
      setLoading(false)
    }
  }

  function handleCalculatorChange(index) {
    setSelectedCalculator(index)
    setInputs({})
    setResult(null)
    setError('')
  }

  function formatNumber(value, digits = 4) {
    const number = Number(value)

    if (!Number.isFinite(number)) return value

    return number.toLocaleString('en-US', {
      maximumFractionDigits: digits
    })
  }

  function getUnitLabel(option) {
    const labels = {
      mm2: 'mm²',
      m2: 'm²'
    }

    return labels[option] || option
  }

  function formatResultLabel(value) {
    return String(value)
      .replaceAll('_', ' ')
      .replace(/\b\w/g, letter => letter.toUpperCase())
  }

  function getAdditionalResults() {
    const additional = result?.additional_results

    if (!additional) return []

    if (Array.isArray(additional)) {
      return additional.map((item, index) => ({
        key: item.label || item.name || `result-${index}`,
        label: item.label || item.name || `Additional Result ${index + 1}`,
        value: item.value ?? item.result,
        unit: item.unit || ''
      }))
    }

    if (typeof additional === 'object') {
      return Object.entries(additional).map(([key, item]) => {
        if (key === 'angle_of_twist' && item && typeof item === 'object') {
          return {
            key,
            label: 'Angle of Twist',
            value: `${formatNumber(item.radians)} rad / ${formatNumber(item.degrees)}°`,
            unit: ''
          }
        }

        if (item !== null && typeof item === 'object') {
          return {
            key,
            label: item.label || item.name || formatResultLabel(key),
            value: item.value ?? item.result,
            unit: item.unit || ''
          }
        }

        return {
          key,
          label: formatResultLabel(key),
          value: item,
          unit: ''
        }
      })
    }

    return []
  }

  const additionalResults = getAdditionalResults()

  const isFormValid = currentCalculator.fields.every(field => {
    const value = inputs[field.name]

    return (
      value !== undefined &&
      value !== '' &&
      Number.isFinite(Number(value)) &&
      Number(value) > 0
    )
  })

  return (
    <section className="calculator-page">

      <div className="calculator-page-heading">
        <div className="eyebrow">
          <CalculatorIcon size={15} />
          ENGINEERING TOOLS
        </div>

        <h1>Engineering Calculators</h1>
        <p>Reliable calculations for everyday mechanical engineering problems.</p>
      </div>

      <div className="calculator-workspace">

        <aside className="calculator-selector">
          <div className="selector-heading">
            <span>CALCULATORS</span>
            <span className="calculator-count">06</span>
          </div>

          <p className="selector-description">Select a calculation</p>

          <div className="calculator-options-list">
            {calculatorOptions.map((calculator, index) => {
              const Icon = calculator.icon
              const active = selectedCalculator === index

              return (
                <button
                  key={calculator.name}
                  className={`calculator-option ${active ? 'selected' : ''}`}
                  onClick={() => handleCalculatorChange(index)}
                >
                  <span className="option-icon">
                    <Icon size={19} />
                  </span>

                  <span className="option-text">
                    <strong>{calculator.shortName}</strong>
                    <small>{calculator.category}</small>
                  </span>

                  <span className="option-arrow">
                    <ArrowRight size={16} />
                  </span>
                </button>
              )
            })}
          </div>
        </aside>

        <div className="calculator-form-panel">

          <div className="calculator-form-heading">
            <div className="calculator-icon">
              <CurrentIcon size={24} />
            </div>

            <div className="calculator-title-content">
              <span className="calculator-category">
                {currentCalculator.category}
              </span>
              <h2>{currentCalculator.name}</h2>
              <p>{currentCalculator.description}</p>
            </div>
          </div>

          <div className="formula-display">
            <div>
              <span className="formula-label">GOVERNING EQUATION</span>
              <h2>{currentCalculator.formula}</h2>
            </div>

            <div className="formula-symbol">
              <Atom size={25} />
            </div>
          </div>

          <form onSubmit={handleCalculate}>
            <div className="input-section-heading">
              <div>
                <h3>Input parameters</h3>
                <p>Enter the required engineering values.</p>
              </div>

              <span className="required-label">* Required fields</span>
            </div>

            <div className="calculator-input-grid">
              {currentCalculator.fields.map((field, index) => (
                <div className="calculator-input-group" key={field.name}>
                  <label htmlFor={field.name}>
                    <span className="input-number">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                    {field.label}
                  </label>

                  <div className="input-with-unit">
                    <input
                      id={field.name}
                      type="number"
                      step="any"
                      min="0"
                      placeholder="Enter value"
                      value={inputs[field.name] ?? ''}
                      onChange={event =>
                        handleInputChange(field.name, event.target.value)
                      }
                      required
                    />

                    {field.options ? (
                      <select
                        aria-label={`${field.label} unit`}
                        value={selectedUnits[field.unitKey]}
                        onChange={event =>
                          handleUnitChange(field.unitKey, event.target.value)
                        }
                      >
                        {field.options.map(option => (
                          <option key={option} value={option}>
                            {getUnitLabel(option)}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <span>{field.unit}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>

            <div className="calculation-actions">
              <button
                type="submit"
                className={`primary-button calculate-button ${
                  result ? 'calculated' : ''
                }`}
                disabled={loading || !isFormValid}
              >
                {loading ? (
                  <>
                    <LoaderCircle size={18} className="calculating-spinner" />
                    Calculating...
                  </>
                ) : result ? (
                  <>
                    <CheckCircle2 size={18} />
                    Calculated
                  </>
                ) : (
                  <>
                    Calculate result
                    <ArrowRight size={18} />
                  </>
                )}
              </button>
            </div>
          </form>

          {error && (
            <div className="calculation-error">
              <AlertCircle size={18} />
              <span>{error}</span>
            </div>
          )}

          {/* Compact calculation result */}
          {result && (
            <div className="compact-engineering-result">

              <div className="compact-result-heading">
                <strong>{result.calculator} Result</strong>
                <span>
                  <CheckCircle2 size={14} />
                  Calculated
                </span>
              </div>

              <div className="compact-primary-result">
                <span>
                  {result.calculator === 'Torsion'
                    ? 'Maximum Shear Stress'
                    : 'Final Result'}
                </span>

                <strong>
                  {formatNumber(result.result)} <small>{result.unit}</small>
                </strong>
              </div>

              {result.calculator === 'Torsion' && (
                <div className="compact-metrics">
                  <div>
                    <span>Polar Moment</span>
                    <strong>{formatNumber(result.polar_moment)} mm⁴</strong>
                  </div>

                  <div>
                    <span>Angle of Twist</span>
                    <strong>{formatNumber(result.angle_radians)} rad</strong>
                    <small>{formatNumber(result.angle_degrees)}°</small>
                  </div>
                </div>
              )}

              {result.calculator !== 'Torsion' &&
                additionalResults.length > 0 && (
                  <div className="compact-metrics">
                    {additionalResults.map(item => (
                      <div key={item.key}>
                        <span>{item.label}</span>
                        <strong>
                          {item.value !== undefined && item.value !== null
                            ? item.value
                            : '—'}{' '}
                          {item.unit}
                        </strong>
                      </div>
                    ))}
                  </div>
                )}

              <div className="compact-details">

                <div className="compact-detail-row">
                  <span>Formula</span>
                  <strong>{result.formula}</strong>
                </div>

                <div className="compact-detail-row">
                  <span>Substitution</span>
                  <strong>{result.substitution}</strong>
                </div>

                {result.original_input && (
                  <div className="compact-detail-row">
                    <span>Given values</span>
                    <strong>
                      {Object.entries(result.original_input)
                        .filter(([key]) => !key.endsWith('_unit'))
                        .map(([key, value]) => {
                          const unit = result.original_input[`${key}_unit`]
                          return `${formatResultLabel(key)}: ${value}${unit ? ` ${getUnitLabel(unit)}` : ''}`
                        })
                        .join(' , ')}
                    </strong>
                  </div>
                )}

                {result.conversions?.length > 0 && (
                  <div className="compact-detail-row">
                    <span>Unit conversions</span>
                    <strong>
                      {result.conversions
                        .filter(item => item.original !== item.converted)
                        .map(item => `${item.original} → ${item.converted}`)
                        .join(' , ') || 'No conversions required'}
                    </strong>
                  </div>
                )}

              </div>
            </div>
          )}

        </div>
      </div>
    </section>
  )
}

export default Calculator
