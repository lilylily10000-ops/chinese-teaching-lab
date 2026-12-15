const fs = require('fs');
const vm = require('vm');

const sourcePath = process.argv[2];
const toolId = process.env.TOOL_ID || '01';
const source = fs.readFileSync(sourcePath, 'utf8');
const handlers = {};
const alerts = [];
let copied = '';
let downloaded = '';
const values = {
  words: '搬家、合約', level: '初級', count: '3', grammar: '如果……就……',
  pages: '7–8 頁', topic: '週末活動', scenario: 'outing', items: '4',
  target: '比較與說明理由', kind: '情境圖', style: 'Q版插畫', ratio: '16:9'
};
const elements = {
  generatorForm: { addEventListener: (name, fn) => { handlers[`form:${name}`] = fn; } },
  result: { value: '', scrollTop: 0, select: () => {} },
  copyResult: { addEventListener: (name, fn) => { handlers[`copy:${name}`] = fn; } },
  downloadResult: { addEventListener: (name, fn) => { handlers[`download:${name}`] = fn; } }
};
const doc = {
  querySelector: () => ({ dataset: { tool: toolId } }),
  getElementById: id => elements[id],
  createElement: () => ({
    href: '',
    set download(value) { downloaded = value; },
    click: () => {}
  }),
  execCommand: () => true
};
const context = {
  document: doc,
  navigator: { clipboard: { writeText: async text => { copied = text; } } },
  FormData: class { get(key) { return values[key] || ''; } },
  Blob,
  URL: { createObjectURL: () => 'blob:test', revokeObjectURL: () => {} },
  setTimeout: callback => callback(),
  alert: message => alerts.push(message),
  console
};

async function run() {
  vm.createContext(context);
  vm.runInContext(source, context);
  handlers['form:submit']({ preventDefault() {} });
  const output = elements.result.value;
  if (!output || output.length < 100) throw new Error(`Tool ${toolId} did not generate usable output`);

  await handlers['copy:click']();
  if (copied !== output) throw new Error(`Tool ${toolId} clipboard result differed from generated output`);

  handlers['download:click']();
  if (!downloaded.endsWith('.txt')) throw new Error(`Tool ${toolId} did not create a TXT download`);

  elements.result.value = '';
  await handlers['copy:click']();
  handlers['download:click']();
  if (alerts.length !== 3 || alerts[1] !== '請先產生內容。' || alerts[2] !== '請先產生內容。') throw new Error(`Tool ${toolId} did not report both empty-output errors`);
}

run().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
