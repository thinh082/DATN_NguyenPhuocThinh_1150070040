import { useEffect, useMemo, useRef, useState } from 'react';
import { ChevronDown, Search } from 'lucide-react';

export type SearchOption = { value: string | number; label: string };

const normalize = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();

export function SearchSelect({ options, value, onChange, placeholder = 'Chọn...', ariaLabel, disabled }: {
  options: SearchOption[];
  value: string | number | '';
  onChange: (value: string | number) => void;
  placeholder?: string;
  ariaLabel?: string;
  disabled?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [keyword, setKeyword] = useState('');
  const [active, setActive] = useState(0);
  const root = useRef<HTMLDivElement>(null);
  const selected = options.find((o) => String(o.value) === String(value));
  const filtered = useMemo(() => {
    const k = normalize(keyword.trim());
    return k ? options.filter((o) => normalize(o.label).includes(k)) : options;
  }, [keyword, options]);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => { if (!root.current?.contains(e.target as Node)) setOpen(false); };
    document.addEventListener('mousedown', onDown);
    return () => document.removeEventListener('mousedown', onDown);
  }, [open]);

  function choose(o: SearchOption) {
    onChange(o.value);
    setOpen(false);
    setKeyword('');
  }

  function onKey(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'ArrowDown') { e.preventDefault(); setActive((i) => Math.min(i + 1, filtered.length - 1)); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive((i) => Math.max(i - 1, 0)); }
    else if (e.key === 'Enter') { e.preventDefault(); if (filtered[active]) choose(filtered[active]); }
    else if (e.key === 'Escape') setOpen(false);
  }

  return (
    <div className="search-select" ref={root}>
      <button type="button" className="search-select-trigger" aria-label={ariaLabel} aria-expanded={open} disabled={disabled}
        onClick={() => { setOpen((o) => !o); setActive(0); }}>
        <span className={selected ? '' : 'placeholder'}>{selected?.label ?? placeholder}</span>
        <ChevronDown size={16} />
      </button>
      {open && (
        <div className="search-select-menu">
          <div className="search-select-input">
            <Search size={14} />
            <input autoFocus placeholder="Gõ để tìm..." value={keyword}
              onChange={(e) => { setKeyword(e.target.value); setActive(0); }} onKeyDown={onKey} />
          </div>
          <ul role="listbox">
            {filtered.length === 0 && <li className="empty-option">Không tìm thấy kết quả</li>}
            {filtered.map((o, i) => (
              <li key={o.value} role="option" aria-selected={String(o.value) === String(value)}
                className={`${i === active ? 'active' : ''} ${String(o.value) === String(value) ? 'selected' : ''}`}
                onMouseEnter={() => setActive(i)} onMouseDown={(e) => { e.preventDefault(); choose(o); }}>
                {o.label}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
