const SLIDE_ID = "1Hio5hh_ko_6HMg8y0uwQeddCDJnKVFOAxsuiC57o9cw";
const FOLDER_ID = "1tA-EWKY70G2m3E3Djk0VOnjbixMBsKzq";
const base = `https://docs.google.com/presentation/d/${SLIDE_ID}`;
const links = {
  view: `${base}/edit?usp=sharing`,
  present: `${base}/present`,
  pdf: `${base}/export/pdf`,
  folder: `https://drive.google.com/drive/folders/${FOLDER_ID}`,
};
const $$ = (s) => document.querySelectorAll(s);

$$("[data-link]").forEach((a) => {
  a.href = links[a.dataset.link];
  a.target = "_blank";
  a.rel = "noopener";
});

function select(buttons, current) {
  buttons.forEach((b) => b.classList.toggle("active", b === current));
}

$$("nav button").forEach((b) => (b.onclick = () => {
  select($$("nav button"), b);
  $$(".tab").forEach((t) => t.classList.toggle("active", t.id === b.dataset.tab));
}));

const player = document.getElementById("player");
const TOTAL = 9;
let current = 1;
function show(n) {
  current = Math.min(Math.max(n, 1), TOTAL);
  const url = `${base}/embed?rm=minimal&slide=id.p${current}`;
  // replace: 슬라이드를 넘겨도 휴대폰 '뒤로 가기' 기록이 쌓이지 않는다
  if (player.src) player.contentWindow.location.replace(url);
  else player.src = url;
  document.getElementById("page").textContent = `${current} / ${TOTAL}`;
  document.getElementById("prev").disabled = current === 1;
  document.getElementById("next").disabled = current === TOTAL;
  const chip = current === 1 ? "1" : current < 7 ? "2" : "7";
  select($$(".chip"), document.querySelector(`.chip[data-slide="${chip}"]`));
}
$$(".chip").forEach((c) => (c.onclick = () => show(Number(c.dataset.slide))));
document.getElementById("prev").onclick = () => show(current - 1);
document.getElementById("next").onclick = () => show(current + 1);
show(1);

// ai 폴더 목록 (sync.py 가 만든 files.json)
let files = [];
const list = document.getElementById("list");
const status = document.getElementById("status");

function render(keyword = "") {
  const found = files.filter((f) => f.name.toLowerCase().includes(keyword.toLowerCase()));
  list.replaceChildren(...found.map((f) => {
    const li = document.createElement("li");
    const a = document.createElement("a");
    const small = document.createElement("small");
    a.href = f.url;
    a.target = "_blank";
    a.rel = "noopener";
    a.textContent = f.name;
    small.textContent = `${f.type} · ${f.modified}`;
    a.append(small);
    li.append(a);
    return li;
  }));
}

const load = () => fetch("files.json", { cache: "no-store" })
  .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
  .then((data) => {
    files = data.files;
    status.textContent = `마지막 동기화: ${data.synced} · 파일 ${files.length}개 · 비공개 파일은 권한이 있는 계정만 열 수 있습니다.`;
    render();
  })
  .catch(() => (status.textContent = "files.json 을 읽지 못했습니다. python sync.py 를 실행하세요."));

load();

// '넣기' 버튼: 로컬 server.py 가 있으면 업로드, 없으면(GitHub Pages) Drive 폴더를 연다
const picker = document.getElementById("picker");
const notice = document.getElementById("notice");
let canUpload = false;
fetch("api/ping").then((r) => r.ok && r.json()).then((d) => (canUpload = !!d?.upload)).catch(() => {});

document.getElementById("add").onclick = () =>
  canUpload ? picker.click() : window.open(links.folder, "_blank", "noopener");

async function upload(fileList) {
  const done = [], failed = [];
  for (const file of fileList) {
    notice.textContent = `올리는 중: ${file.name}`;
    try {
      const r = await fetch("api/upload", {
        method: "POST",
        headers: { "X-AI-Room": "upload", "X-Filename": encodeURIComponent(file.name) },
        body: file,
      });
      const data = await r.json();
      if (!r.ok) throw new Error(data.error);
      done.push(file.name);
    } catch (e) {
      failed.push(`${file.name} (${e.message})`);
    }
  }
  notice.textContent = [done.length && `✅ 넣기 완료: ${done.join(", ")}`,
    failed.length && `❌ 실패: ${failed.join(", ")}`].filter(Boolean).join(" · ");
  await load();
}
picker.onchange = () => upload([...picker.files]).then(() => (picker.value = ""));

const drop = document.getElementById("files");
drop.ondragover = (e) => e.preventDefault();
drop.ondrop = (e) => {
  e.preventDefault();
  if (canUpload) upload([...e.dataTransfer.files]);
};

document.getElementById("search").oninput = (e) => render(e.target.value);
