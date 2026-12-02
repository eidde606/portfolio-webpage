// FloatingChatButton.js
import React, { useState } from "react";

const FloatingChatButton = () => {
  const [isOpen, setIsOpen] = useState(false);

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  return (
    <button
      type="button"
      className={`floating-chat-button ${isOpen ? "open" : ""}`}
      onClick={toggleChat}
      aria-expanded={isOpen}
    >
      {isOpen ? "Close Chat" : "Open Chat"}
    </button>
  );
};

export default FloatingChatButton;
