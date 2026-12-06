// THE WORLD — Monday 7 December 2026, one-page front page.
//
// The entry is the finished front page shipped in this repository as
// entry.png: six verified, sourced stories of 7 December 2026 (lead:
// Eisenkot's midnight deadline in Jerusalem) plus an ALSO TODAY strip,
// drawn by render.py, a deterministic Pillow renderer reading NEWS.json.
// This program is the harness entrypoint: it checks the shipped image
// against the competition's gate (PNG, at most 1024x1024, at most
// 1 MiB) and delivers it byte-for-byte to the harness output directory.
//
// It never edits the picture, never touches the network, and never
// depends on the process working directory: entry.png is resolved
// from this file's own location. Node 22 standard library only.
//
// Usage: MAKEFUN_OUTPUT_DIR=/output node main.ts   (default: /output)

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1_048_576;
const MAX_DIM = 1024;

function fail(message: string): never {
  throw new Error(`entry.png rejected: ${message}`);
}

function gate(bytes: Buffer): { width: number; height: number } {
  if (bytes.length < 24 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("not a PNG (bad magic bytes)");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width === 0 || height === 0) fail("zero dimension");
  if (width > MAX_DIM || height > MAX_DIM) {
    fail(`dimensions ${width}x${height} exceed the 1024x1024 cap`);
  }
  if (bytes.length > MAX_BYTES) {
    fail(`size ${bytes.length} bytes exceeds the 1 MiB cap`);
  }
  return { width, height };
}

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
const { width, height } = gate(bytes);

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const delivered = readFileSync(target);
if (!delivered.equals(bytes)) {
  fail("delivered copy differs from the shipped entry.png");
}

console.log(
  `delivered ${target} — ${width}x${height} PNG, ${delivered.length} bytes`,
);
