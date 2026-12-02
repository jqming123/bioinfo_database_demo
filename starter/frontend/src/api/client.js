import axios from 'axios'
import { API_BASE_URL } from './baseUrl'

export default axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000
})
