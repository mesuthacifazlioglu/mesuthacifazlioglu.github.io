import { notFound } from "next/navigation";
import { KONULAR } from "../../../../../../lib/konular.ts";
import { KonuSayfasi, konuUstveri } from "../../../../../../sayfalar/ListeSayfasi.tsx";

interface Props {
  params: Promise<{ konu: string }>;
}

export const dynamicParams = false;

export function generateStaticParams() {
  return KONULAR.map((k) => ({ konu: k.en }));
}

async function konuGetir({ params }: Props) {
  const { konu } = await params;
  return KONULAR.find((k) => k.en === konu) ?? notFound();
}

export async function generateMetadata(props: Props) {
  return konuUstveri(await konuGetir(props), "en");
}

export default async function Page(props: Props) {
  return <KonuSayfasi konu={await konuGetir(props)} dil="en" />;
}
