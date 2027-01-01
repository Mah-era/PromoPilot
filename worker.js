const progress = (message) => postMessage({ message });
async function bytes(url) {
  const res = await fetch(url);
  if (!res.ok) throw Error(url + " " + res.status);
  return new Uint8Array(await res.arrayBuffer());
}
let py;
function sync(load) {
  return new Promise((ok, bad) =>
    py.FS.syncfs(load, (e) => (e ? bad(e) : ok())),
  );
}
async function init() {
  progress("Loading the browser runtime…");
  importScripts("runtime/pyodide.js");
  py = await loadPyodide({ indexURL: new URL("runtime/", location.href).href });
  const fs = py.FS;
  fs.mkdir("/workspace");
  fs.chdir("/workspace");
  fs.mkdir("state");
  fs.mount(fs.filesystems.IDBFS, {}, "state");
  await sync(true);
  progress("Loading statistical models and campaign data…");
  await Promise.all([
    py.loadPackage([
      "jinja2",
      "requests",
      "scipy",
      "pyarrow",
      "statsmodels",
      "sqlite3",
      "lxml",
      "pillow",
      "typing-extensions",
      "scikit-learn",
    ]),
    bytes("project.zip").then((b) => py.unpackArchive(b, "zip")),
    bytes("libraries.zip").then((b) => py.unpackArchive(b, "zip")),
  ]);
  progress("Preparing the campaign panel…");
  await py.runPythonAsync(`
import os, sys, io, json
sys.path.insert(0,"/workspace")
os.environ.update(DB='state/db.sqlite',UPLOAD_DIR='state',OMP_NUM_THREADS='1')
import app
client=app.app.test_client()
def handle(op, payload):
    if op=='preview':
        d=json.loads(payload)
        r=client.post('/api/preview',data=dict(mapping=d['mapping'],files=[(io.BytesIO(open('incoming'+str(i),'rb').read()),name) for i,name in enumerate(d['names'])]))
    else:
        r=client.post('/api/'+op,data=payload,content_type='application/json')
    data=r.get_data()
    if r.status_code!=200:raise ValueError(data.decode())
    return data if op=='export' else data.decode()
`);
}
let queue = Promise.resolve();
onmessage = ({ data: { id, op, payload, files } }) => {
  queue = queue.then(async () => {
    try {
      if (!py) await init();
      for (let i = 0; i < files.length; i++)
        py.FS.writeFile(
          "incoming" + i,
          new Uint8Array(await files[i].arrayBuffer()),
        );
      const call = py.globals.get("handle");
      let result;
      try {
        result = call(op, payload);
      } finally {
        call.destroy();
        files.forEach((_, i) => py.FS.unlink("incoming" + i));
      }
      if (
        [
          "confirm",
          "generate",
          "save",
          "delete",
          "restore",
          "preview",
        ].includes(op)
      )
        await sync(false);
      if (op === "export") {
        let buf = result.toJs().slice();
        result.destroy();
        result = buf;
      }
      postMessage({ id, result });
    } catch (e) {
      console.error(e);
      postMessage({ id, error: String(e) });
    }
  });
};
