/** TypeScript with implicit any (missing annotations). */

function noTypes(x, y) {  // Implicit any
  return x + y;
}

function partialTypes(x: number, y) {  // y is implicit any
  return x + y;
}
