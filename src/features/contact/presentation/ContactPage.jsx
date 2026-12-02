import React from "react";
import { Alert, Col, Container, Row } from "react-bootstrap";
import { Helmet } from "react-helmet-async";
import { useContactForm } from "../application/useContactForm";
import { contactInfo } from "../config/contactInfo";
import { siteMetadata } from "../../../shared/config/siteMetadata";
import "./ContactPage.css";

export function ContactPage({ sendMessage }) {
  const {
    values,
    errors,
    status,
    isSubmitting,
    handleChange,
    handleSubmit,
    dismissStatus,
  } = useContactForm(sendMessage);

  return (
    <>
      <Container>
        <Helmet>
          <meta charSet="utf-8" />
          <title>{siteMetadata.title} | Contact</title>
          <meta name="description" content={siteMetadata.description} />
        </Helmet>
        <Row className="mb-5 mt-3 pt-md-3">
          <Col lg="8">
            <h1 className="display-4 mb-4">Contact Me</h1>
            <hr className="t_border my-4 ml-0 text-left" />
          </Col>
        </Row>
        <Row className="sec_sp">
          <Col lg="12">
            {status.type !== "idle" && (
              <Alert
                variant={
                  status.type === "success" ? "success" : "danger"
                }
                className="rounded-0 co_alert"
                onClose={dismissStatus}
                dismissible
                role={status.type === "success" ? "status" : "alert"}
              >
                <p className="my-0">{status.message}</p>
              </Alert>
            )}
          </Col>
          <Col lg="5" className="mb-5">
            <h3 className="color_sec py-4">Get in touch</h3>
            <address>
              <strong>Email:</strong>{" "}
              <a href={`mailto:${contactInfo.email}`}>{contactInfo.email}</a>
              <br />
            </address>
            <p>{contactInfo.description}</p>
          </Col>
          <Col lg="7" className="d-flex align-items-center">
            <form
              onSubmit={handleSubmit}
              className="contact__form w-100"
              noValidate
            >
              <Row>
                <Col lg="6" className="form-group">
                  <label className="visually-hidden" htmlFor="name">
                    Name
                  </label>
                  <input
                    className="form-control"
                    id="name"
                    name="name"
                    placeholder="Name"
                    value={values.name}
                    type="text"
                    required
                    aria-invalid={Boolean(errors.name)}
                    aria-describedby={errors.name ? "name-error" : undefined}
                    onChange={handleChange}
                  />
                  {errors.name && (
                    <small id="name-error" className="text-danger">
                      {errors.name}
                    </small>
                  )}
                </Col>
                <Col lg="6" className="form-group">
                  <label className="visually-hidden" htmlFor="email">
                    Email
                  </label>
                  <input
                    className="form-control rounded-0"
                    id="email"
                    name="email"
                    placeholder="Email"
                    type="email"
                    value={values.email}
                    required
                    aria-invalid={Boolean(errors.email)}
                    aria-describedby={errors.email ? "email-error" : undefined}
                    onChange={handleChange}
                  />
                  {errors.email && (
                    <small id="email-error" className="text-danger">
                      {errors.email}
                    </small>
                  )}
                </Col>
              </Row>
              <label className="visually-hidden" htmlFor="message">
                Message
              </label>
              <textarea
                className="form-control rounded-0"
                id="message"
                name="message"
                placeholder="Message"
                rows="5"
                value={values.message}
                required
                aria-invalid={Boolean(errors.message)}
                aria-describedby={
                  errors.message ? "message-error" : undefined
                }
                onChange={handleChange}
              ></textarea>
              {errors.message && (
                <small id="message-error" className="text-danger">
                  {errors.message}
                </small>
              )}
              <br />
              <Row>
                <Col lg="12" className="form-group">
                  <button
                    className="btn ac_btn"
                    type="submit"
                    disabled={isSubmitting}
                  >
                    {isSubmitting ? "Sending..." : "Send"}
                  </button>
                </Col>
              </Row>
            </form>
          </Col>
        </Row>
      </Container>
      <div className={isSubmitting ? "loading-bar" : "d-none"}></div>
    </>
  );
}
