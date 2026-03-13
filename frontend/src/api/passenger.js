import api from './index'

export const passengerApi = {
  getPassengers: () => api.get('/passengers/'),
  createPassenger: (data) => api.post('/passengers/', data),
  deletePassenger: (id) => api.delete(`/passengers/${id}`),
}
