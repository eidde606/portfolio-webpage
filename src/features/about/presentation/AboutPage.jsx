import React from "react";
import { Helmet } from "react-helmet-async";
import { Row, Col, Card, Container } from "react-bootstrap";
import { profile } from "../content/profile";
import { siteMetadata } from "../../../shared/config/siteMetadata";
import "./AboutPage.css";

export function AboutPage() {
  return (
    <>
      <Container className="About-header">
        <Helmet>
          <meta charSet="utf-8" />
          <title>About | {siteMetadata.title}</title>
          <meta name="description" content={siteMetadata.description} />
        </Helmet>
        <Row className="mb-5 mt-3 pt-md-3">
          <Col lg="8">
            <h1 className="display-4 mb-4">About me</h1>
            <hr className="t_border my-4 ml-0 text-left" />
          </Col>
        </Row>
        <Row className="sec_sp">
          <Col lg="5">
            <h3 className="color_sec py-4">{profile.about.title}</h3>
          </Col>
          <Col lg="7" className="d-flex align-items-center">
            <div>
              <p>{profile.about.description}</p>
            </div>
          </Col>
        </Row>
        <Row className=" sec_sp">
          <Col lg="5">
            <h3 className="color_sec py-4">Work Timeline</h3>
          </Col>
          <Col lg="7">
            <table className="table caption-top">
              <tbody>
                {profile.workTimeline.map((data) => {
                  return (
                    <tr key={`${data.jobtitle}-${data.where}`}>
                      <th scope="row">{data.jobtitle}</th>
                      <td>{data.where}</td>
                      <td>{data.date}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </Col>
        </Row>
        <Row className="sec_sp">
          <Col lg="5">
            <h3 className="color_sec py-4">Skills</h3>
          </Col>
          <Col lg="7" className="grid-container">
            {profile.skills.map((skill) => {
              return (
                <div key={skill}>
                  <Card className="skill-card">
                    <Card.Body>
                      <h3 className="card-title">{skill}</h3>
                    </Card.Body>
                  </Card>
                </div>
              );
            })}
          </Col>
        </Row>
      </Container>
    </>
  );
}
