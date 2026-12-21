import { ListeSayfasi, listeUstveri } from "../../../../sayfalar/ListeSayfasi.tsx";

export const metadata = listeUstveri("en");

export default function Page() {
  return <ListeSayfasi dil="en" />;
}
