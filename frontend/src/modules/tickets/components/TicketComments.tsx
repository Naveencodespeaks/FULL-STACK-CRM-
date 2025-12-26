export default function TicketComments() {
  return (
    <div className="space-y-4">
      <div className="border-l-4 border-blue-500 pl-4">
        <div className="flex justify-between items-start">
          <div>
            <p className="font-semibold">John Doe</p>
            <p className="text-gray-600">I've checked the laptop and it seems to be a hardware issue.</p>
          </div>
          <span className="text-sm text-gray-500">2 hours ago</span>
        </div>
      </div>
    </div>
  )
}