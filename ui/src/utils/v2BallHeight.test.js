// Tests de la hauteur du ballon à l'écran (ticket v2-hauteur-ballon/02b1) : `node --test src/utils/v2BallHeight.test.js`.
import assert from "node:assert/strict";
import test from "node:test";
import { BALL_R, ballRadius, ballShadow, ballStem } from "./v2BallHeight.js";

const close = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;

test("le ballon grossit de 10 % par mètre, jusqu'à + 80 %", () => {
  assert.equal(BALL_R, 0.5);
  assert.ok(close(ballRadius(0), 0.5));
  assert.ok(close(ballRadius(2), 0.6));
  assert.ok(close(ballRadius(4), 0.7));
  assert.ok(close(ballRadius(8), 0.9));
  assert.ok(close(ballRadius(25), 0.9));
});

test("hauteur absente, négative ou non finie : ballon au sol", () => {
  for (const z of [undefined, null, -1, NaN]) {
    assert.ok(close(ballRadius(z), 0.5));
    assert.equal(ballShadow(z), null);
  }
});

test("pas d'ombre au sol ; l'ombre reste nette en montant, bornée à 10 m (format-court/03d)", () => {
  assert.equal(ballShadow(0), null);
  const low = ballShadow(0.01);
  assert.ok(close(low.r, 0.5, 1e-3) && close(low.opacity, 0.45));
  assert.ok(close(ballShadow(5).r, 0.45) && close(ballShadow(5).opacity, 0.45));
  for (const z of [10, 30]) assert.ok(close(ballShadow(z).r, 0.4) && close(ballShadow(z).opacity, 0.45));
});

test("un trait relie l'ombre au ballon dès qu'il passe au-dessus des têtes", () => {
  for (const z of [undefined, 0, 1, 1.8]) assert.equal(ballStem(z), 0);
  assert.ok(close(ballStem(2.3), 0.175));
  for (const z of [2.8, 15]) assert.ok(close(ballStem(z), 0.35));
});

test("l'ombre ne grandit jamais et ne fonce jamais quand le ballon monte", () => {
  let prev = ballShadow(0.01);
  for (let z = 0.1; z <= 20; z += 0.1) {
    const s = ballShadow(z);
    assert.ok(s.r <= prev.r + 1e-12 && s.opacity <= prev.opacity + 1e-12);
    prev = s;
  }
});
