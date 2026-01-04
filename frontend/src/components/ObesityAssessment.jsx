import { useState } from 'react'
import axios from 'axios'
import { motion } from 'framer-motion'
// Note: Intentionally not importing App.css here if it's imported globally in App.jsx or index.jsx, 
// but we'll assume basic styles are available.

const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
}

const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
}

const CheckboxCard = ({ label, active, onClick }) => (
    <div className={`checkbox-card ${active ? 'active' : ''}`} onClick={onClick}>
        <div style={{
            width: '20px', height: '20px', borderRadius: '50%',
            border: active ? '6px solid #3b82f6' : '2px solid #cbd5e1',
            transition: 'all 0.2s'
        }}></div>
        {label}
    </div>
)

const ObesityAssessment = ({ onBack }) => {
    const [formData, setFormData] = useState({
        age: '', gender: 'Male', height: '', weight: '', family_history: false,
        diagnoses: { diabetes: false, hypertension: false, thyroid: false, pcos: false, none: false },
        smoke: false, alcohol: 'Sometimes', exercise: '1-2 Days', high_caloric: false,
        eat_between_meals: 'Sometimes', meals_count: 3, water: 2, monitor_calories: false,
        transport: 'Public_Transportation', tech_use: 3
    })

    const [result, setResult] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const resultDescriptions = {
        'Insufficient Weight': "You are currently underweight. Building muscle mass through a nutrient-dense diet is recommended.",
        'Normal Weight': "Excellent! You are maintaining a healthy weight. Keep up your balanced lifestyle.",
        'Overweight Level I': "A slight deviation from the ideal range. Small daily changes can help you get back on track.",
        'Overweight Level II': "You are approaching the obesity threshold. Prioritize consistent movement and whole foods.",
        'Obesity Type I': "Moderately obese. Structured intervention is recommended to prevent long-term health issues.",
        'Obesity Type II': "Significantly obese. We recommend consulting a specialist for a personalized plan.",
        'Obesity Type III': "High health risk. Immediate professional medical guidance is strongly advised."
    }

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target
        setFormData(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    }

    const toggleDiagnosis = (key) => {
        if (key === 'none') {
            setFormData(prev => ({ ...prev, diagnoses: { diabetes: false, hypertension: false, thyroid: false, pcos: false, none: !prev.diagnoses.none } }))
        } else {
            setFormData(prev => ({ ...prev, diagnoses: { ...prev.diagnoses, [key]: !prev.diagnoses[key], none: false } }))
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true); setError(''); setResult(null)
        await new Promise(r => setTimeout(r, 800))

        const mapExercise = (val) => val === 'Daily' ? 3 : val === '3-4 Days' ? 2 : val === '1-2 Days' ? 1 : 0
        const mapTechUse = (h) => h < 1 ? 0 : h < 3 ? 1 : 2

        const payload = {
            age: formData.age, gender: formData.gender, height: parseFloat(formData.height) / 100,
            weight: formData.weight, family_history: formData.family_history, favc: formData.high_caloric,
            fcvc: 2.0, ncp: formData.meals_count, caec: formData.eat_between_meals, smoke: formData.smoke,
            ch2o: formData.water, scc: formData.monitor_calories, faf: mapExercise(formData.exercise),
            tue: mapTechUse(formData.tech_use), calc: formData.alcohol, mtrans: formData.transport
        }

        try {
            const response = await axios.post('http://127.0.0.1:5000/predict', payload)
            setResult(response.data.prediction)
        } catch (err) {
            setError('Unable to reach user. Ensure backend is active.')
        } finally {
            setLoading(false)
        }
    }

    return (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <button
                onClick={onBack}
                className="mb-4 text-slate-500 hover:text-slate-800 flex items-center gap-2"
                style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '1rem', marginBottom: '1rem' }}
            >
                ← Back to Menu
            </button>

            {!result ? (
                <motion.div variants={containerVariants} initial="hidden" animate="visible" className="glass-card" style={{ maxWidth: '800px', margin: '0 auto' }}>
                    <motion.h1 className="title" variants={itemVariants}>Health Assessment</motion.h1>
                    <motion.p className="subtitle" variants={itemVariants}>Detailed analysis based on lifestyle and medical history.</motion.p>
                    <form onSubmit={handleSubmit}>
                        <div className="section-title">Personal Details</div>
                        <motion.div className="grid-2" variants={itemVariants}>
                            <div><label>Age</label><input type="number" name="age" required value={formData.age} onChange={handleChange} placeholder="Years" /></div>
                            <div><label>Gender</label><select name="gender" value={formData.gender} onChange={handleChange}><option value="Male">Male</option><option value="Female">Female</option></select></div>
                            <div><label>Height (cm)</label><input type="number" name="height" required value={formData.height} onChange={handleChange} placeholder="cm" /></div>
                            <div><label>Weight (kg)</label><input type="number" name="weight" required value={formData.weight} onChange={handleChange} placeholder="kg" /></div>
                        </motion.div>

                        <div className="section-title">Lifestyle</div>
                        <motion.div className="grid-2" variants={itemVariants}>
                            <div><label>Activity</label><select name="exercise" value={formData.exercise} onChange={handleChange}><option value="Never">Sedentary</option><option value="1-2 Days">Light</option><option value="3-4 Days">Moderate</option><option value="Daily">Active</option></select></div>
                            <div><label>History</label><CheckboxCard label="History of Obesity" active={formData.family_history} onClick={() => setFormData(p => ({ ...p, family_history: !p.family_history }))} /></div>
                            <div><label>Diet</label><CheckboxCard label="High Caloric" active={formData.high_caloric} onClick={() => setFormData(p => ({ ...p, high_caloric: !p.high_caloric }))} /></div>
                            <div><label>Smoker</label><CheckboxCard label="Yes" active={formData.smoke} onClick={() => setFormData(p => ({ ...p, smoke: !p.smoke }))} /></div>
                        </motion.div>

                        <motion.button type="submit" className="primary-btn" whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }} disabled={loading} style={{ marginTop: '2rem' }}>
                            {loading ? 'Analyzing...' : 'Generate Report'}
                        </motion.button>
                        {error && <p style={{ color: '#ef4444', marginTop: '1rem' }}>{error}</p>}
                    </form>
                </motion.div>
            ) : (
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="result-card" style={{ maxWidth: '600px', margin: '0 auto' }}>
                    <div className="result-badge">Analysis Complete</div>
                    <h2 className="title" style={{ fontSize: '3rem', marginBottom: '1rem' }}>{result}</h2>
                    <p style={{ fontSize: '1.2rem', color: '#64748b' }}>{resultDescriptions[result]}</p>
                    <motion.button onClick={() => setResult(null)} className="primary-btn" style={{ marginTop: '2rem', background: '#e2e8f0', color: '#1e293b' }}>Recalculate</motion.button>
                </motion.div>
            )}
        </motion.div>
    )
}

export default ObesityAssessment
