// Configuración web de Firebase (es pública por diseño; la seguridad está en firestore.rules).
// Pegá acá el objeto de tu proyecto (Consola Firebase → Configuración del proyecto → Tus apps → SDK).
// Con null la app funciona igual, guardando el progreso solo en este dispositivo.
export const FIREBASE_CONFIG = null;
/* Ejemplo:
export const FIREBASE_CONFIG = {
  apiKey: "…", authDomain: "antes-de-morir.firebaseapp.com", projectId: "antes-de-morir",
  appId: "…", messagingSenderId: "…", storageBucket: "antes-de-morir.appspot.com",
};
*/
