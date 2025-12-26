export default function TicketForm() {
  return (
    <form className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">Title</label>
        <input type="text" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">Description</label>
        <textarea rows={4} className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"></textarea>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">Category</label>
        <select className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2">
          <option>IT Support</option>
          <option>HR Request</option>
          <option>Facilities</option>
        </select>
      </div>
      <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700">
        Create Ticket
      </button>
    </form>
  )
}