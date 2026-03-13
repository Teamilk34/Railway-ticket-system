import api from './index'

export const orderApi = {
  createOrder: (data) => api.post('/orders/', data),
  getOrders: () => api.get('/orders/'),
  getOrderDetail: (id) => api.get(`/orders/${id}`),
  refundTickets: (id, data) => api.post(`/orders/${id}/refund`, data),
}
