import { Bar } from '../../Viewer';
import type { Lang } from '../../i18n';
import Admin from './Admin';

export const metadata = { title: '9Lab · Admin' };

export default async function Page({ params }: { params: Promise<{ lang: Lang }> }) {
  const { lang } = await params;
  return (
    <>
      <Bar lang={lang} page="admin/" />
      <Admin lang={lang} />
    </>
  );
}
