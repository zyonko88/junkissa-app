// manual.md（本文の唯一の原本）を template.html に埋め込んで index.html を生成する。
// 使い方: node build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = dirname(fileURLToPath(import.meta.url));
const md = readFileSync(join(dir, 'manual.md'), 'utf8');
const tpl = readFileSync(join(dir, 'template.html'), 'utf8');

if (md.includes('</script')) {
  throw new Error('manual.md に </script が含まれています。埋め込みできません。');
}
if (!tpl.includes('<!--MANUAL_MD-->')) {
  throw new Error('template.html に <!--MANUAL_MD--> の差し込み位置がありません。');
}

writeFileSync(join(dir, 'index.html'), tpl.replace('<!--MANUAL_MD-->', md), 'utf8');
console.log('index.html を生成しました（manual.md の文字数: %d）', md.length);
