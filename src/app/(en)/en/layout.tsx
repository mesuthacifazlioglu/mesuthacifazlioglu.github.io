import type { Viewport } from "next";
import type { ReactNode } from "react";
import { Kabuk } from "../../../bilesenler/Kabuk.tsx";
import { TEMA_RENGI } from "../../../lib/ustveri.ts";

export const viewport: Viewport = { themeColor: TEMA_RENGI };

export default function Duzen({ children }: { children: ReactNode }) {
  return <Kabuk dil="en">{children}</Kabuk>;
}
