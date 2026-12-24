// Progreso del usuario: separado del canon. Local primero (offline) y sincronizado con Firestore si hay login.
import { FIREBASE_CONFIG } from "./firebase-config.js";

const KEY = "adm-progreso-v1";
const SDK = "https://www.gstatic.com/firebasejs/10.12.2/";
let estado = cargar();
let fb = null, uid = null, unsub = null;
const subs = new Set();

function cargar() {
  try { return { escuchados: {}, ajustes: {}, tidal: {}, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; }
  catch { return { escuchados: {}, ajustes: {}, tidal: {} }; }
}
function guardarLocal() { try { localStorage.setItem(KEY, JSON.stringify(estado)); } catch {} }
function avisar() { subs.forEach(f => f(estado)); }

export const store = {
  get: () => estado,
  escuchado: id => !!estado.escuchados[id],
  on(f) { subs.add(f); return () => subs.delete(f); },
  usuario: () => uid ? fb?.auth.currentUser : null,
  hayNube: () => !!FIREBASE_CONFIG,

  async marcar(id, valor = true) {
    if (valor) estado.escuchados[id] = Date.now(); else delete estado.escuchados[id];
    guardarLocal(); avisar();
    if (uid) {
      const { doc, setDoc, deleteField } = fb.fs;
      await setDoc(doc(fb.db, "usuarios", uid), { escuchados: { [id]: valor ? estado.escuchados[id] : deleteField() } }, { merge: true });
    }
  },
  tidalManual: id => estado.tidal?.[id] || null,
  async setTidal(id, tidalId) {
    estado.tidal ||= {};
    if (tidalId) estado.tidal[id] = tidalId; else delete estado.tidal[id];
    guardarLocal(); avisar();
    if (uid) {
      const { doc, setDoc, deleteField } = fb.fs;
      await setDoc(doc(fb.db, "usuarios", uid), { tidal: { [id]: tidalId || deleteField() } }, { merge: true });
    }
  },
  async ajuste(k, v) {
    estado.ajustes[k] = v; guardarLocal(); avisar();
    if (uid) { const { doc, setDoc } = fb.fs; await setDoc(doc(fb.db, "usuarios", uid), { ajustes: { [k]: v } }, { merge: true }); }
  },
  async borrarTodo() {
    estado = { escuchados: {}, ajustes: estado.ajustes, tidal: estado.tidal || {} }; guardarLocal(); avisar();
    if (uid) { const { doc, updateDoc } = fb.fs; await updateDoc(doc(fb.db, "usuarios", uid), { escuchados: {} }); }
  },
  exportar() { return JSON.stringify(estado, null, 1); },

  async iniciar() {
    if (!FIREBASE_CONFIG) return;
    const [{ initializeApp }, auth, fs] = await Promise.all([
      import(SDK + "firebase-app.js"), import(SDK + "firebase-auth.js"), import(SDK + "firebase-firestore.js")]);
    const app = initializeApp(FIREBASE_CONFIG);
    const db = fs.initializeFirestore(app, { localCache: fs.persistentLocalCache({ tabManager: fs.persistentMultipleTabManager() }) });
    fb = { app, db, fs, authMod: auth, auth: auth.getAuth(app) };
    auth.onAuthStateChanged(fb.auth, async u => {
      unsub?.(); unsub = null; uid = u?.uid || null; avisar();
      if (!uid) return;
      const ref = fs.doc(db, "usuarios", uid);
      const snap = await fs.getDoc(ref);
      const remoto = snap.exists() ? snap.data() : {};
      // fusión: unión de escuchados (se queda la fecha más antigua), ajustes remotos ganan
      const esc = { ...(remoto.escuchados || {}) };
      for (const [k, t] of Object.entries(estado.escuchados)) esc[k] = esc[k] ? Math.min(esc[k], t) : t;
      estado = { escuchados: esc, ajustes: { ...estado.ajustes, ...(remoto.ajustes || {}) }, tidal: { ...(estado.tidal || {}), ...(remoto.tidal || {}) } };
      guardarLocal(); avisar();
      await fs.setDoc(ref, { escuchados: esc, ajustes: estado.ajustes, tidal: estado.tidal, actualizado: fs.serverTimestamp() }, { merge: true });
      unsub = fs.onSnapshot(ref, s => {
        if (!s.exists() || s.metadata.hasPendingWrites) return;
        const d = s.data(); estado = { escuchados: d.escuchados || {}, ajustes: { ...estado.ajustes, ...(d.ajustes || {}) }, tidal: d.tidal || {} };
        guardarLocal(); avisar();
      });
    });
  },
  async entrar() {
    const { GoogleAuthProvider, signInWithPopup, signInWithRedirect } = fb.authMod;
    const p = new GoogleAuthProvider();
    try { await signInWithPopup(fb.auth, p); } catch (e) { if (/popup/.test(e.code || "")) await signInWithRedirect(fb.auth, p); else throw e; }
  },
  async salir() { await fb.authMod.signOut(fb.auth); },
};
