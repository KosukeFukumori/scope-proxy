import { apiClient } from './client'
import type { SetupStatus, User } from '../types/api'

export function getSetupStatus(): Promise<SetupStatus> {
  return apiClient.get<SetupStatus>('/api/setup/status')
}

export function setup(username: string, password: string): Promise<User> {
  return apiClient.post<User>('/api/setup', { username, password })
}

export function login(username: string, password: string): Promise<User> {
  return apiClient.post<User>('/api/login', { username, password })
}

export function logout(): Promise<void> {
  return apiClient.post<void>('/api/logout')
}

export function getCurrentUser(): Promise<User> {
  return apiClient.get<User>('/api/me')
}

export function changePassword(currentPassword: string, newPassword: string): Promise<void> {
  return apiClient.patch<void>('/api/me/password', {
    current_password: currentPassword,
    new_password: newPassword,
  })
}

export function changeUsername(username: string): Promise<User> {
  return apiClient.patch<User>('/api/me/username', { username })
}
