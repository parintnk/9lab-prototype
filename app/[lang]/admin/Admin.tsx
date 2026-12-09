'use client';
import { useEffect, useState } from 'react';
import { tr, type Lang } from '../../i18n';
import { GROUPS, SECTIONS } from '../../admin-data';

// Back-office gallery: real screenshots of the built admin, one section at a time (#products etc. is shareable).
export default function Admin({ lang }: { lang: Lang }) {
  const t = tr(lang);
  const [id, setId] = useState(SECTIONS[0].id);
  const [shot, setShot] = useState(0);
  const i = SECTIONS.findIndex((s) => s.id === id);
  const s = SECTIONS[i];

  const go = (to: string) => { setId(to); setShot(0); history.replaceState(null, '', `#${to}`); };
  // /admin/#products opens that section; also follows later hash changes (back button, pasted link)
  useEffect(() => {
    const read = () => { const h = location.hash.slice(1); if (SECTIONS.some((x) => x.id === h)) { setId(h); setShot(0); } };
    read();
    addEventListener('hashchange', read);
    return () => removeEventListener('hashchange', read);
  }, []);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest('input,textarea,select')) return;
      const n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : null;
      if (n !== null && SECTIONS[n]) go(SECTIONS[n].id);
    };
    addEventListener('keydown', key);
    return () => removeEventListener('keydown', key);
  });

  return (
    <main className="pg ad">
      <div className="j-head">
        <div>
          <div className="eyebrow">{t('9LAB · BACK OFFICE')}</div>
          <h1>{t('Everything 9Lab edits without a developer')}</h1>
          <p>{t('Real pages of the admin panel that is already built, shown with sample data. Pick a section on the left; use ← → to move between them.')}</p>
        </div>
      </div>

      <div className="ad-body">
        <nav className="ad-nav" aria-label={t('Admin sections')}>
          {GROUPS.map((g) => (
            <div key={g} className="ad-group">
              <span>{t(g)}</span>
              {SECTIONS.filter((x) => x.group === g).map((x) => (
                <button key={x.id} onClick={() => go(x.id)} aria-current={x.id === id ? 'true' : undefined}>{t(x.name)}</button>
              ))}
            </div>
          ))}
        </nav>

        <section className="ad-main" aria-live="polite">
          <h2>{t(s.name)}</h2>
          <p className="ad-text">{t(s.text)}</p>
          <ul className="ad-can">{s.can.map((c) => <li key={c}>{t(c)}</li>)}</ul>

          {s.shots.length > 1 && (
            <div className="ad-tabs" role="tablist">
              {s.shots.map((x, k) => <button key={x.file} role="tab" aria-selected={k === shot} onClick={() => setShot(k)}>{t(x.label)}</button>)}
            </div>
          )}
          <figure className="ad-frame">
            <div className="ad-chrome"><i /><i /><i /><span>admin.9lab.example/{s.id === 'dashboard' ? '' : s.id}</span></div>
            {/* key = file so the previous picture never lingers while the next loads */}
            <a href={`/admin/${s.shots[shot].file}.webp`} target="_blank" rel="noreferrer" title={t('Open full size')}>
              <img key={s.shots[shot].file} src={`/admin/${s.shots[shot].file}.webp`} alt={`${t(s.name)}: ${t(s.shots[shot].label)}`} loading="lazy" />
            </a>
          </figure>
          <p className="ad-note">{t('Click the picture to open it full size. The admin is in English; names, phone numbers and orders in the pictures are sample data.')}</p>

          <div className="ad-step">
            <button disabled={i === 0} onClick={() => go(SECTIONS[i - 1].id)}>← {SECTIONS[i - 1] ? t(SECTIONS[i - 1].name) : ''}</button>
            <button disabled={i === SECTIONS.length - 1} onClick={() => go(SECTIONS[i + 1].id)}>{SECTIONS[i + 1] ? t(SECTIONS[i + 1].name) : ''} →</button>
          </div>
        </section>
      </div>
    </main>
  );
}
