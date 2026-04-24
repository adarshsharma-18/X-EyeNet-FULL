import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { predictExternalEye } from '../services/api'
import ImagePreview from '../components/ImagePreview'
import Alert from '../components/Alert'

export default function ExternalEyePage() {
  const [externalImage, setExternalImage] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [alert, setAlert] = useState(null)
  const externalInputRef = useRef(null)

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
      setExternalImage({
        file,
        preview: e.target.result,
      })
      setResult(null)
    }
    reader.readAsDataURL(file)
  }

  const handleExternalChange = (e) => {
    handleImageSelect(e.target.files[0])
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!externalImage) {
      setAlert({
        type: 'error',
        message: 'Please upload an external eye image',
      })
      return
    }

    setLoading(true)
    setAlert(null)

    try {
      const data = await predictExternalEye(externalImage.file)
      setResult(data)

      const label = (data.label || '').toLowerCase()
      const isNormal = label === 'normal'

      setAlert({
        type: 'success',
        message: isNormal
          ? `External eye appears NORMAL (${Math.round(
              (data.confidence || 0) * 100,
            )}% confidence)`
          : `External eye appears ABNORMAL (${Math.round(
              (data.confidence || 0) * 100,
            )}% confidence)`,
      })
    } catch (error) {
      setAlert({
        type: 'error',
        message:
          error.message ||
          'Failed to analyze external eye image. Please try again.',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleClear = () => {
    setExternalImage(null)
    setResult(null)
    setAlert(null)
    if (externalInputRef.current) {
      externalInputRef.current.value = ''
    }
  }

  const classificationLabel = (result?.label || '').toLowerCase()
  const isAbnormal = classificationLabel === 'abnormal'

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
            External Eye Screening
          </h2>
          <p className="text-sm text-gray-600 mb-6">
            Upload an external eye image to classify it as NORMAL or ABNORMAL.
          </p>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                External Eye Image
              </label>
              <input
                ref={externalInputRef}
                type="file"
                accept="image/*"
                onChange={handleExternalChange}
                disabled={loading}
                className="input-file"
              />
              {externalImage && (
                <ImagePreview
                  image={externalImage.preview}
                  onRemove={() => setExternalImage(null)}
                />
              )}
            </div>

            <div className="flex flex-col gap-3">
              <button
                type="submit"
                disabled={loading || !externalImage}
                className="btn-primary flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 spinner" />
                    <span>Analyzing external eye...</span>
                  </>
                ) : (
                  <>
                    <span>Analyze External Eye</span>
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
                to="/fundus"
                className="btn-secondary text-center"
              >
                Got a fungus image? Move directly to it
              </Link>
            </div>

            <p className="text-xs text-gray-500 text-center">
              Supported formats: JPEG, PNG, WebP (Max 10MB)
            </p>
          </form>
        </div>
      </div>

      <div>
        {result ? (
          <div className="card p-8 h-full flex flex-col justify-between">
            <div>
              <h3 className="text-xl font-bold text-gray-900 mb-4">
                External Eye Classification
              </h3>
              <p className="text-sm text-gray-600 mb-6">
                The model classifies the external eye image as:
              </p>

              <div className="border-l-4 border-cyan-600 pl-6 py-4 bg-cyan-50 rounded-r-lg mb-6">
                <p className="text-sm font-medium text-cyan-700 mb-1">
                  Classification
                </p>
                <p className="text-3xl font-bold text-cyan-900 uppercase">
                  {classificationLabel || 'Unknown'}
                </p>
                {typeof result.confidence === 'number' && (
                  <p className="text-sm text-cyan-800 mt-2">
                    Confidence:{' '}
                    <span className="font-semibold">
                      {(result.confidence * 100).toFixed(2)}%
                    </span>
                  </p>
                )}
              </div>

              {isAbnormal && (
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
                  <p className="text-sm font-medium text-yellow-900 mb-1">
                    Next Step
                  </p>
                  <p className="text-sm text-yellow-800">
                    The external eye appears abnormal. You can now proceed to
                    upload a fundus (retinal) image for detailed DR analysis.
                  </p>
                </div>
              )}
            </div>

            <Link
              to="/fundus"
              className="w-full btn-primary text-center mt-6"
            >
              Go to Fundus Image Analysis
            </Link>
          </div>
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
                Upload an external eye image to see the classification here
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

