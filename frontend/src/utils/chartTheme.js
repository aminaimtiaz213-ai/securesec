export const chartDefaults = {
  responsive: true,
  plugins: {
    legend: {
      labels: { color: '#94A3B8', font: { family: 'Inter' } },
    },
  },
  scales: {
    x: {
      ticks: { color: '#94A3B8' },
      grid: { color: 'rgba(255,255,255,0.06)' },
    },
    y: {
      ticks: { color: '#94A3B8' },
      grid: { color: 'rgba(255,255,255,0.06)' },
    },
  },
};

export const COLORS = {
  violet: '#A78BFA',
  emerald: '#34D399',
  amber: '#F59E0B',
  red: '#F87171',
};
