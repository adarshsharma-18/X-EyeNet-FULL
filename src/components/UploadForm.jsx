import { useState, useRef } from 'react'
import { predictDR } from '../services/api'
import ImagePreview from './ImagePreview'

export default function UploadForm({
  onSuccess,
  onError,
  setLoading,
  loading,
  onNewPrediction,
}) {
  const [fundusImage, setFundusImage] = useState(null)
  const [externalImage, setExternalImage] = useState(null)
  const fundusInputRef = useRef(null)
  const externalInputRef = useRef(null)

  const handleImageSelect = (file, type) => {
    if (!file) return

    const validTypes = ['image/jpeg', 'image/png', 'image/webp']
    if (!validTypes.includes(file.type)) {
      onError('Please upload a valid image file (JPEG, PNG, or WebP)')
      return
    }

    const maxSize = 10 * 1024 * 1024
    if (file.size > maxSize) {
      onError('Image size must be less than 10MB')
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      const imageData = {
        file,
        preview: e.target.result,
      }

      if (type === 'fundus') {
        setFundusImage(imageData)
      } else {
        setExternalImage(imageData)
      }
    }
    reader.readAsDataURL(file)
  }

  const handleFundusChange = (e) => {
    handleImageSelect(e.target.files[0], 'fundus')
  }

  const handleExternalChange = (e) => {
    handleImageSelect(e.target.files[0], 'external')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!fundusImage || !externalImage) {
      onError('Please upload both fundus and external eye images')
      return
    }

    setLoading(true)
    try {
      const result = await predictDR(fundusImage.file, externalImage.file)
      onSuccess(result)
      handleReset()
    } catch (error) {
      onError(error.message || 'Failed to process images. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setFundusImage(null)
    setExternalImage(null)
    if (fundusInputRef.current) fundusInputRef.current.value = ''
    if (externalInputRef.current) externalInputRef.current.value = ''
  }

  const handleClear = () => {
    handleReset()
    onNewPrediction()
  }

  return (
    <div className="card p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Upload Images</h2>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Fundus Image (Retinal Image)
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

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={loading || !fundusImage || !externalImage}
            className="btn-primary flex-1 flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-4 h-4 spinner" />
                <span>Processing...</span>
              </>
            ) : (
              <>
                <span>Analyze</span>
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
        </div>

        <p className="text-xs text-gray-500 text-center">
          Supported formats: JPEG, PNG, WebP (Max 10MB)
        </p>
      </form>
    </div>
  )
}
