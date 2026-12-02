// ==UserScript==
// @name         Bruma · Espacio en YouTube
// @version      1.0.0
// @description  Espacio pausa/reanuda; conserva la escritura en campos editables.
// @match        https://www.youtube.com/*
// @match        https://m.youtube.com/*
// @run-at       document-start
// @grant        none
// @license      GPL-3.0-or-later
// ==/UserScript==

(() => {
  "use strict";
  const marker = "__brumaYouTubeSpaceV1";
  if (window[marker]) return;
  window[marker] = true;
  let ownsSpace = false;

  const isSpace = event => event.code === "Space" || event.key === " ";
  const modified = event => event.ctrlKey || event.altKey || event.metaKey || event.shiftKey;
  const editable = element => element && (
    element.isContentEditable ||
    (element.closest && element.closest(
      "input, textarea, select, [role='textbox'], [role='combobox'], [role='dialog'], dialog[open]"
    ))
  );
  const consume = event => {
    event.preventDefault();
    event.stopImmediatePropagation();
  };

  window.addEventListener("keydown", event => {
    if (!isSpace(event)) return;
    if (event.repeat) {
      if (ownsSpace) consume(event);
      return;
    }
    ownsSpace = false;
    if (modified(event) || event.isComposing || editable(document.activeElement)) return;
    const path = event.composedPath ? event.composedPath() : [event.target];
    if (path.some(editable)) return;
    // Resolver de nuevo en cada pulsación: YouTube cambia de video sin recargar.
    const video = Array.from(document.querySelectorAll("video")).find(element => {
      const rect = element.getBoundingClientRect();
      return rect.width > 0 && rect.height > 0;
    });
    if (!video) return;
    ownsSpace = true;
    consume(event);
    // Evitar que YouTube procese la misma tecla y vuelva a alternar la pausa.
    if (video.paused) {
      const result = video.play();
      if (result && result.catch) result.catch(() => {});
    } else {
      video.pause();
    }
  }, true);

  window.addEventListener("keypress", event => {
    if (ownsSpace && isSpace(event)) consume(event);
  }, true);
  window.addEventListener("keyup", event => {
    if (isSpace(event) && ownsSpace) {
      consume(event);
      ownsSpace = false;
    }
  }, true);
  window.addEventListener("blur", () => { ownsSpace = false; }, true);
})();
