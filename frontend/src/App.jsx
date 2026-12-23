
import { useState } from 'react'
import {
  Atom,
  Calculator,
  MessageSquare,
  Moon,
  Sun,
  Activity,
  Menu,
  X,
  ArrowRight,
  Sparkles
} from 'lucide-react'

import CalculatorPage from './Calculator'
import Assistant from './Assistant'
import './App.css'

function App() {
  const [theme, setTheme] = useState('light')
  const [activePage, setActivePage] = useState('Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const navigation = [
    { name: 'Dashboard', icon: Activity },
    { name: 'Calculators', icon: Calculator },
    { name: 'AI Assistant', icon: MessageSquare }
  ]

  const navigateTo = (page) => {
    setActivePage(page)
    setSidebarOpen(false)
  }

  return (
    <div className={`app ${theme}`}>

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>

        <div className="brand">
          <div className="brand-icon">
            <Atom size={25} />
          </div>

          <div className="brand-text">
            <h2>MechAI</h2>
            <span>ENGINEERING INTELLIGENCE</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="workspace-label">
          WORKSPACE
        </div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? 'active' : ''
                }`}
                onClick={() => navigateTo(item.name)}
              >
                <Icon size={19} strokeWidth={1.9} />
                <span>{item.name}</span>

                {activePage === item.name && (
                  <span className="nav-active-indicator" />
                )}
              </button>
            )
          })}
        </nav>

      </aside>

      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Main Content */}
      <main className="main-content">

        {/* Top Navbar */}
        <header className="topbar">

          <div className="topbar-left">

            <button
              className="mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={21} />
            </button>

            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-divider">/</span>
              <strong>{activePage}</strong>
            </div>

          </div>

          <div className="topbar-actions">
            <button
              className="theme-toggle"
              onClick={() =>
                setTheme(theme === 'light' ? 'dark' : 'light')
              }
              aria-label="Toggle theme"
              title="Switch theme"
            >
              {theme === 'light' ? (
                <Moon size={19} />
              ) : (
                <Sun size={19} />
              )}
            </button>
          </div>

        </header>

        {/* Simplified Dashboard */}
        {activePage === 'Dashboard' && (

          <section className="dashboard">

            <div className="welcome-section">

              <div>
                <div className="eyebrow">
                  <Sparkles size={15} />
                  MECHANICAL ENGINEERING WORKSPACE
                </div>

                <h1>
                  Welcome to <span>MechAI.</span>
                </h1>

                <p>
                  Your workspace for mechanical engineering calculations
                  and AI-powered problem solving.
                </p>
              </div>

              <div className="welcome-actions">
                <button
                  className="primary-button"
                  onClick={() => navigateTo('AI Assistant')}
                >
                  <MessageSquare size={18} />
                  Open AI Assistant
                  <ArrowRight size={17} />
                </button>
              </div>

            </div>

            <div className="section-heading">
              <div>
                <h2>Get started</h2>
                <p>Choose how you want to solve your problem.</p>
              </div>
            </div>

            <div className="calculator-grid">

              <button
                className="calculator-card"
                onClick={() => navigateTo('Calculators')}
              >
                <div className="calculator-icon">
                  <Calculator size={22} />
                </div>

                <div className="card-arrow">
                  <ArrowRight size={17} />
                </div>

                <h3>Engineering Calculators</h3>

                <p>
                  Use dedicated calculators for common mechanical
                  engineering formulas.
                </p>

                <div className="formula">
                  Explore calculators
                </div>
              </button>

              <button
                className="calculator-card"
                onClick={() => navigateTo('AI Assistant')}
              >
                <div className="calculator-icon">
                  <MessageSquare size={22} />
                </div>

                <div className="card-arrow">
                  <ArrowRight size={17} />
                </div>

                <h3>AI Engineering Assistant</h3>

                <p>
                  Describe engineering problems in natural language
                  and receive step-by-step explanations.
                </p>

                <div className="formula">
                  Ask MechAI
                </div>
              </button>

            </div>

          </section>

        )}

        {/* Calculators */}
        {activePage === 'Calculators' && (
          <CalculatorPage />
        )}

        {/* AI Assistant */}
        {activePage === 'AI Assistant' && (
          <Assistant />
        )}

      </main>

    </div>
  )
}

export default App
