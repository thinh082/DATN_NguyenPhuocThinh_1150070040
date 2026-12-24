import { useState } from 'react';

const pad = (n: number) => String(n).padStart(2, '0');
const HOURS = Array.from({ length: 24 }, (_, i) => pad(i));
const MINUTES = Array.from({ length: 12 }, (_, i) => pad(i * 5));

// Gia tri dang 'YYYY-MM-DDTHH:mm' theo gio may (giong input datetime-local) nhung hien thi 24 gio, khong co SA/CH.
export function toLocalInput(d: Date): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export function nowRounded(addMinutes = 0): string {
  const d = new Date(Date.now() + addMinutes * 60000);
  d.setMinutes(Math.ceil(d.getMinutes() / 5) * 5, 0, 0);
  return toLocalInput(d);
}

function TimeSelects({ time, onChange }: { time: string; onChange: (time: string) => void }) {
  const [h = '00', m = '00'] = time.split(':');
  const minutes = MINUTES.includes(m) ? MINUTES : [...MINUTES, m].sort();
  return (
    <div className="time-selects">
      <select aria-label="Giờ" value={h} onChange={(e) => onChange(`${e.target.value}:${m}`)}>
        {HOURS.map((x) => <option key={x} value={x}>{x} giờ</option>)}
      </select>
      <span>:</span>
      <select aria-label="Phút" value={m} onChange={(e) => onChange(`${h}:${e.target.value}`)}>
        {minutes.map((x) => <option key={x} value={x}>{x} phút</option>)}
      </select>
    </div>
  );
}

export function DateTimeField({ value, onChange, allowEmpty }: { value: string; onChange: (value: string) => void; allowEmpty?: boolean }) {
  const [date, time = '00:00'] = value ? value.split('T') : ['', ''];
  return (
    <div className="datetime-field">
      <input type="date" value={date} required={!allowEmpty}
        onChange={(e) => onChange(e.target.value ? `${e.target.value}T${time || '00:00'}` : '')} />
      {(!allowEmpty || date) && <TimeSelects time={time || '00:00'} onChange={(t) => onChange(`${date || nowRounded().slice(0, 10)}T${t}`)} />}
    </div>
  );
}

export function TimeField({ name, defaultValue }: { name: string; defaultValue?: string }) {
  const [time, setTime] = useState((defaultValue || '05:00').slice(0, 5));
  return (
    <>
      <input type="hidden" name={name} value={time} />
      <TimeSelects time={time} onChange={setTime} />
    </>
  );
}
