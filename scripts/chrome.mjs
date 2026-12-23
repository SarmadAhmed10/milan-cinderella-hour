// Drives a private, headless Chrome (its own empty profile) to print the PDF and to take screenshots.
//   node chrome.mjs pdf  <page.html> <out.pdf>
//   node chrome.mjs shot <page.html> <out.png> <width> <height> [javascript to run first]
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [mode, page, out, width = "1280", height = "720", script = ""] = process.argv.slice(2);
const profile = mkdtempSync(join(tmpdir(), "chrome-"));
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--disable-extensions",
   "--allow-file-access-from-files", "--autoplay-policy=no-user-gesture-required", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const address = await new Promise((ok, no) => {
  let text = "";
  chrome.stderr.on("data", d => { text += d; const m = text.match(/ws:\/\/[^\s]+/); if (m) ok(m[0]); });
  setTimeout(() => no(new Error("Chrome did not start")), 15000);
});
const socket = new WebSocket(address);
await new Promise(ok => socket.onopen = ok);
let id = 0; const waiting = new Map(), log = [];
socket.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && waiting.has(m.id)) { const [ok, no] = waiting.get(m.id); waiting.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); }
  else if (m.method === "Runtime.exceptionThrown") log.push("ERROR " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  else if (m.method === "Runtime.consoleAPICalled") log.push(m.params.type + " " + m.params.args.map(a => a.value ?? a.description).join(" "));
  else if (m.method === "Network.loadingFailed") log.push("FAILED TO LOAD " + m.params.errorText);
};
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { waiting.set(++id, [ok, no]); socket.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const tab = (m, p) => send(m, p, sessionId);
await tab("Runtime.enable"); await tab("Network.enable"); await tab("Page.enable");
await tab("Emulation.setDeviceMetricsOverride", { width: +width, height: +height, deviceScaleFactor: mode === "shot" ? 1.5 : 1, mobile: +width < 700 });
await tab("Page.navigate", { url: /^https?:/.test(page) ? page : pathToFileURL(resolve(page)).href });
const run = async expression => (await tab("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true })).result.value;
await new Promise(ok => setTimeout(ok, 700));
await run("Promise.all([document.fonts.ready, ...[...document.images].map(i => i.complete || new Promise(r => i.onload = i.onerror = r))])");
if (script) console.log("script:", JSON.stringify(await run(script)));
if (mode === "pdf") {
  const { data } = await tab("Page.printToPDF", { printBackground: true, preferCSSPageSize: true, generateTaggedPDF: true, generateDocumentOutline: true });
  writeFileSync(out, Buffer.from(data, "base64"));
} else {
  const { data } = await tab("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  writeFileSync(out, Buffer.from(data, "base64"));
}
console.log(log.length ? log.join("\n") : "no errors on the page", "->", out);
socket.close(); chrome.kill();
setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(0); }, 400);
