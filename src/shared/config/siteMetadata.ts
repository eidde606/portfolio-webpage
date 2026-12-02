export const siteMetadata = {
  title: "Eddie Nazario",
  description:
    "Software engineer specializing in intelligent applications, scalable backend systems, and AI integration.",
  author: "Eddie Nazario",
  siteUrl: import.meta.env.VITE_SITE_URL?.replace(/\/+$/, ""),
};

export function getCanonicalUrl(path: string): string | undefined {
  if (!siteMetadata.siteUrl) {
    return undefined;
  }

  return new URL(path, `${siteMetadata.siteUrl}/`).toString();
}
