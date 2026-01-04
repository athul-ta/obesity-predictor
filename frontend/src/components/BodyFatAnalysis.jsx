import { useState, useRef, useCallback } from 'react';
import Webcam from 'react-webcam';
import axios from 'axios';
import { motion } from 'framer-motion';

const BodyFatAnalysis = ({ onBack }) => {
    const webcamRef = useRef(null);
    const [imgSrc, setImgSrc] = useState(null);
    const [resultImage, setResultImage] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const capture = useCallback(() => {
        const imageSrc = webcamRef.current.getScreenshot();
        setImgSrc(imageSrc);
    }, [webcamRef]);

    const retake = () => {
        setImgSrc(null);
        setResultImage(null);
        setError(null);
    };

    const analyze = async () => {
        if (!imgSrc) return;

        setLoading(true);
        setError(null);

        try {
            // Convert base64 to blob
            const res = await fetch(imgSrc);
            const blob = await res.blob();

            const formData = new FormData();
            formData.append('image', blob, 'capture.jpg');

            const response = await axios.post('http://127.0.0.1:5000/analyze_body_fat', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });

            if (response.data.success) {
                setResultImage(response.data.image_data);
            } else {
                setError(response.data.message || 'Analysis failed.');
            }
        } catch (err) {
            console.error(err);
            setError('Failed to connect to analysis server.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="max-w-4xl mx-auto p-4"
        >
            <button
                onClick={onBack}
                className="mb-4 text-slate-500 hover:text-slate-800 flex items-center gap-2"
                style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '1rem' }}
            >
                ← Back to Menu
            </button>

            <h2 className="title" style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>Body Fat Analysis</h2>

            {/* Warning/Info Card */}
            <div style={{ background: '#eff6ff', borderLeft: '4px solid #3b82f6', padding: '1rem', marginBottom: '2rem', borderRadius: '4px' }}>
                <p style={{ margin: 0, fontSize: '0.9rem', color: '#1e40af' }}>
                    <strong>Note:</strong> This tool uses AI to estimate body shape and highlight distribution.
                    It is a visual simulation, not a medical diagnosis.
                </p>
            </div>

            <div className="grid-2" style={{ gap: '2rem', alignItems: 'start' }}>

                {/* Helper Card */}
                <div style={{ background: 'white', padding: '1.5rem', borderRadius: '16px', boxShadow: '0 4px 20px -2px rgba(0,0,0,0.1)' }}>
                    <h3 style={{ marginTop: 0 }}>Instructions</h3>
                    <ul style={{ paddingLeft: '1.2rem', color: '#64748b' }}>
                        <li>Stand about 6-8 feet away from the camera.</li>
                        <li>Ensure your full body is visible.</li>
                        <li>Wear tight-fitting clothes for best accuracy.</li>
                        <li>Stand in a neutral pose with arms slightly apart.</li>
                    </ul>
                </div>

                {/* Camera Area */}
                <div className="flex flex-col items-center gap-4">
                    {!imgSrc ? (
                        <div style={{ borderRadius: '16px', overflow: 'hidden', boxShadow: '0 10px 30px -5px rgba(0,0,0,0.2)' }}>
                            <Webcam
                                audio={false}
                                ref={webcamRef}
                                screenshotFormat="image/jpeg"
                                width={480}
                                height={360}
                                videoConstraints={{ facingMode: "user" }}
                            />
                        </div>
                    ) : (
                        <div style={{ position: 'relative', borderRadius: '16px', overflow: 'hidden', boxShadow: '0 10px 30px -5px rgba(0,0,0,0.2)' }}>
                            {resultImage ? (
                                <img src={resultImage} alt="Analysis Result" style={{ display: 'block', maxWidth: '100%' }} />
                            ) : (
                                <img src={imgSrc} alt="Captured" style={{ display: 'block', maxWidth: '100%' }} />
                            )}

                            {resultImage && (
                                <div style={{
                                    position: 'absolute', bottom: 0, left: 0, right: 0,
                                    background: 'rgba(0,0,0,0.7)', color: 'white',
                                    padding: '10px', textAlign: 'center', fontWeight: 'bold'
                                }}>
                                    Heatmap Overlay Generated
                                </div>
                            )}
                        </div>
                    )}

                    {error && <div style={{ color: '#ef4444', fontWeight: 'bold' }}>{error}</div>}

                    <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
                        {!imgSrc ? (
                            <button onClick={capture} className="primary-btn">Capture Photo</button>
                        ) : (
                            <>
                                {!resultImage && (
                                    <button
                                        onClick={analyze}
                                        className="primary-btn"
                                        disabled={loading}
                                    >
                                        {loading ? 'Processing...' : 'Analyze Body Shape'}
                                    </button>
                                )}
                                <button
                                    onClick={retake}
                                    className="primary-btn"
                                    style={{ background: '#cbd5e1', color: '#334155' }}
                                >
                                    {resultImage ? 'Start Over' : 'Retake'}
                                </button>
                            </>
                        )}
                    </div>
                </div>

            </div>
        </motion.div>
    );
};

export default BodyFatAnalysis;
