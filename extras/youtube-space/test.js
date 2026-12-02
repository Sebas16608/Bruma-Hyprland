"use strict";
const assert = require("assert");
const fs = require("fs");
const vm = require("vm");
const source = fs.readFileSync(__dirname + "/youtube-space.user.js", "utf8");

function fixture() {
  const handlers = {};
  const video = {
    paused: false, pauses: 0, plays: 0,
    getBoundingClientRect() { return { width: 640, height: 360 }; },
    pause() { this.paused = true; this.pauses++; },
    play() { this.paused = false; this.plays++; return Promise.resolve(); }
  };
  const document = { activeElement: null, querySelectorAll() { return [video]; } };
  const window = { addEventListener(type, handler) { handlers[type] = handler; } };
  const context = vm.createContext({ window, document });
  vm.runInContext(source, context);
  const fire = (type, overrides) => {
    const event = Object.assign({
      code: "Space", key: " ", repeat: false, prevented: false, stopped: false,
      preventDefault() { this.prevented = true; },
      stopImmediatePropagation() { this.stopped = true; },
      composedPath() { return this.target ? [this.target] : []; }
    }, overrides);
    handlers[type](event);
    return event;
  };
  return { video, document, context, handlers, fire };
}

let f = fixture();
assert(f.fire("keydown").prevented);
assert.strictEqual(f.video.pauses, 1);
assert(f.fire("keydown", { repeat: true }).prevented);
assert.strictEqual(f.video.pauses, 1);
assert(f.fire("keypress").stopped);
assert(f.fire("keyup").stopped);
f.fire("keydown");
assert.strictEqual(f.video.plays, 1);

for (const field of ["ctrlKey", "altKey", "metaKey", "shiftKey", "isComposing"]) {
  f = fixture();
  assert(!f.fire("keydown", { [field]: true }).prevented);
  assert.strictEqual(f.video.pauses, 0);
}
for (const element of [{ isContentEditable: true }, { closest() { return {}; } }]) {
  f = fixture();
  f.document.activeElement = element;
  assert(!f.fire("keydown").prevented);
  f.document.activeElement = null;
  assert(!f.fire("keydown", { target: element }).prevented);
  assert.strictEqual(f.video.pauses, 0);
}
f = fixture();
assert(!f.fire("keydown", { key: "k", code: "KeyK" }).prevented);
f.document.querySelectorAll = () => [];
assert(!f.fire("keydown").prevented);
f.document.querySelectorAll = () => [{ getBoundingClientRect: () => ({ width: 0, height: 0 }) }];
assert(!f.fire("keydown").prevented);
f = fixture();
f.fire("keydown");
f.handlers.blur();
assert(!f.fire("keyup").prevented);
// No registrar otra copia si el mismo script se evalúa dos veces.
const originalHandler = f.handlers.keydown;
vm.runInContext(source, f.context);
assert.strictEqual(f.handlers.keydown, originalHandler);
console.log("OK: pausa, reproducción, repetición, edición, modificadores, foco y ausencia de video");
