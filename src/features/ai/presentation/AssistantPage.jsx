import { useEffect, useState } from "react";
import { Helmet } from "react-helmet-async";
import { siteMetadata } from "../../../shared/config/siteMetadata";

const AssistantPage = ({ assistantUrl }) => {
  const [iframeHeight, setIframeHeight] = useState("600px");

  useEffect(() => {
    const updateHeight = () => {
      if (window.innerWidth < 576) {
        setIframeHeight("500px"); // Mobile
      } else if (window.innerWidth < 992) {
        setIframeHeight("600px"); // Tablets / small laptops
      } else {
        setIframeHeight("700px"); // Desktop
      }
    };

    updateHeight();
    window.addEventListener("resize", updateHeight);
    return () => window.removeEventListener("resize", updateHeight);
  }, []);

  return (
    <>
      <div className="container mt-4 px-3" style={{ maxWidth: "100%" }}>
        <Helmet>
          <title>NazborgAI | {siteMetadata.title}</title>
          <meta name="description" content={siteMetadata.description} />
        </Helmet>
        <h2 className="text-center mb-3">NazborgAI</h2>
        <iframe
          src={assistantUrl}
          style={{
            width: "100%",
            height: iframeHeight,
            border: "none",
            borderRadius: "10px",
          }}
          title="Resume Chatbot"
        ></iframe>
      </div>
    </>
  );
};

export default AssistantPage;
