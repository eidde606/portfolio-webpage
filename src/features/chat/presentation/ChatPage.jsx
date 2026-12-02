import { useRef, useState } from "react";
import { Col, Container, Row } from "react-bootstrap";
import { sendChatMessage, useChatMessages, useChatSession } from "../application/useChat";
import "./ChatPage.css";

function SignIn({ onSignIn }) {
  return (
    <>
      <button className="sign-in" onClick={onSignIn}>
        Sign in with Google
      </button>
      <div className="p">
        <p>
          Do not violate the community guidelines or you will be banned for
          life!
        </p>
      </div>
    </>
  );
}

function SignOut({ user, onSignOut }) {
  return (
    user && (
      <button className="sign-out" onClick={onSignOut}>
        Sign Out
      </button>
    )
  );
}

function ChatMessage({ message, isCurrentUser }) {
  const { text, photoURL } = message;

  return (
    <div className={`message ${isCurrentUser ? "sent" : "received"}`}>
      <img
        src={
          photoURL || "https://api.adorable.io/avatars/23/abott@adorable.png"
        }
        alt=""
      />
      <p>{text}</p>
    </div>
  );
}

function ChatRoom({ adapter, user }) {
  const bottomOfMessages = useRef(null);
  const messages = useChatMessages(adapter);
  const [messageText, setMessageText] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    await sendChatMessage(adapter, messageText, user);
    setMessageText("");
    bottomOfMessages.current.scrollIntoView({ behavior: "smooth" });
  }

  return (
    <>
      <main>
        {messages &&
          messages.map((message) => (
            <ChatMessage
              key={message.id}
              message={message}
              isCurrentUser={message.uid === user.uid}
            />
          ))}
        <span ref={bottomOfMessages}></span>
      </main>

      <form onSubmit={handleSubmit} className="input-container">
        <input
          value={messageText}
          onChange={(event) => setMessageText(event.target.value)}
          placeholder="say something nice"
          aria-label="Message"
        />
        <button type="submit" disabled={!messageText}>
          <p className="sendbtn">Send</p>
        </button>
      </form>
    </>
  );
}

export default function ChatPage({ chatClient }) {
  const { user, signIn, signOut } = useChatSession(chatClient);

  return (
    <Container fluid className="chat-app">
      <header>
        <SignOut user={user} onSignOut={signOut} />
      </header>
      <Row>
        <Col>
          {user ? (
            <ChatRoom adapter={chatClient} user={user} />
          ) : (
            <SignIn onSignIn={signIn} />
          )}
        </Col>
      </Row>
    </Container>
  );
}
