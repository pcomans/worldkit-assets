// Pipe one or several osmium export GeoJSON sequences through this tool.
// Keep one sequence of code points per grapheme. No names or feature ids.
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const { business, signNames } = await import(pathToFileURL(resolve(process.argv[2], "pipeline/lib/businesses.mjs")));
const { signLetters } = await import(pathToFileURL(resolve(process.argv[2], "pipeline/lib/sign-text.mjs")));
const letters = new Set();
for await (const line of createInterface({ input: process.stdin })) {
  const tags = JSON.parse(line.replace(/^\u001e/u, "")).properties;
  if (!tags || !business(tags)) continue;
  for (const text of Object.values(signNames(tags))) {
    for (const glyph of signLetters(text)) letters.add(glyph);
  }
}
if (!letters.size) throw Error("No letters found in the supplied map");
// Preserve the vocabulary needed by other parts of the world when
// adding another extract. Replacing this set would break existing signs.
for (const sequence of JSON.parse(readFileSync(new URL("./sign-characters.json", import.meta.url)))) {
  if (!Array.isArray(sequence)) throw Error("sign-characters.json expects one code point array per grapheme");
  const glyph = String.fromCodePoint(...sequence);
  const [one, extra] = signLetters(glyph);
  if (one !== glyph || extra) throw Error("invalid grapheme in sign-characters.json " + sequence);
  letters.add(glyph);
}
// Compare code points, including those outside the BMP, just as in the exporter.
const codes = [...letters].map(s => Array.from(s, c => c.codePointAt(0)));
console.log(JSON.stringify(codes.sort((a, b) => {
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  return (a[i] ?? -1) - (b[i] ?? -1);
})));
