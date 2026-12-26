// Puts the content editor's program file beside /admin/ so nothing loads from another site.
import fs from 'node:fs'; fs.copyFileSync('node_modules/@sveltia/cms/dist/sveltia-cms.js', 'public/admin/sveltia-cms.js');
