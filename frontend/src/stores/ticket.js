import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useTicketStore = defineStore('ticket', () => {
  // 从 localStorage 恢复数据
  const savedSearch = localStorage.getItem('ticket_search')
  const savedTrain = localStorage.getItem('ticket_train')
  const savedSeatType = localStorage.getItem('ticket_seat_type')

  const searchParams = ref(savedSearch ? JSON.parse(savedSearch) : {
    from_station_id: null,
    from_station_name: '',
    to_station_id: null,
    to_station_name: '',
    travel_date: '',
  })

  const selectedTrain = ref(savedTrain ? JSON.parse(savedTrain) : null)
  const selectedSeatType = ref(savedSeatType || '')

  function setSearch(params) {
    searchParams.value = { ...searchParams.value, ...params }
    localStorage.setItem('ticket_search', JSON.stringify(searchParams.value))
  }

  function selectTrain(train, seatType) {
    selectedTrain.value = train
    selectedSeatType.value = seatType
    localStorage.setItem('ticket_train', JSON.stringify(train))
    localStorage.setItem('ticket_seat_type', seatType)
  }

  function clear() {
    selectedTrain.value = null
    selectedSeatType.value = ''
    localStorage.removeItem('ticket_train')
    localStorage.removeItem('ticket_seat_type')
  }

  return { searchParams, selectedTrain, selectedSeatType, setSearch, selectTrain, clear }
})
