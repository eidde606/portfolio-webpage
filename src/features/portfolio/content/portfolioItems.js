import landscaping from "../assets/AndreyPro.png";
import myreads from "../assets/myreads.jpeg";
import nazbort from "../assets/nazbort.png";
import pelukitas from "../assets/pelukitas.png";

export const portfolioItems = [
  {
    title: "Pelukita's Show booking platform",
    image: pelukitas,
    description:
      "Production-style full-stack booking platform built with React, Spring Boot, PostgreSQL, and Stripe. Features real-time availability logic, secure 50% deposit payments, automated receipts, Spanish contract generation, admin booking management, revenue reporting, and cloud deployment with Render and Netlify.",
    link: "https://pelukita-frontend.onrender.com/",
  },
  {
    title: "MyReads book shelves",
    image: myreads,
    description:
      "React application that integrates with a REST API to organize books into custom reading shelves. Demonstrates component-based UI development, state management, asynchronous API communication, and clean frontend architecture.",
    link: "https://golden-seahorse-850414.netlify.app/",
  },
  {
    title: "Landscaping business website",
    image: landscaping,
    description:
      "Responsive business website developed for a real landscaping company. Features service information, professional branding, mobile-friendly design, contact functionality, and production deployment for an active client.",
    link: "https://jocular-melomakarona-435b13.netlify.app",
  },
  {
    title: "Nazbort Tech LLC website",
    image: nazbort,
    description:
      "Official website for Nazbort Tech LLC, my software development business. Built with React to showcase custom software solutions including AI-powered assistants, booking systems, business websites, automation tools, payment integrations, and administrative dashboards. Features responsive design, lead generation, and a production deployment serving real clients.",
    link: "https://nazborttech.com/",
  },
];
