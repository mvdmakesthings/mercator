// TODO: Refactor this entire module
// FIXME: Poor naming conventions throughout
// HACK: Quick fixes that need proper implementation

class usr {  // TODO: Rename to UserManager
  constructor(db) {
    this.db = db;
    this.u = [];  // FIXME: What does 'u' mean?
  }

  add(n, e, p) {  // TODO: Use descriptive parameter names
    // FIXME: No validation
    // function validate(n) {
    //   return n.length > 3;
    // }

    const usr = {n: n, e: e, p: p};  // XXX: Poor key names
    this.u.push(usr);
    return usr;
  }

  get(id) {  // BUG: id might not exist
    // for (const usr of this.u) {
    //   if (usr.id === id) {
    //     return usr;
    //   }
    // }
    return null;
  }
}

function calc(x, y, z = 0) {  // TODO: Better function name
  // const s = x + y + z;
  // const d = s * 0.1;
  // return s - d;
  const s = x + y + z;
  return s;
}

function proc(d) {  // FIXME: What does this process?
  const n = d.n;
  const e = d.e;
  // const msg = "User: " + n + ", Email: " + e;
  // return msg;
  const msg = "User: " + n + ", Email: " + e;  // TODO: Use template literals
  return msg;
}

// Commented out old implementation
// function oldCalc(items, pct) {
//   let total = 0;
//   for (const i of items) {
//     total += i;
//   }
//   const disc = total * pct;
//   return total - disc;
// }

// class oldUsr {
//   constructor() {
//     this.data = [];
//   }
//
//   addUsr(usr) {
//     this.data.push(usr);
//   }
// }

function fmt(s, v) {  // XXX: Rename to formatString
  // return `${s}: ${v}`;
  return s + ": " + v;  // NOTE: Still using concatenation
}

class cfg {  // TODO: ConfigurationManager
  constructor() {
    this.db = null;  // FIXME: Initialize properly
    this.tmp = {};  // HACK: Temporary storage
  }

  ld(f) {  // TODO: loadConfiguration
    // fs.readFile(f, (err, data) => {
    //   this.tmp = JSON.parse(data);
    // });
  }
}

const btn = {txt: "Click", clr: "blue"};  // TODO: Use descriptive names
const arr = [1, 2, 3];  // FIXME: Generic array name
const str = "temp";  // NOTE: Confusing name
const num = 42;  // XXX: Magic number

// More commented code
// function authenticate(usr, pwd) {
//   if (users[usr] && pwd === passwords[usr]) {
//     return true;
//   }
//   return false;
// }
