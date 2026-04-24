import { useState, useRef } from 'react'
import { Link } from 'react-router-dom'
import { predictFundus } from '../services/api'
import ImagePreview from '../components/ImagePreview'
import ResultsDisplay from '../components/ResultsDisplay'
import Alert from '../components/Alert'

export default function FundusPage() {
  const [fundusImage, setFundusImage] = useState(null)
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [alert, setAlert] = useState(null)
  const fundusInputRef = useRef(null)

  const handleImageSelect = (file) => {
    if (!file) return

    const validTypes = ['image/jpeg', 'image/png', 'image/webp']
    if (!validTypes.includes(file.type)) {
      setAlert({
        type: 'error',
        message: 'Please upload a valid image file (JPEG, PNG, or WebP)',
      })
      return
    }

    const maxSize = 10 * 1024 * 1024
    if (file.size > maxSize) {
      setAlert({
        type: 'error',
        message: 'Image size must be less than 10MB',
      })
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      setFundusImage({
        file,
        preview: e.target.result,
      })
      setResults(null)
    }
    reader.readAsDataURL(file)
  }

  const handleFundusChange = (e) => {
    handleImageSelect(e.target.files[0])
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!fundusImage) {
      setAlert({
        type: 'error',
        message: 'Please upload a fundus (retinal) image',
      })
      return
    }

    setLoading(true)
    setAlert(null)

    try {
      const data = await predictFundus(fundusImage.file)
      setResults(data)

      let displayConfidence = data.confidence
      if (Array.isArray(data.probabilities) && data.probabilities.length > 0) {
        const probs = data.probabilities
        const stage = data.dr_stage

        if (stage <= 0) {
          displayConfidence = 1 - probs[0]
        } else if (stage >= probs.length) {
          displayConfidence = probs[probs.length - 1]
        } else {
          displayConfidence = probs[stage - 1]
        }
      }

      setAlert({
        type: 'success',
        message: `DR Stage ${data.dr_stage} detected with ${(
          displayConfidence * 100
        ).toFixed(2)}% confidence`,
      })
    } catch (error) {
      setAlert({
        type: 'error',
        message:
          error.message ||
          'Failed to analyze fundus image. Please try again.',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setFundusImage(null)
    setResults(null)
    setAlert(null)
    if (fundusInputRef.current) {
      fundusInputRef.current.value = ''
    }
  }

  const handleNewPrediction = () => {
    setResults(null)
    setAlert(null)
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div>
        {alert && (
          <div className="mb-6">
            <Alert
              type={alert.type}
              message={alert.message}
              onClose={() => setAlert(null)}
            />
          </div>
        )}

        <div className="card p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Fundus Image Analysis
          </h2>
          <p className="text-sm text-gray-600 mb-6">
            Upload a retinal fundus image to predict the Diabetic Retinopathy
            stage using the CORAL model.
          </p>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Fundus (Retinal) Image
              </label>
              <input
                ref={fundusInputRef}
                type="file"
                accept="image/*"
                onChange={handleFundusChange}
                disabled={loading}
                className="input-file"
              />
              {fundusImage && (
                <ImagePreview
                  image={fundusImage.preview}
                  onRemove={() => setFundusImage(null)}
                />
              )}
            </div>

            <div className="flex flex-col gap-3">
              <button
                type="submit"
                disabled={loading || !fundusImage}
                className="btn-primary flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 spinner" />
                    <span>Analyzing fundus image...</span>
                  </>
                ) : (
                  <>
                    <span>Analyze Fundus Image</span>
                    <svg
                      className="w-4 h-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 5l7 7-7 7"
                      />
                    </svg>
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={handleClear}
                disabled={loading}
                className="btn-secondary"
              >
                Clear
              </button>

              <Link
                to="/external-eye"
                className="btn-secondary text-center"
              >
                Back to External Eye Screening
              </Link>
            </div>

            <p className="text-xs text-gray-500 text-center">
              Supported formats: JPEG, PNG, WebP (Max 10MB)
            </p>
          </form>
        </div>
      </div>

      <div>
        {results ? (
          <ResultsDisplay
            results={results}
            onNewPrediction={handleNewPrediction}
          />
        ) : (
          <div className="card p-12 h-full flex items-center justify-center">
            <div className="text-center">
              <div className="text-gray-400 mb-4">
                <svg
                  className="w-16 h-16 mx-auto"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={1.5}
                    d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                  />
                </svg>
              </div>
              <p className="text-gray-600 font-medium">
                Upload a fundus image to see DR stage predictions here
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

