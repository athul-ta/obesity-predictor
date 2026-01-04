import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import './index.css'

// Components
import ObesityAssessment from './components/ObesityAssessment'
import BodyFatAnalysis from './components/BodyFatAnalysis'

// Variants for transitions
const pageVariants = {
  initial: { opacity: 0, x: 20 },
  animate: { opacity: 1, x: 0 },
  exit: { opacity: 0, x: -20 }
}

function App() {
  const [currentView, setCurrentView] = useState('home')

  const menuItems = [
    {
      id: 'assessment',
      title: 'Obesity Assessment',
      desc: 'Calculate BMI & Health Risk',
      icon: '📊',
      color: 'bg-blue-500',
      active: true
    },
    {
      id: 'bodyfat',
      title: 'Body Fat Analysis',
      desc: 'Visual Heatmap Estimation',
      icon: '🧘',
      color: 'bg-purple-500',
      active: true
    },
    {
      id: 'calorie',
      title: 'Calorie Calculator',
      desc: 'Track Your Intake',
      icon: '🍎',
      color: 'bg-orange-500',
      active: false // Placeholder
    },
    {
      id: 'ai',
      title: 'AI Health Coach',
      desc: 'Get Personalized Advice',
      icon: '🤖',
      color: 'bg-emerald-500',
      active: false // Placeholder
    }
  ]

  const renderView = () => {
    switch (currentView) {
      case 'assessment':
        return <ObesityAssessment onBack={() => setCurrentView('home')} />
      case 'bodyfat':
        return <BodyFatAnalysis onBack={() => setCurrentView('home')} />
      case 'calorie':
        return (
          <div className="flex flex-col items-center justify-center h-64">
            <h2 className="text-2xl font-bold text-gray-400">Coming Soon</h2>
            <button onClick={() => setCurrentView('home')} className="mt-4 text-blue-500 underline">Back</button>
          </div>
        )
      case 'ai':
        return (
          <div className="flex flex-col items-center justify-center h-64">
            <h2 className="text-2xl font-bold text-gray-400">Coming Soon</h2>
            <button onClick={() => setCurrentView('home')} className="mt-4 text-blue-500 underline">Back</button>
          </div>
        )
      default:
        return (
          <motion.div
            initial="initial" animate="animate" exit="exit" variants={pageVariants}
            className="flex flex-col items-center"
          >
            <h1 className="title" style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>FitLife AI</h1>
            <p className="subtitle" style={{ marginBottom: '3rem' }}>Your personal health intelligence hub.</p>

            <div className="grid-2" style={{ gap: '1.5rem', width: '100%', maxWidth: '800px' }}>
              {menuItems.map((item) => (
                <motion.div
                  key={item.id}
                  whileHover={{ scale: 1.03, translateY: -5 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => item.active ? setCurrentView(item.id) : alert('Feature coming soon!')}
                  className="glass-card"
                  style={{
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    textAlign: 'center',
                    padding: '2rem',
                    opacity: item.active ? 1 : 0.6,
                    border: item.active ? '1px solid rgba(255,255,255,0.4)' : '1px dashed #cbd5e1'
                  }}
                >
                  <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>{item.icon}</div>
                  <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.25rem', fontWeight: 'bold' }}>{item.title}</h3>
                  <p style={{ margin: 0, color: '#64748b' }}>{item.desc}</p>
                </motion.div>
              ))}
            </div>
          </motion.div>
        )
    }
  }

  return (
    <div className="app-container">
      <AnimatePresence mode="wait">
        <motion.div
          key={currentView}
          initial={{ opacity: 0, x: 10 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -10 }}
          transition={{ duration: 0.3 }}
          style={{ width: '100%' }}
        >
          {renderView()}
        </motion.div>
      </AnimatePresence>
    </div>
  )
}

export default App
