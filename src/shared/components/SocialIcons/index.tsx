import { socialProfiles } from "../../config/socialProfiles";

export function SocialIcons() {
  return (
    <div className="footer-links" aria-label="Professional profiles">
      <a href={socialProfiles.github} target="_blank" rel="noreferrer">
        GitHub
      </a>
      <a href={socialProfiles.linkedin} target="_blank" rel="noreferrer">
        LinkedIn
      </a>
    </div>
  );
}
