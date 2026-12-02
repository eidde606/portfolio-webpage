import {
  FaFacebookF,
  FaGithub,
  FaLinkedin,
  FaTwitch,
  FaTwitter,
  FaYoutube,
} from "react-icons/fa";
import { socialProfiles } from "../../config/socialProfiles";
import "./SocialIcons.css";

const socialLinks = [
  { name: "Twitter", url: socialProfiles.twitter, Icon: FaTwitter },
  { name: "GitHub", url: socialProfiles.github, Icon: FaGithub },
  { name: "Facebook", url: socialProfiles.facebook, Icon: FaFacebookF },
  { name: "LinkedIn", url: socialProfiles.linkedin, Icon: FaLinkedin },
  { name: "YouTube", url: socialProfiles.youtube, Icon: FaYoutube },
  { name: "Twitch", url: socialProfiles.twitch, Icon: FaTwitch },
];

export function SocialIcons() {
  return (
    <div className="stick_follow_icon">
      <ul>
        {socialLinks
          .filter((link) => link.url)
          .map(({ name, url, Icon }) => (
            <li key={name}>
              <a href={url} aria-label={name}>
                <Icon />
              </a>
            </li>
          ))}
      </ul>
      <p>Follow Me</p>
    </div>
  );
}
