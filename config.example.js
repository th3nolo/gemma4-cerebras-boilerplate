// Copy this file to `config.js` (same folder as index.html) and put your key in it.
// `config.js` is .gitignored, so your key stays out of the HTML and out of git.
// index.html loads it automatically and reads window.CEREBRAS_API_KEY.
//
//   cp config.example.js config.js
//   # then edit config.js and paste your key
//
// This is the "env-var-like" option for a static file: a browser cannot read
// process.env, so this window variable plays the same role.

window.CEREBRAS_API_KEY = "csk-REPLACE_ME";
