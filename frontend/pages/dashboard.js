// frontend/pages/dashboard.js
import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { useRouter } from 'next/router'
import Layout from '../components/Layout'
import ProjectList from '../components/ProjectList'
import { apiClient } from '../services/api'
import Cookies from 'js-cookie'

export default function Dashboard() {
  const router = useRouter()
  const [selectedProject, setSelectedProject] = useState(null)

  // Проверяем авторизацию
  useEffect(() => {
    const token = Cookies.get('auth_token')
    if (!token) {
      router.push('/login')
    }
  }, [router])

  // Получаем данные проектов
  const { data: projects, isLoading: projectsLoading, refetch: refetchProjects } = useQuery(
    'projects',
    apiClient.getProjects,
    {
      refetchInterval: 30000, // Обновляем каждые 30 секунд
    }
  )

  // Получаем данные пользователей
  const { data: users, isLoading: usersLoading } = useQuery(
    'users',
    apiClient.getUsers,
    {
      refetchInterval: 60000, // Обновляем каждую минуту
    }
  )

  // Функция для обновления статуса задачи
  const handleTaskUpdate = async (projectId, taskId, newStatus) => {
    try {
      await apiClient.updateTaskStatus(projectId, taskId, newStatus)
      refetchProjects() // Обновляем список проектов
    } catch (error) {
      console.error('Ошибка при обновлении задачи:', error)
    }
  }

  // Функция для AI анализа проекта
  const handleAIAnalysis = async (projectId) => {
    try {
      const analysis = await apiClient.analyzeProject(projectId)
      // Здесь можно показать модальное окно с результатами анализа
      console.log('AI Analysis:', analysis)
    } catch (error) {
      console.error('Ошибка при AI анализе:', error)
    }
  }

  if (projectsLoading || usersLoading) {
    return (
      <Layout>
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-500"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Заголовок */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Дашборд</h1>
          <p className="mt-2 text-gray-600">
            Управление проектами и пользователями
          </p>
        </div>

        {/* Статистика */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded-lg">
                <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
                </svg>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Пользователи</p>
                <p className="text-2xl font-semibold text-gray-900">{users?.length || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Проекты</p>
                <p className="text-2xl font-semibold text-gray-900">{projects?.length || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                </svg>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Всего задач</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {projects?.reduce((acc, project) => acc + (project.tasks?.length || 0), 0) || 0}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Список проектов */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-medium text-gray-900">Проекты</h2>
          </div>
          <div className="p-6">
            <ProjectList 
              projects={projects || []}
              onTaskUpdate={handleTaskUpdate}
              onAIAnalysis={handleAIAnalysis}
            />
          </div>
        </div>
      </div>
    </Layout>
  )
}
