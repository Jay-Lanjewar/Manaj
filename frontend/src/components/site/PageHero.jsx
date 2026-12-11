export const PageHero = ({ eyebrow, title, children }) => (
  <section className="bg-[var(--navy-deep)] grid-bg text-white">
    <div className="max-w-7xl mx-auto px-5 lg:px-8 py-20 lg:py-24 fade-up">
      <p className="eyebrow">{eyebrow}</p>
      <h1 className="mt-4 text-4xl sm:text-5xl lg:text-6xl font-semibold max-w-4xl" data-testid="page-title">{title}</h1>
      {children && <div className="mt-6 max-w-2xl text-slate-300 text-base leading-relaxed">{children}</div>}
    </div>
  </section>
);
