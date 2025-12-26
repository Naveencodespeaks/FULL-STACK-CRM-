export default function TicketFeedback() {
  return (
    <div className="bg-gray-50 rounded-lg p-4">
      <h4 className="font-semibold mb-3">Rate this resolution</h4>
      <div className="flex space-x-2 mb-3">
        {[1, 2, 3, 4, 5].map((star) => (
          <button key={star} className="text-yellow-400 hover:text-yellow-500">
            ★
          </button>
        ))}
      </div>
      <textarea
        placeholder="Leave your feedback..."
        className="w-full border border-gray-300 rounded-md px-3 py-2"
        rows={3}
      ></textarea>
      <button className="mt-2 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700">
        Submit Feedback
      </button>
    </div>
  )
}