import firebase from "firebase/compat/app";
import "firebase/compat/auth";
import "firebase/compat/firestore";
import { useAuthState } from "react-firebase-hooks/auth";
import { useCollectionData } from "react-firebase-hooks/firestore";

const firebaseConfiguration = {
  apiKey: "AIzaSyAl6iIU2lkb0_hSCyX7P48W7v6w1o0o5tY",
  authDomain: "portfolio-chat-d8521.firebaseapp.com",
  projectId: "portfolio-chat-d8521",
  storageBucket: "portfolio-chat-d8521.appspot.com",
  messagingSenderId: "241701581462",
  appId: "1:241701581462:web:9b16d14f3637133e4a48b7",
  measurementId: "G-Y2ZYLRV38B",
};

const app = firebase.apps.length
  ? firebase.app()
  : firebase.initializeApp(firebaseConfiguration);
const auth = app.auth();
const firestore = app.firestore();
const messagesQuery = firestore.collection("messages").orderBy("createdAt").limit(25);

export const firebaseChatAdapter = {
  useCurrentUser() {
    return useAuthState(auth);
  },
  useMessages() {
    return useCollectionData(messagesQuery, { idField: "id" });
  },
  signIn() {
    return auth.signInWithPopup(new firebase.auth.GoogleAuthProvider());
  },
  signOut() {
    return auth.signOut();
  },
  sendMessage(text, user) {
    return firestore.collection("messages").add({
      text,
      createdAt: firebase.firestore.FieldValue.serverTimestamp(),
      uid: user.uid,
      photoURL: user.photoURL,
    });
  },
};
