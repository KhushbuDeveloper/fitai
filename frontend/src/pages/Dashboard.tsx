import { useEffect, useState } from 'react';
import { UsersAPI, ExercisesAPI, YogaAPI, DietPlansAPI, type FitUser } from '../lib/api';

function StatCard({ label, value, hint }: { label: string; value: string | number; hint?: string }) {
  return (
    <div className="bg-white rounded-2xl border border-forest-100 p-6">
      <div className="text-xs uppercase tracking-wider text-forest-600/70 font-medium">{label}</div>
      <div className="font-display text-4xl font-semibold text-forest-950 mt-2">{value}</div>
      {hint && <div className="text-xs text-forest-600/60 mt-1">{hint}</div>}
    </div>
  );
}

export default function Dashboard() {
  const [users, setUsers] = useState<FitUser[]>([]);
  const [counts, setCounts] = useState({ exercises: 0, yoga: 0, diet: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([UsersAPI.list(), ExercisesAPI.list(), YogaAPI.list(), DietPlansAPI.list()])
      .then(([u, e, y, d]) => {
        setUsers(u.data);
        setCounts({ exercises: e.data.length, yoga: y.data.length, diet: d.data.length });
      })
      .catch(() =>
        setError('Could not reach the Django API at localhost:8000. Is `python manage.py runserver` running?')
      )
      .finally(() => setLoading(false));
  }, []);

  const premiumCount = users.filter((u) => u.plan === 'premium').length;

  return (
    <div className="p-10 max-w-6xl">
      <h1 className="font-display text-3xl font-semibold text-forest-950">Dashboard</h1>
      <p className="text-forest-700/70 mt-1 text-sm">Live data from your Django + PostgreSQL backend.</p>

      {error && (
        <div className="mt-6 bg-clay-100 border border-clay-500/30 text-clay-600 rounded-xl px-5 py-4 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <div className="mt-8 text-forest-600/60 text-sm">Loading…</div>
      ) : (
        <>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-8">
            <StatCard label="Total Users" value={users.length} />
            <StatCard label="Premium Users" value={premiumCount} hint={`${users.length - premiumCount} on free plan`} />
            <StatCard label="Exercises" value={counts.exercises} />
            <StatCard label="Yoga Routines" value={counts.yoga} />
          </div>

          <div className="mt-10 bg-white rounded-2xl border border-forest-100 overflow-hidden">
            <div className="px-6 py-4 border-b border-forest-100 font-medium text-forest-950">Recent users</div>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-forest-600/60 uppercase text-xs tracking-wide">
                  <th className="px-6 py-3">Name</th>
                  <th className="px-6 py-3">Phone</th>
                  <th className="px-6 py-3">Goal</th>
                  <th className="px-6 py-3">Plan</th>
                </tr>
              </thead>
              <tbody>
                {users.slice(0, 5).map((u) => (
                  <tr key={u.id} className="border-t border-forest-50">
                    <td className="px-6 py-3 text-forest-950">{u.name || '—'}</td>
                    <td className="px-6 py-3 text-forest-700/70">{u.phone}</td>
                    <td className="px-6 py-3 text-forest-700/70">{u.goal || '—'}</td>
                    <td className="px-6 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${u.plan === 'premium' ? 'bg-clay-100 text-clay-600' : 'bg-forest-100 text-forest-700'}`}>
                        {u.plan}
                      </span>
                    </td>
                  </tr>
                ))}
                {users.length === 0 && (
                  <tr>
                    <td colSpan={4} className="px-6 py-6 text-center text-forest-600/50">
                      No users yet — they'll appear here once WhatsApp onboarding starts.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
