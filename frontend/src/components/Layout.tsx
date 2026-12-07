import { NavLink, Outlet } from 'react-router-dom';
import { API_BASE_URL } from '../lib/api';

const nav = [
  { to: '/', label: 'Dashboard', end: true },
  { to: '/users', label: 'Users' },
  { to: '/content', label: 'Content Library' },
];

export default function Layout() {
  return (
    <div className="min-h-screen flex">
      <aside className="w-64 shrink-0 bg-forest-950 text-forest-50 flex flex-col">
        <div className="px-6 py-7 border-b border-forest-800">
          <div className="font-display text-2xl font-semibold tracking-tight">FitAI Coach</div>
          <div className="text-xs text-forest-500 mt-0.5 uppercase tracking-widest">Admin Console</div>
        </div>
        <nav className="flex-1 px-3 py-5 space-y-1">
          {nav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `block px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-forest-800 text-white'
                    : 'text-forest-100/70 hover:bg-forest-900 hover:text-white'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="px-6 py-4 text-[11px] text-forest-500 border-t border-forest-800">
          Connected to Django API<br />{API_BASE_URL.replace(/^https?:\/\//, '')}
        </div>
      </aside>
      <main className="flex-1 bg-forest-50">
        <Outlet />
      </main>
    </div>
  );
}
