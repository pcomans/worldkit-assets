// Pipe one or several osmium export GeoJSON sequences through this tool.
// Keep a set of Unicode scalars. No name, location or feature id leaves it.
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const { business, signNames } = await import(pathToFileURL(resolve(process.argv[2], "pipeline/lib/businesses.mjs")));
const codes = new Set();
for await (const line of createInterface({ input: process.stdin })) {
  const tags = JSON.parse(line.replace(/^\u001e/u, "")).properties;
  if (!tags || !business(tags)) continue;
  for (const text of Object.values(signNames(tags))) {
    for (const char of text.normalize("NFC")) {
      if (char.trim()) codes.add(char.codePointAt(0));
    }
  }
}
if (!codes.size) throw Error("No letters found in the supplied map");
// Preserve the vocabulary needed by other parts of the world when
// adding another extract. Replacing this set would break existing signs.
for (const code of JSON.parse(readFileSync(new URL("./sign-characters.json", import.meta.url)))) codes.add(code);
console.log(JSON.stringify([...codes].sort((a, b) => a - b)));
