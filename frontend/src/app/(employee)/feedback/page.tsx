export default function FeedbackPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Feedback</h1>
      <div className="bg-white rounded-lg shadow p-6">
        <form className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Subject</label>
            <input type="text" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Message</label>
            <textarea rows={4} className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"></textarea>
          </div>
          <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700">
            Submit Feedback
          </button>
        </form>
      </div>
    </div>
  )
}