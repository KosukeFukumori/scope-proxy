// The admin UI's mount path is configurable on the backend via the ADMIN_PATH
// environment variable (default "_admin", see backend/app/config.py). The demo build has
// no backend and is always served at a fixed "/_admin/*" path (see demo/mockApi.ts), so
// for the real build we derive the path from the current URL instead of hardcoding it -
// the browser is already navigating under whatever path the backend is configured with.
export const ADMIN_PATH =
  import.meta.env.MODE === 'demo' ? '/_admin' : `/${window.location.pathname.split('/')[1] || '_admin'}`
