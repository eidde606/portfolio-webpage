import { writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { loadEnv } from "vite";

const viteEnvironment = loadEnv("production", process.cwd(), "VITE_");
const assistantApiBaseUrl =
  process.env.VITE_ASSISTANT_API_BASE_URL ??
  viteEnvironment.VITE_ASSISTANT_API_BASE_URL ??
  "";

let assistantApiOrigin = "";

if (assistantApiBaseUrl.trim()) {
  let assistantApiUrl;

  try {
    assistantApiUrl = new URL(assistantApiBaseUrl);
  } catch {
    if (!assistantApiBaseUrl.startsWith("/")) {
      throw new Error(
        "VITE_ASSISTANT_API_BASE_URL must be an absolute URL or a same-origin path.",
      );
    }
  }

  if (assistantApiUrl) {
    if (
      assistantApiUrl.protocol !== "https:" &&
      !["localhost", "127.0.0.1", "[::1]"].includes(assistantApiUrl.hostname)
    ) {
      throw new Error(
        "VITE_ASSISTANT_API_BASE_URL must use HTTPS outside local development.",
      );
    }
    assistantApiOrigin = assistantApiUrl.origin;
  }
}

const contentSecurityPolicy = [
  "default-src 'self'",
  "base-uri 'self'",
  "object-src 'none'",
  "frame-ancestors 'none'",
  "img-src 'self' data:",
  "font-src 'self' data:",
  "style-src 'self' 'unsafe-inline'",
  "script-src 'self'",
  `connect-src 'self' https://api.emailjs.com${assistantApiOrigin ? ` ${assistantApiOrigin}` : ""}`,
  "form-action 'self'",
  "upgrade-insecure-requests",
].join("; ");

await writeFile(
  resolve("dist/_headers"),
  `/*\n  Content-Security-Policy: ${contentSecurityPolicy}\n`,
);
