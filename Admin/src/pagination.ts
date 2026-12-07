export const PAGE_SIZE = 20;

export type PageSlice<T> = {
  items: T[];
  page: number;
  totalPages: number;
  from: number;
  to: number;
};

export function paginate<T>(rows: readonly T[], page: number, size = PAGE_SIZE): PageSlice<T> {
  const totalPages = Math.max(1, Math.ceil(rows.length / size));
  const current = Number.isInteger(page) && page > 0 ? Math.min(page, totalPages) : 1;
  const start = (current - 1) * size;
  const items = rows.slice(start, start + size);

  return {
    items,
    page: current,
    totalPages,
    from: items.length ? start + 1 : 0,
    to: start + items.length,
  };
}

export function pageNumbers(current: number, total: number): (number | '…')[] {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1);

  const pages = new Set([1]);
  for (let page = Math.max(1, current - 1); page <= Math.min(total, current + 1); page++) {
    pages.add(page);
  }
  pages.add(total);

  const result: (number | '…')[] = [];
  let previous = 0;
  for (const page of pages) {
    if (page - previous > 1) result.push('…');
    result.push(page);
    previous = page;
  }
  return result;
}
