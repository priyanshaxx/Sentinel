import type { TimeRangeMinutes } from '../types/metrics';

interface TimeRangeSelectorProps {
  value: TimeRangeMinutes;
  onChange: (range: TimeRangeMinutes) => void;
}

const TIME_RANGE_OPTIONS: ReadonlyArray<{
  value: TimeRangeMinutes;
  label: string;
}> = [
  { value: 5, label: 'Last 5 minutes' },
  { value: 15, label: 'Last 15 minutes' },
  { value: 30, label: 'Last 30 minutes' },
];

export function TimeRangeSelector({ value, onChange }: TimeRangeSelectorProps) {
  return (
    <div
      className="time-range-group"
      role="group"
      aria-label="Historical time range"
    >
      {TIME_RANGE_OPTIONS.map((option) => {
        const active = value === option.value;
        return (
          <button
            key={option.value}
            type="button"
            className={`time-range-btn${active ? ' time-range-btn-active' : ''}`}
            aria-pressed={active}
            onClick={() => onChange(option.value)}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}
