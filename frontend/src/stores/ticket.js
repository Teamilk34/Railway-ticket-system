import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useTicketStore = defineStore('ticket', () => {
  // 查票条件
  const searchParams = ref({
    from_station_id: null,
    from_station_name: '',
    to_station_id: null,
    to_station_name: '',
    travel_date: '',
  })

  // 选中的列车班次
  const selectedTrain = ref(null)
  const selectedSeatType = ref('')

  function setSearch(params) {
    searchParams.value = { ...searchParams.value, ...params }
  }

  function selectTrain(train, seatType) {
    selectedTrain.value = train
    selectedSeatType.value = seatType
  }

  function clear() {
    selectedTrain.value = null
    selectedSeatType.value = ''
  }

  return { searchParams, selectedTrain, selectedSeatType, setSearch, selectTrain, clear }
})
