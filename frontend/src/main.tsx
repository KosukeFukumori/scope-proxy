import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router-dom'
import './index.css'
import './i18n'
import App from './App.tsx'
import { ADMIN_PATH } from './config/adminPath'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
    },
  },
})

// The normal build is embedded in the backend under a configurable admin path (see
// config/adminPath.ts). The demo build (see vite.demo.config.ts) has no backend and is
// served from the GitHub Pages repo subpath instead, so it routes from that path directly.
const basename = import.meta.env.MODE === 'demo' ? import.meta.env.BASE_URL.replace(/\/$/, '') : ADMIN_PATH

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter basename={basename}>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </StrictMode>,
)
