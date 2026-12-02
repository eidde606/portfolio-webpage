export function useChatSession(adapter) {
  const [user] = adapter.useCurrentUser();

  return {
    user,
    signIn: adapter.signIn,
    signOut: adapter.signOut,
  };
}

export function useChatMessages(adapter) {
  const [messages] = adapter.useMessages();
  return messages;
}

export function sendChatMessage(adapter, text, user) {
  return adapter.sendMessage(text, user);
}
