const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const FUNDUS_API_URL =
  import.meta.env.VITE_FUNDUS_API_URL || 'http://localhost:8001'
const EXTERNAL_API_URL =
  import.meta.env.VITE_EXTERNAL_API_URL || 'http://localhost:8002'

export const predictDR = async (fundusFile, externalFile) => {
  try {
    const formData = new FormData()
    formData.append('fundus_image', fundusFile)
    formData.append('external_eye_image', externalFile)

    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(
        errorData.detail || `HTTP Error: ${response.status}`
      )
    }

    const data = await response.json()

    if (data.heatmap_url) {
      data.heatmap_url = `${API_BASE_URL}${data.heatmap_url}`
    }

    return data
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        'Failed to connect to the server. Make sure the API is running.'
      )
    }
    throw error
  }
}

export const predictExternalEye = async (externalFile) => {
  try {
    const formData = new FormData()
    formData.append('external_eye_image', externalFile)

    const response = await fetch(`${EXTERNAL_API_URL}/predict_external_eye`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => null)
      throw new Error(
        errorData?.detail || `HTTP Error: ${response.status}`,
      )
    }

    return await response.json()
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        'Failed to connect to the external-eye server. Make sure the API is running.',
      )
    }
    throw error
  }
}

export const predictFundus = async (fundusFile) => {
  try {
    const formData = new FormData()
    formData.append('fundus_image', fundusFile)

    const response = await fetch(`${FUNDUS_API_URL}/predict_fundus`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => null)
      throw new Error(
        errorData?.detail || `HTTP Error: ${response.status}`,
      )
    }

    return await response.json()
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        'Failed to connect to the fundus server. Make sure the fundus API is running.',
      )
    }
    throw error
  }
}

export const checkHealth = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`)

    if (!response.ok) {
      throw new Error(`HTTP Error: ${response.status}`)
    }

    return await response.json()
  } catch (error) {
    console.error('Health check failed:', error)
    return null
  }
}
