// Yayınlanacak dosyaları public/ klasörüne hazırlar: assets/ olduğu gibi, resimler/ gerekirse küçültülerek.
// Sayfalarda gösterilen boylar public/gorsel/ altına WebP olarak yazılır (src/lib/gorselYukleyici.ts).
// 1600 pikselden geniş veya 400 KB'tan büyük resimler küçültülür; depodaki asıl dosyalara dokunulmaz.
import { cp, mkdir, readdir, rm, stat } from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";
import { BOYLANAN_UZANTI, BUYUK_BOYLAR, KUCUK_BOYLAR } from "../src/lib/gorselBoyutlari.ts";

const EN_FAZLA_GENISLIK = 1600;
const EN_FAZLA_BAYT = 400_000;
const DERLEMEYE_GIREN = new Set(["style.css", "fonts.css", "site.js", "chart.umd.min.js", "kapak"]);

await rm("public", { recursive: true, force: true });
await mkdir("public/resimler", { recursive: true });
await cp("assets", "public/assets", {
  recursive: true,
  filter: (kaynak) => !(path.dirname(kaynak) === "assets" && DERLEMEYE_GIREN.has(path.basename(kaynak))),
});
await cp("favicon.ico", "public/favicon.ico");
await cp("indexnow.txt", "public/indexnow.txt"); // IndexNow anahtarı kökte durmalı; alt klasördeki anahtar yalnızca o klasörü kapsar

async function boylariUret(kaynak) {
  const hedef = path.join("public/gorsel", kaynak);
  await mkdir(path.dirname(hedef), { recursive: true });
  const resim = sharp(kaynak).rotate();
  await Promise.all(
    [...KUCUK_BOYLAR, ...BUYUK_BOYLAR].map((width) =>
      resim.clone().resize({ width, withoutEnlargement: true }).webp({ quality: 78 }).toFile(`${hedef}-${width}.webp`),
    ),
  );
}

await boylariUret("assets/mesut.jpg");

for (const girdi of await readdir("resimler", { recursive: true, withFileTypes: true })) {
  const ad = path.relative("resimler", path.join(girdi.parentPath, girdi.name));
  if (!girdi.isFile() || girdi.name.startsWith(".")) continue;
  const kaynak = path.join("resimler", ad);
  const hedef = path.join("public/resimler", ad);
  await mkdir(path.dirname(hedef), { recursive: true });
  const uzanti = path.extname(ad).toLowerCase();
  if (BOYLANAN_UZANTI.test(ad)) {
    await boylariUret(kaynak);
    const { width } = await sharp(kaynak).metadata();
    if (width > EN_FAZLA_GENISLIK || (await stat(kaynak)).size > EN_FAZLA_BAYT) {
      const resim = sharp(kaynak).rotate().resize({ width: EN_FAZLA_GENISLIK, withoutEnlargement: true });
      if (uzanti === ".png") resim.png({ compressionLevel: 9 });
      else if (uzanti === ".webp") resim.webp({ quality: 82 });
      else resim.jpeg({ quality: 82, progressive: true });
      await resim.toFile(hedef);
      continue;
    }
  }
  await cp(kaynak, hedef);
}
