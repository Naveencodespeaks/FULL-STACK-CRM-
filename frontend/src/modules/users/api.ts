import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL

export const usersApi = {
  getUsers: async () => {
    const response = await axios.get(`${API_URL}/users`)
    return response.data
  },
  
  createUser: async (userData: any) => {
    const response = await axios.post(`${API_URL}/users`, userData)
    return response.data
  },
  
  updateUser: async (id: number, userData: any) => {
    const response = await axios.put(`${API_URL}/users/${id}`, userData)
    return response.data
  },
  
  deleteUser: async (id: number) => {
    const response = await axios.delete(`${API_URL}/users/${id}`)
    return response.data
  }
}