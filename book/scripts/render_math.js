// Render TeX to KaTeX HTML in batch.
// stdin: JSON array of [tex, displayMode]; stdout: JSON array of HTML strings.
// Any TeX error stops the build (throwOnError) so a broken formula can never reach the PDF.
const katex = require('katex');
let buf = '';
process.stdin.on('data', d => (buf += d));
process.stdin.on('end', () => {
  const items = JSON.parse(buf);
  const out = items.map(([tex, display]) => {
    try {
      return katex.renderToString(tex, { displayMode: !!display, throwOnError: true, strict: 'ignore', output: 'htmlAndMathml' });
    } catch (e) {
      process.stderr.write('KaTeX error in: ' + tex + '\n' + e.message + '\n');
      process.exit(2);
    }
  });
  process.stdout.write(JSON.stringify(out));
});
