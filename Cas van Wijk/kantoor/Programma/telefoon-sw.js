// Toont de meldingen van het kantoor op je telefoon (melding.cjs). Doet verder niets.
"use strict";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("push", e => {
  // Er moet altijd iets in beeld komen, anders trekt de telefoon de toestemming in.
  let b = {}; try { b = e.data.json(); } catch {}
  e.waitUntil(self.registration.showNotification(String(b.titel || "Team van Wijk"), { body: String(b.tekst || "Kijk op je telefoonpagina."), tag: String(b.merk || "team"), icon: "/icon.svg", lang: "nl" }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(l => l.length ? l[0].focus() : self.clients.openWindow("/")));
});
