import { useEffect, useState } from 'react';
import { ExercisesAPI, YogaAPI, DietPlansAPI, type Exercise, type YogaItem, type DietPlanItem } from '../lib/api';

type Tab = 'exercises' | 'yoga' | 'diet';

export default function Content() {
  const [tab, setTab] = useState<Tab>('exercises');
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [yoga, setYoga] = useState<YogaItem[]>([]);
  const [diet, setDiet] = useState<DietPlanItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([ExercisesAPI.list(), YogaAPI.list(), DietPlansAPI.list()])
      .then(([e, y, d]) => {
        setExercises(e.data);
        setYoga(y.data);
        setDiet(d.data);
      })
      .finally(() => setLoading(false));
  }, []);

  const tabs: { key: Tab; label: string; count: number }[] = [
    { key: 'exercises', label: 'Exercises', count: exercises.length },
    { key: 'yoga', label: 'Yoga', count: yoga.length },
    { key: 'diet', label: 'Diet Plans', count: diet.length },
  ];

  return (
    <div className="p-10 max-w-5xl">
      <h1 className="font-display text-3xl font-semibold text-forest-950">Content Library</h1>
      <p className="text-forest-700/70 mt-1 text-sm">
        Pulled live from /api/exercises/, /api/yoga/, /api/diet-plans/ on your Django backend.
      </p>

      <div className="flex gap-2 mt-6">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              tab === t.key ? 'bg-forest-800 text-white' : 'bg-white border border-forest-100 text-forest-700 hover:bg-forest-100'
            }`}
          >
            {t.label} <span className="opacity-60">({t.count})</span>
          </button>
        ))}
      </div>

      <div className="mt-6 bg-white rounded-2xl border border-forest-100 overflow-hidden">
        {loading ? (
          <div className="px-6 py-8 text-center text-forest-600/50 text-sm">Loading…</div>
        ) : tab === 'exercises' ? (
          <ContentTable
            rows={exercises}
            empty="No exercises yet — add some via Django Admin (/admin/) or POST /api/exercises/."
            columns={['Name', 'Category', 'Difficulty', 'Calories Burned']}
            render={(e) => [e.name, e.category, e.difficulty || '—', e.calories_burn ?? '—']}
          />
        ) : tab === 'yoga' ? (
          <ContentTable
            rows={yoga}
            empty="No yoga routines yet."
            columns={['Name', 'Category', 'Duration (min)']}
            render={(y) => [y.name, y.category, y.duration_min ?? '—']}
          />
        ) : (
          <ContentTable
            rows={diet}
            empty="No diet plans yet."
            columns={['Name', 'Category', 'Meal Type', 'Calories']}
            render={(d) => [d.name, d.category, d.meal_type || '—', d.calories ?? '—']}
          />
        )}
      </div>
    </div>
  );
}

function ContentTable<T extends { id: string }>({
  rows,
  columns,
  render,
  empty,
}: {
  rows: T[];
  columns: string[];
  render: (row: T) => (string | number)[];
  empty: string;
}) {
  if (rows.length === 0) {
    return <div className="px-6 py-8 text-center text-forest-600/50 text-sm">{empty}</div>;
  }
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="text-left text-forest-600/60 uppercase text-xs tracking-wide">
          {columns.map((c) => (
            <th key={c} className="px-6 py-3">{c}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id} className="border-t border-forest-50">
            {render(row).map((val, i) => (
              <td key={i} className={`px-6 py-3 ${i === 0 ? 'text-forest-950 font-medium' : 'text-forest-700/70'}`}>
                {val}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
