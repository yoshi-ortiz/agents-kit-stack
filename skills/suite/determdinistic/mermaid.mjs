// Mermaid source on stdin, a Unicode (or --ascii plain) box diagram on stdout, by beautiful-mermaid.
// The package lives in ~/.cache/determdinistic (npm install --prefix ~/.cache/determdinistic beautiful-mermaid@1.1.3).
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const home = process.env.DETERMDINISTIC_NODE || join(homedir(), ".cache", "determdinistic");
const { renderMermaidASCII } = await import(pathToFileURL(join(home, "node_modules", "beautiful-mermaid", "dist", "index.js")).href);
const source = readFileSync(0, "utf8").trim();
process.stdout.write(renderMermaidASCII(source, { useAscii: process.argv.includes("--ascii"), colorMode: "none" }) + "\n");
