export default function EventForm() {
  return (
    <form className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">Event Title</label>
        <input type="text" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">Start Date</label>
        <input type="datetime-local" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">End Date</label>
        <input type="datetime-local" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <button type="submit" className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700">
        Create Event
      </button>
    </form>
  )
}