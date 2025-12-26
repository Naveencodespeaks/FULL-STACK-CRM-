import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL

export const assetsApi = {
  getAssets: async () => {
    const response = await axios.get(`${API_URL}/assets`)
    return response.data
  }
}