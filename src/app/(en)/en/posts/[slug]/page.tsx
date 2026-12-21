import { notFound } from "next/navigation";
import { yaziBul, yazilar } from "../../../../../lib/icerik.ts";
import { YaziSayfasi, yaziUstveri } from "../../../../../sayfalar/YaziSayfasi.tsx";

interface Props {
  params: Promise<{ slug: string }>;
}

export const dynamicParams = false;

export function generateStaticParams() {
  return yazilar("en").map(({ slug }) => ({ slug }));
}

async function yaziGetir({ params }: Props) {
  return yaziBul("en", (await params).slug) ?? notFound();
}

export async function generateMetadata(props: Props) {
  return yaziUstveri(await yaziGetir(props));
}

export default async function Page(props: Props) {
  return <YaziSayfasi yazi={await yaziGetir(props)} />;
}
