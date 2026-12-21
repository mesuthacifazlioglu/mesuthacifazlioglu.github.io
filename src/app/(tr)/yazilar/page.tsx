import { ListeSayfasi, listeUstveri } from "../../../sayfalar/ListeSayfasi.tsx";

export const metadata = listeUstveri("tr");

export default function Page() {
  return <ListeSayfasi dil="tr" />;
}
