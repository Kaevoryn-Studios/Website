// MY INFINITY Firebase Authentication adapter.
// Replace the placeholder values only with the Web App config from the MY INFINITY Firebase project.
// Firebase Web config is public client configuration; NEVER put service-account keys or Admin credentials here.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import {
  getAuth, createUserWithEmailAndPassword, updateProfile,
  sendEmailVerification, signInWithEmailAndPassword,
  sendPasswordResetEmail, signOut, onAuthStateChanged
} from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

const firebaseConfig = {
  apiKey: "REPLACE_WITH_FIREBASE_WEB_API_KEY",
  authDomain: "REPLACE_WITH_FIREBASE_AUTH_DOMAIN",
  projectId: "REPLACE_WITH_FIREBASE_PROJECT_ID",
  appId: "REPLACE_WITH_FIREBASE_WEB_APP_ID"
};

const configured = Object.entries(firebaseConfig).every(([key, value]) =>
  typeof value === "string" && value.length > 0 && !value.startsWith("REPLACE_WITH_")
);

const friendlyErrors = {
  "auth/email-already-in-use": "That email is already registered. Try signing in or recovering access.",
  "auth/invalid-email": "Enter a valid email address.",
  "auth/weak-password": "Choose a stronger password with at least 12 characters.",
  "auth/invalid-credential": "We couldn't sign in with those details. Check them and try again.",
  "auth/too-many-requests": "Too many attempts. Please wait a while before trying again.",
  "auth/network-request-failed": "Connection problem. Check your internet connection and try again.",
  "auth/operation-not-allowed": "Email and password sign-in has not been enabled for this project.",
  "auth/unauthorized-domain": "This website domain has not been authorized in Firebase yet."
};

function friendlyError(error) {
  return friendlyErrors[error?.code] || "We couldn't complete that request. Please try again.";
}

let auth = null;
if (configured) {
  const app = initializeApp(firebaseConfig);
  auth = getAuth(app);
}

function requireAuth() {
  if (!auth) throw new Error("Firebase isn't configured yet. No account information was sent.");
  return auth;
}

const api = {
  configured,
  onStateChanged(callback) {
    if (!auth) return () => {};
    return onAuthStateChanged(auth, callback);
  },
  async register({ displayName, email, password }) {
    const instance = requireAuth();
    try {
      const result = await createUserWithEmailAndPassword(instance, email, password);
      await updateProfile(result.user, { displayName });
      await sendEmailVerification(result.user);
      return { user: result.user, verificationSent: true };
    } catch (error) {
      throw new Error(friendlyError(error));
    }
  },
  async signIn({ email, password }) {
    const instance = requireAuth();
    try {
      const result = await signInWithEmailAndPassword(instance, email, password);
      if (!result.user.emailVerified) {
        await sendEmailVerification(result.user);
        await signOut(instance);
        throw new Error("Please verify your email first. We sent another verification link.");
      }
      return result.user;
    } catch (error) {
      if (error instanceof Error && !error.code) throw error;
      throw new Error(friendlyError(error));
    }
  },
  async recover(email) {
    const instance = requireAuth();
    try {
      await sendPasswordResetEmail(instance, email);
      return "If an account matches that email, password-reset instructions will be sent.";
    } catch (error) {
      if (error?.code === "auth/user-not-found") {
        return "If an account matches that email, password-reset instructions will be sent.";
      }
      throw new Error(friendlyError(error));
    }
  },
  async signOut() {
    await signOut(requireAuth());
  }
};

window.myInfinityFirebaseAuth = api;
window.dispatchEvent(new CustomEvent("my-infinity-auth-ready", { detail: { configured } }));
