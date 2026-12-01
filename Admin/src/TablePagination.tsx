import { ChevronLeft, ChevronRight } from 'lucide-react';
import { pageNumbers } from './pagination';

type PaginationProps = {
  page: number;
  totalPages: number;
  from: number;
  to: number;
  total: number;
  onChange: (page: number) => void;
};

export function Pagination({ page, totalPages, from, to, total, onChange }: PaginationProps) {
  if (totalPages <= 1) return null;

  return (
    <div className="pagination">
      <span className="pagination-info">Hiển thị {from}–{to} / {total}</span>
      <div className="pagination-pages">
        <button
          type="button"
          className="page-btn"
          aria-label="Trang trước"
          disabled={page === 1}
          onClick={() => onChange(page - 1)}
        >
          <ChevronLeft size={16} />
        </button>
        {pageNumbers(page, totalPages).map((number, index) =>
          number === '…' ? (
            <span key={`gap-${index}`} className="page-gap">…</span>
          ) : (
            <button
              key={number}
              type="button"
              className={number === page ? 'page-btn active' : 'page-btn'}
              aria-current={number === page ? 'page' : undefined}
              onClick={() => onChange(number)}
            >
              {number}
            </button>
          )
        )}
        <button
          type="button"
          className="page-btn"
          aria-label="Trang sau"
          disabled={page === totalPages}
          onClick={() => onChange(page + 1)}
        >
          <ChevronRight size={16} />
        </button>
      </div>
    </div>
  );
}
