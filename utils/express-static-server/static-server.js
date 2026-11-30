const express = require('express');
if (!process.argv[2]) {
    console.error('Usage: node run.js <PORT>')
    return -1;
}
const PORT = parseInt(process.argv[2]);
const app = express();
app.use((req, res, next) => {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, HEAD, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', '*');
    if (req.method === 'OPTIONS') return res.sendStatus(204);
    next();
});
app.use(express.static('www'));
app.use('/library', express.static('dist'));
app.listen(PORT, '127.0.0.1', () => {
    console.log(`Listening on port ${PORT}.\nBrowse to http://localhost:${PORT}/ to run the non-npm examples.`);
});
