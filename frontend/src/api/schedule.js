import api from './index'

export const scheduleApi = {
  searchTrains: (params) => api.get('/schedules/search', { params }),
  getStations: (keyword) => api.get('/schedules/stations', { params: { keyword } }),
  getTodaySchedules: () => api.get('/schedules/today'),
}
