// node tests/parity.mjs : the JS converter must give exactly what tifinagh.py wrote (python tifinagh.py vectors)
import { createRequire } from "module";
import fs from "fs";
const require = createRequire(import.meta.url);
const T = require("../tifinagh.js");
const V = JSON.parse(fs.readFileSync(new URL("./vectors.json", import.meta.url), "utf8"));
let bad = 0;
for (const [txt, v, fin, sp, want] of V) {
  const got = T.convert(txt, v, { finals: fin, spaces: sp });
  if (got !== want) { if (bad < 10) console.log("DIFF", txt, v, fin, sp, JSON.stringify(got), JSON.stringify(want)); bad++; }
}
console.log(V.length, "vectors,", bad, "differences");
process.exit(bad ? 1 : 0);
