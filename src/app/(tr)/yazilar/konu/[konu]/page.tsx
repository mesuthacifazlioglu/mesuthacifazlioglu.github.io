import { notFound } from "next/navigation";
import { KONULAR } from "../../../../../lib/konular.ts";
import { KonuSayfasi, konuUstveri } from "../../../../../sayfalar/ListeSayfasi.tsx";

interface Props {
  params: Promise<{ konu: string }>;
}

export const dynamicParams = false;

export function generateStaticParams() {
  return KONULAR.map((k) => ({ konu: k.id }));
}

async function konuGetir({ params }: Props) {
  const { konu } = await params;
  return KONULAR.find((k) => k.id === konu) ?? notFound();
}

export async function generateMetadata(props: Props) {
  return konuUstveri(await konuGetir(props), "tr");
}

export default async function Page(props: Props) {
  return <KonuSayfasi konu={await konuGetir(props)} dil="tr" />;
}
