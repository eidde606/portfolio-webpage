import React from "react";
import { Col, Container, Row } from "react-bootstrap";
import { Helmet } from "react-helmet-async";
import { portfolioItems } from "../content/portfolioItems";
import { siteMetadata } from "../../../shared/config/siteMetadata";
import "./PortfolioPage.css";

export function PortfolioPage() {
  return (
    <>
      <Container className="About-header">
        <Helmet>
          <meta charSet="utf-8" />
          <title>Portfolio | {siteMetadata.title}</title>
          <meta name="description" content={siteMetadata.description} />
        </Helmet>
        <Row className="mb-5 mt-3 pt-md-3">
          <Col lg="8">
            <h1 className="display-4 mb-4"> Projects </h1>{" "}
            <hr className="t_border my-4 ml-0 text-left" />
          </Col>
        </Row>
        <div className="mb-5 po_items_ho">
          {portfolioItems.map((item) => {
            return (
              <div key={item.link} className="po_item">
                <img src={item.image} alt={item.title} />
                <div className="content">
                  <p>{item.description}</p>
                  <a href={item.link}>view project</a>
                </div>
              </div>
            );
          })}
        </div>
      </Container>
    </>
  );
}
