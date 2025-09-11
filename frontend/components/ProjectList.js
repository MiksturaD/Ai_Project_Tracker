// frontend/components/ProjectList.js
import { useState } from 'react'
import TaskList from './TaskList'

export default function ProjectList({ projects, onTaskUpdate, onAIAnalysis }) {
  const [expandedProject, setExpandedProject] = useState(null)

  const toggleProject = (projectId) => {
    setExpandedProject(expandedProject === projectId ? null : projectId)
  }

  const getProjectProgress = (project) => {
    if (!project.tasks || project.tasks.length === 0) return 0
    const completedTasks = project.tasks.filter(task => task.status === 'completed').length
    return Math.round((completedTasks / project.tasks.length) * 100)
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'in_progress':
        return 'bg-yellow-100 text-yellow-800'
      case 'pending':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (!projects || projects.length === 0) {
    return (
      <div className="text-center py-12">
        <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <h3 className="mt-2 text-sm font-medium text-gray-900">Нет проектов</h3>
        <p className="mt-1 text-sm text-gray-500">Начните с создания нового проекта.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {projects.map((project) => {
        const progress = getProjectProgress(project)
        const isExpanded = expandedProject === project.id

        return (
          <div key={project.id} className="bg-white border border-gray-200 rounded-lg shadow-sm">
            {/* Заголовок проекта */}
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <h3 className="text-lg font-medium text-gray-900">{project.title}</h3>
                  {project.description && (
                    <p className="mt-1 text-sm text-gray-500">{project.description}</p>
                  )}
                </div>
                <div className="flex items-center space-x-4">
                  {/* Прогресс бар */}
                  <div className="flex items-center space-x-2">
                    <span className="text-sm text-gray-500">{progress}%</span>
                    <div className="w-24 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${progress}%` }}
                      ></div>
                    </div>
                  </div>

                  {/* Кнопки управления */}
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => onAIAnalysis(project.id)}
                      className="inline-flex items-center px-3 py-1 border border-transparent text-sm font-medium rounded-md text-indigo-700 bg-indigo-100 hover:bg-indigo-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                    >
                      🤖 AI Review
                    </button>
                    <button
                      onClick={() => toggleProject(project.id)}
                      className="inline-flex items-center px-3 py-1 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                    >
                      {isExpanded ? 'Скрыть задачи' : 'Показать задачи'}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* Детали проекта */}
            {isExpanded && (
              <div className="px-6 py-4">
                {/* Roadmap */}
                {project.roadmap && (
                  <div className="mb-4">
                    <h4 className="text-sm font-medium text-gray-900 mb-2">Roadmap:</h4>
                    <div className="bg-gray-50 rounded-md p-3">
                      <pre className="text-sm text-gray-700 whitespace-pre-wrap">{project.roadmap}</pre>
                    </div>
                  </div>
                )}

                {/* Список задач */}
                {project.tasks && project.tasks.length > 0 ? (
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 mb-3">Задачи:</h4>
                    <TaskList
                      tasks={project.tasks}
                      onTaskUpdate={(taskId, newStatus) => onTaskUpdate(project.id, taskId, newStatus)}
                    />
                  </div>
                ) : (
                  <div className="text-center py-4">
                    <p className="text-sm text-gray-500">Задач пока нет</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
