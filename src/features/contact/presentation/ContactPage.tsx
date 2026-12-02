import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { useContactForm } from "../application/useContactForm";
import type { SendContactMessage } from "../application/submitContactMessage";
import { contactInfo } from "../content/contactInfo";
import { PageMeta } from "../../../shared/components/PageMeta";
import { socialProfiles } from "../../../shared/config/socialProfiles";

type ContactPageProps = {
  sendMessage: SendContactMessage;
};

export function ContactPage({ sendMessage }: ContactPageProps) {
  const [verificationValue, setVerificationValue] = useState("");
  const {
    values,
    errors,
    status,
    isSubmitting,
    handleChange,
    handleSubmit,
    reportBotSubmission,
  } = useContactForm(sendMessage);

  function submitWithHoneypot(event: FormEvent<HTMLFormElement>) {
    if (verificationValue.trim()) {
      event.preventDefault();
      reportBotSubmission();
      return;
    }

    void handleSubmit(event);
  }

  return (
    <>
      <PageMeta
        title="Contact"
        description="Contact Eddie Nazario about software engineering, application development, or AI integration."
        path="/contact"
      />
      <main className="page-wrap page-content contact-layout">
        <section className="contact-intro">
          <p className="eyebrow">Contact</p>
          <h1>Have a thoughtful problem to solve?</h1>
          <p className="page-intro">{contactInfo.description}</p>
          <a className="contact-email" href={`mailto:${contactInfo.email}`}>
            {contactInfo.email}
          </a>
          <div className="contact-social-links">
            <a href={socialProfiles.github} target="_blank" rel="noreferrer">
              GitHub <span aria-hidden="true">↗</span>
            </a>
            <a href={socialProfiles.linkedin} target="_blank" rel="noreferrer">
              LinkedIn <span aria-hidden="true">↗</span>
            </a>
          </div>
          <p className="contact-note">
            Prefer to explore first?{" "}
            <Link to="/projects">Read the project case studies</Link>.
          </p>
        </section>

        <section className="contact-form-panel" aria-labelledby="contact-form-title">
          <p className="card-kicker">Send a message</p>
          <h2 id="contact-form-title">I’ll get back to you.</h2>
          <form onSubmit={submitWithHoneypot} noValidate>
            <div className="form-field">
              <label htmlFor="contact-name">Name</label>
              <input
                autoComplete="name"
                id="contact-name"
                name="name"
                value={values.name}
                onChange={handleChange}
                maxLength={100}
                aria-invalid={Boolean(errors.name)}
                aria-describedby={errors.name ? "contact-name-error" : undefined}
                required
              />
              {errors.name && (
                <span className="field-error" id="contact-name-error">
                  {errors.name}
                </span>
              )}
            </div>
            <div className="form-field">
              <label htmlFor="contact-email">Email</label>
              <input
                autoComplete="email"
                id="contact-email"
                name="email"
                type="email"
                value={values.email}
                onChange={handleChange}
                maxLength={254}
                aria-invalid={Boolean(errors.email)}
                aria-describedby={errors.email ? "contact-email-error" : undefined}
                required
              />
              {errors.email && (
                <span className="field-error" id="contact-email-error">
                  {errors.email}
                </span>
              )}
            </div>
            <div className="form-field">
              <label htmlFor="contact-message">Message</label>
              <textarea
                id="contact-message"
                name="message"
                value={values.message}
                onChange={handleChange}
                rows={5}
                maxLength={5000}
                aria-invalid={Boolean(errors.message)}
                aria-describedby={errors.message ? "contact-message-error" : undefined}
                required
              />
              {errors.message && (
                <span className="field-error" id="contact-message-error">
                  {errors.message}
                </span>
              )}
            </div>
            <div className="form-field honeypot-field" aria-hidden="true">
              <label htmlFor="company-website">Leave this field empty</label>
              <input
                id="company-website"
                name="company_website"
                tabIndex={-1}
                autoComplete="off"
                value={verificationValue}
                onChange={(event) => setVerificationValue(event.target.value)}
              />
            </div>
            {status.message && (
              <p
                className={`form-status form-status-${status.type}`}
                role={status.type === "error" ? "alert" : "status"}
                aria-live="polite"
              >
                {status.message}
              </p>
            )}
            <button
              className="button button-primary submit-button"
              type="submit"
              disabled={isSubmitting}
            >
              {isSubmitting ? "Sending…" : "Send message"}
              {!isSubmitting && <span aria-hidden="true">→</span>}
            </button>
            <p className="form-privacy-note">
              Your message is sent through EmailJS. Please don’t include sensitive
              personal information.
            </p>
          </form>
        </section>
      </main>
    </>
  );
}
