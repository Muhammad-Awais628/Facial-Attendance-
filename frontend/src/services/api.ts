// helps to communicate components with backend not gonna create again just use this
import axios from "axios";
const api = axios.create({
    baseURL:import.meta.env.VITE_API_BASE_URL,
    headers:{
        "Content-Type":"application/json"
    }
})
export default api