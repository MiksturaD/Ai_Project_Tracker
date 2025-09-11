// frontend/components/TaskList.js
import { useState } from 'react'

export default function TaskList({ tasks, onTaskUpdate }) {
  const [updatingTaskId, setUpdatingTaskId] = useState(null)

  const statusOptions = [
    { value: 'pending', label: 'Ожидает', color: 'bg-gray-100 text-gray-800' },
    { value: 'in_progress', label: 'В работе', color: 'bg-yellow-100 text-yellow-800' },
    { value: 'completed', label: 'Готово', color: 'bg-green-100 text-green-800' },
  ]

  const getStatusMeta = (status) => statusOptions.find(s => s.value === status) || statusOptions[0]

  const handleChange = async (taskId, newStatus) => {
    try {
      setUpdatingTaskId(taskId)
      await onTaskUpdate(taskId, newStatus)
    } finally {
      setUpdatingTaskId(null)
    }
  }

  return (
    <div className="space-y-4">
      {tasks.map(task => {
        const meta = getStatusMeta(task.status)
        return (
          <div key={task.id} className="flex items-start justify-between p-4 border border-gray-200 rounded-md">
            <div className="pr-4">
              <p className="text-sm text-gray-900">{task.description}</p>
              <span className={`inline-flex mt-2 px-2 py-1 text-xs font-medium rounded ${meta.color}`}>
                {meta.label}
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <select
                className="block w-40 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm"
                value={task.status}
                onChange={(e) => handleChange(task.id, e.target.value)}
                disabled={updatingTaskId === task.id}
              >
                {statusOptions.map(opt => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
              <button
                onClick={() => handleChange(task.id, task.status)}
                disabled
                className="hidden px-3 py-2 bg-indigo-600 text-white text-sm rounded-md"
              >
                Обновить
              </button>
            </div>
          </div>
        )
      })}
    </div>
  )
}
