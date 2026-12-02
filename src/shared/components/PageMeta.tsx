import { Helmet } from "react-helmet-async";
import { getCanonicalUrl, siteMetadata } from "../config/siteMetadata";
import { socialProfiles } from "../config/socialProfiles";

type PageMetaProps = {
  title: string;
  description: string;
  path: string;
};

export function PageMeta({ title, description, path }: PageMetaProps) {
  const canonicalUrl = getCanonicalUrl(path);
  const profileData = {
    "@context": "https://schema.org",
    "@type": "Person",
    name: siteMetadata.author,
    jobTitle: "Software Engineer",
    sameAs: [socialProfiles.github, socialProfiles.linkedin],
    ...(canonicalUrl ? { url: canonicalUrl } : {}),
  };

  return (
    <Helmet>
      <title>
        {title} | {siteMetadata.title}
      </title>
      <meta name="description" content={description} />
      <meta property="og:type" content="website" />
      <meta property="og:title" content={`${title} | ${siteMetadata.title}`} />
      <meta property="og:description" content={description} />
      <meta name="twitter:card" content="summary" />
      {canonicalUrl && <link rel="canonical" href={canonicalUrl} />}
      <script type="application/ld+json">{JSON.stringify(profileData)}</script>
    </Helmet>
  );
}
