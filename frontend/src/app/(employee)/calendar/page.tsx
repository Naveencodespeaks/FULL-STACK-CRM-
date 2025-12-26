export default function CalendarPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Calendar</h1>
      <div className="bg-white rounded-lg shadow p-6">
        <div className="grid grid-cols-7 gap-1 mb-4">
          {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
            <div key={day} className="p-2 text-center font-semibold text-gray-700">
              {day}
            </div>
          ))}
        </div>
        <div className="grid grid-cols-7 gap-1">
          {Array.from({ length: 35 }, (_, i) => (
            <div key={i} className="p-2 h-20 border border-gray-200 hover:bg-gray-50">
              {i + 1 <= 31 ? i + 1 : ''}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}