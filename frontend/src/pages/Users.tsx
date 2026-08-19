import { useEffect, useState } from 'react';
import { UsersAPI, type FitUser } from '../lib/api';

export default function Users() {
  const [users, setUsers] = useState<FitUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ phone: '', name: '', age: '', weight_kg: '', height_cm: '', goal: 'weight_loss' });
  const [saving, setSaving] = useState(false);

  const load = () => {
    setLoading(true);
    UsersAPI.list()
      .then((res) => setUsers(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await UsersAPI.create({
        phone: form.phone,
        name: form.name || null,
        age: form.age ? Number(form.age) : null,
        weight_kg: form.weight_kg ? Number(form.weight_kg) : null,
        height_cm: form.height_cm ? Number(form.height_cm) : null,
        goal: form.goal,
      });
      setForm({ phone: '', name: '', age: '', weight_kg: '', height_cm: '', goal: 'weight_loss' });
      setShowForm(false);
      load();
    } catch {
      alert('Could not create user — check the phone number is unique and the backend is running.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="p-10 max-w-5xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl font-semibold text-forest-950">Users</h1>
          <p className="text-forest-700/70 mt-1 text-sm">GET/POST {`{`}API_BASE{`}`}/users/ — Django REST Framework, no Prisma.</p>
        </div>
        <button
          onClick={() => setShowForm((s) => !s)}
          className="bg-forest-800 hover:bg-forest-700 text-white text-sm font-medium px-4 py-2.5 rounded-lg transition-colors"
        >
          {showForm ? 'Cancel' : '+ Add user'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit} className="mt-6 bg-white border border-forest-100 rounded-2xl p-6 grid grid-cols-2 gap-4">
          <input required placeholder="Phone (e.g. 919999999999)" value={form.phone}
            onChange={(e) => setForm({ ...form, phone: e.target.value })}
            className="border border-forest-100 rounded-lg px-3 py-2 text-sm col-span-2" />
          <input placeholder="Name" value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="border border-forest-100 rounded-lg px-3 py-2 text-sm" />
          <select value={form.goal} onChange={(e) => setForm({ ...form, goal: e.target.value })}
            className="border border-forest-100 rounded-lg px-3 py-2 text-sm">
            <option value="weight_loss">Weight Loss</option>
            <option value="weight_gain">Weight Gain</option>
            <option value="muscle_gain">Muscle Gain</option>
            <option value="maintenance">Maintenance</option>
          </select>
          <input placeholder="Age" type="number" value={form.age}
            onChange={(e) => setForm({ ...form, age: e.target.value })}
            className="border border-forest-100 rounded-lg px-3 py-2 text-sm" />
          <input placeholder="Weight (kg)" type="number" value={form.weight_kg}
            onChange={(e) => setForm({ ...form, weight_kg: e.target.value })}
            className="border border-forest-100 rounded-lg px-3 py-2 text-sm" />
          <button disabled={saving} type="submit"
            className="col-span-2 bg-forest-600 hover:bg-forest-700 text-white text-sm font-medium py-2.5 rounded-lg disabled:opacity-50">
            {saving ? 'Saving…' : 'Save user'}
          </button>
        </form>
      )}

      <div className="mt-8 bg-white rounded-2xl border border-forest-100 overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-forest-600/60 uppercase text-xs tracking-wide">
              <th className="px-6 py-3">Name</th>
              <th className="px-6 py-3">Phone</th>
              <th className="px-6 py-3">Age</th>
              <th className="px-6 py-3">Weight</th>
              <th className="px-6 py-3">Goal</th>
              <th className="px-6 py-3">Plan</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={6} className="px-6 py-6 text-center text-forest-600/50">Loading…</td></tr>
            ) : users.length === 0 ? (
              <tr><td colSpan={6} className="px-6 py-6 text-center text-forest-600/50">No users yet.</td></tr>
            ) : (
              users.map((u) => (
                <tr key={u.id} className="border-t border-forest-50">
                  <td className="px-6 py-3 text-forest-950">{u.name || '—'}</td>
                  <td className="px-6 py-3 text-forest-700/70">{u.phone}</td>
                  <td className="px-6 py-3 text-forest-700/70">{u.age ?? '—'}</td>
                  <td className="px-6 py-3 text-forest-700/70">{u.weight_kg ? `${u.weight_kg} kg` : '—'}</td>
                  <td className="px-6 py-3 text-forest-700/70">{u.goal || '—'}</td>
                  <td className="px-6 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${u.plan === 'premium' ? 'bg-clay-100 text-clay-600' : 'bg-forest-100 text-forest-700'}`}>
                      {u.plan}
                    </span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
