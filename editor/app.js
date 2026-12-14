/**
 * Market Island Studio - Client Application & Live 3D Preview Engine
 */

// Initial Blank State with 5 Islands
const defaultState = {
  projectTitle: "我的行銷島",
  targetDir: "",
  brand: {
    name: "我的品牌",
    slogan: "歡迎來到我們的微縮世界",
    avatar: ""
  },
  islands: [
    {
      id: "center",
      name: "中央島",
      color: "#fffaf0",
      description: "微縮島嶼的核心地標與起點",
      items: [
        {
          id: "item_c1",
          type: "text",
          title: "歡迎光臨",
          content: "歡迎漫遊我們的微縮島嶼，探索更多精彩內容！",
          url: "",
          image: ""
        }
      ]
    },
    {
      id: "island_1",
      name: "故事島",
      color: "#fbe8db",
      description: "探索品牌故事與創立初心",
      items: [
        {
          id: "item_1_1",
          type: "text",
          title: "創始故事",
          content: "在一個充滿靈感的午後，我們開始了這趟有趣的創作旅程...",
          url: "",
          image: ""
        }
      ]
    },
    {
      id: "island_2",
      name: "產品島",
      color: "#e4eff5",
      description: "精選產品與原創作品展示",
      items: [
        {
          id: "item_2_1",
          type: "image",
          title: "旗艦新品",
          content: "點擊檢視產品圖片與規格說明",
          url: "",
          image: ""
        }
      ]
    },
    {
      id: "island_3",
      name: "連結島",
      color: "#e8ebf5",
      description: "官方社群與官方網站傳送門",
      items: [
        {
          id: "item_3_1",
          type: "link",
          title: "官方網站",
          content: "造訪我們的官方網站以獲取更多資訊",
          url: "https://example.com",
          image: ""
        }
      ]
    },
    {
      id: "island_4",
      name: "意見島",
      color: "#e8f2ea",
      description: "用戶回饋與交流專區",
      items: [
        {
          id: "item_4_1",
          type: "text",
          title: "留言回饋",
          content: "歡迎留下您的寶貴建議與心聲！",
          url: "",
          image: ""
        }
      ]
    }
  ]
};

let appState = JSON.parse(JSON.stringify(defaultState));

// Modal / Editing tracking
let editingIslandIndex = -1;
let editingItemIndex = -1;
let currentItemType = "text";

/* ==========================================================================
   1. DOM & EVENT LISTENERS
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  initUI();
  init3DPreview();
  renderLeftPane();
  update3DScene();

  // Prompt for target directory if not set
  checkFolderSetup();
});

function checkFolderSetup() {
  if (!appState.targetDir) {
    document.getElementById("modal-folder-picker").style.display = "grid";
  }
}

function initUI() {
  // Folder Picker Buttons
  document.getElementById("btn-browse-folder").onclick = selectTargetFolder;
  document.getElementById("btn-browse-init-folder").onclick = selectTargetFolder;
  const btnCloseInit = document.getElementById("btn-close-init-folder");
  if (btnCloseInit) {
    btnCloseInit.onclick = () => document.getElementById("modal-folder-picker").style.display = "none";
  }
  const btnSkipInit = document.getElementById("btn-skip-init-folder");
  if (btnSkipInit) {
    btnSkipInit.onclick = () => document.getElementById("modal-folder-picker").style.display = "none";
  }
  const btnAddIsl = document.getElementById("btn-add-island");
  if (btnAddIsl) {
    btnAddIsl.onclick = addNewIsland;
  }
  document.getElementById("btn-confirm-init-folder").onclick = () => {
    const val = document.getElementById("input-init-folder").value.trim();
    if (val) {
      setTargetDirectory(val);
      document.getElementById("modal-folder-picker").style.display = "none";
    } else {
      alert("請輸入或選擇有效的目標資料夾路徑！");
    }
  };

  // Brand Inputs
  const brandNameInput = document.getElementById("input-brand-name");
  brandNameInput.value = appState.brand.name;
  brandNameInput.oninput = () => {
    appState.brand.name = brandNameInput.value || "我的品牌";
    // Also update center island name if it's default
    if (appState.islands[0].name === "中央島" || appState.islands[0].name === defaultState.brand.name) {
      appState.islands[0].name = appState.brand.name;
      renderLeftPane();
    }
    update3DScene();
  };

  const brandSloganInput = document.getElementById("input-brand-slogan");
  brandSloganInput.value = appState.brand.slogan;
  brandSloganInput.oninput = () => {
    appState.brand.slogan = brandSloganInput.value;
  };

  // Brand Avatar Upload
  const avatarInput = document.getElementById("input-brand-avatar");
  avatarInput.onchange = e => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = evt => {
        appState.brand.avatar = evt.target.result;
        updateAvatarPreview();
        update3DScene();
      };
      reader.readAsDataURL(file);
    }
  };

  document.getElementById("btn-remove-avatar").onclick = () => {
    appState.brand.avatar = "";
    updateAvatarPreview();
    update3DScene();
  };

  // Export Project
  document.getElementById("btn-export-project").onclick = exportProject;

  // Reset to Sample
  document.getElementById("btn-reset-sample").onclick = () => {
    if (confirm("確定要重設為範例行銷島嗎？目前的未儲存修改將會被覆蓋。")) {
      appState = JSON.parse(JSON.stringify(defaultState));
      renderLeftPane();
      update3DScene();
    }
  };

  // Item Editor Modal Events
  document.querySelectorAll(".type-tab").forEach(tab => {
    tab.onclick = () => {
      document.querySelectorAll(".type-tab").forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      setItemModalType(tab.dataset.type);
    };
  });

  document.getElementById("btn-close-item-modal").onclick = closeItemModal;
  document.getElementById("btn-cancel-item-modal").onclick = closeItemModal;
  document.getElementById("btn-save-item").onclick = saveItemFromModal;

  // Item Image Upload in Modal
  const itemFileInput = document.getElementById("item-input-file");
  const itemDropzone = document.getElementById("item-image-dropzone");
  itemDropzone.onclick = e => {
    if (e.target.id !== "btn-remove-item-image") {
      itemFileInput.click();
    }
  };
  itemFileInput.onchange = e => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = evt => {
        modalImageData = evt.target.result;
        showModalImagePreview(modalImageData);
      };
      reader.readAsDataURL(file);
    }
  };
  document.getElementById("btn-remove-item-image").onclick = e => {
    e.stopPropagation();
    modalImageData = "";
    showModalImagePreview("");
  };

  // Open Exported Folder Explorer
  document.getElementById("btn-open-folder-explorer").onclick = () => {
    if (appState.targetDir) {
      fetch("/api/open-folder?path=" + encodeURIComponent(appState.targetDir));
    }
  };
  document.getElementById("btn-preview-in-browser").onclick = () => {
    if (appState.targetDir) {
      window.open("/preview-exported/", "_blank");
    }
  };
}

let modalImageData = "";

function updateAvatarPreview() {
  const preview = document.getElementById("brand-avatar-preview");
  const removeBtn = document.getElementById("btn-remove-avatar");
  if (appState.brand.avatar) {
    preview.innerHTML = `<img src="${appState.brand.avatar}">`;
    removeBtn.style.display = "inline-block";
  } else {
    preview.innerHTML = "🏝️";
    removeBtn.style.display = "none";
  }
}

function setTargetDirectory(path) {
  appState.targetDir = path;
  document.getElementById("display-target-dir").textContent = path;
  document.getElementById("input-init-folder").value = path;
}

async function selectTargetFolder() {
  try {
    const res = await fetch("/api/select-folder", { method: "POST" });
    const data = await res.json();
    if (data.folder) {
      setTargetDirectory(data.folder);
      document.getElementById("modal-folder-picker").style.display = "none";
    }
  } catch (err) {
    console.error("Folder select error:", err);
  }
}

/* ==========================================================================
   2. RENDER LEFT EDITOR PANE & ISLAND MANAGEMENT
   ========================================================================== */

const ISLAND_PALETTE = [
  "#fbe8db", "#e4eff5", "#e8ebf5", "#e8f2ea", "#fef3c7",
  "#f3e8ff", "#ffe4e6", "#e0f2fe", "#ede9fe", "#dcfce7",
  "#ffedd5", "#fae8ff"
];

function addNewIsland() {
  const newIndex = appState.islands.length;
  const color = ISLAND_PALETTE[(newIndex - 1) % ISLAND_PALETTE.length];
  const newIsland = {
    id: "island_" + Date.now(),
    name: `新島嶼 ${newIndex}`,
    color: color,
    description: "",
    items: []
  };
  appState.islands.push(newIsland);
  renderLeftPane();
  update3DScene();

  setTimeout(() => {
    const listEl = document.getElementById("islands-list");
    if (listEl && listEl.lastElementChild) {
      listEl.lastElementChild.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, 60);
}

function deleteIsland(idx) {
  if (idx === 0) {
    alert("中央島為品牌核心起點，不可刪除！");
    return;
  }
  const isl = appState.islands[idx];
  if (confirm(`確定要刪除「${isl.name}」嗎？島上的所有內容也會一併刪除。`)) {
    appState.islands.splice(idx, 1);
    renderLeftPane();
    update3DScene();
  }
}

function renderLeftPane() {
  updateAvatarPreview();
  const countBadge = document.getElementById("island-count-badge");
  if (countBadge) countBadge.textContent = `${appState.islands.length} 座島嶼`;

  const listEl = document.getElementById("islands-list");
  listEl.innerHTML = "";

  appState.islands.forEach((isl, idx) => {
    const isCenter = isl.id === "center";
    const card = document.createElement("div");
    card.className = "island-card";

    const badgeText = isCenter ? "★" : (idx < 10 ? "0" + idx : idx);

    card.innerHTML = `
      <div class="island-card-header" onclick="toggleIslandBody(${idx})">
        <div class="island-card-title">
          <span class="island-index-badge ${isCenter ? 'center' : ''}">${badgeText}</span>
          <h4 id="title-header-${idx}">${escapeHtml(isl.name)}</h4>
        </div>
        <div class="color-preview" id="color-preview-${idx}" style="background:${isl.color}"></div>
      </div>
      <div class="island-card-body" id="body-${idx}">
        <div class="row-inline">
          <div class="form-group" style="flex:2">
            <label>島名：</label>
            <input type="text" value="${escapeHtml(isl.name)}" oninput="onIslandNameChange(${idx}, this.value)">
          </div>
          <div class="form-group" style="flex:1">
            <label>主題色：</label>
            <div class="color-picker-wrap">
              <input type="color" value="${isl.color}" onchange="onIslandColorChange(${idx}, this.value)">
              <span style="font-size:12px;font-family:monospace">${isl.color}</span>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label>簡介說明：</label>
          <input type="text" value="${escapeHtml(isl.description || '')}" placeholder="這座島的主題或簡短說明" oninput="onIslandDescChange(${idx}, this.value)">
        </div>

        <div class="island-items-box">
          <div class="island-items-header">
            <h5>島上擺放的內容 (${isl.items ? isl.items.length : 0})</h5>
            <button class="btn btn-sm btn-primary" onclick="openAddItemModal(${idx})">+ 新增內容</button>
          </div>
          <div class="items-list" id="items-list-${idx}">
            ${renderItemsList(isl, idx)}
          </div>
        </div>

        ${!isCenter ? `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px; padding-top:10px; border-top:1px dashed var(--border);">
          <span style="font-size:12px; color:var(--text-muted)">島嶼編號 #${idx}</span>
          <button class="btn btn-sm btn-outline text-danger" onclick="deleteIsland(${idx})">🗑️ 刪除此島嶼</button>
        </div>` : ''}
      </div>
    `;

    listEl.appendChild(card);
  });
}

function renderItemsList(isl, islIdx) {
  if (!isl.items || !isl.items.length) {
    return `<div style="font-size:12px;color:var(--text-muted);text-align:center;padding:10px">目前尚無內容，點擊右上角「+ 新增內容」添加文字、圖片或超連結</div>`;
  }
  return isl.items.map((item, itemIdx) => `
    <div class="item-row">
      <div class="item-info">
        <span class="item-type-tag ${item.type}">${item.type === 'link' ? '🔗 連結' : item.type === 'image' ? '🖼️ 圖片' : '📝 文字'}</span>
        <span class="item-title">${escapeHtml(item.title)}</span>
      </div>
      <div class="item-actions">
        <button class="btn btn-sm btn-outline" onclick="openEditItemModal(${islIdx}, ${itemIdx})">編輯</button>
        <button class="btn btn-sm btn-outline text-danger" onclick="deleteItem(${islIdx}, ${itemIdx})">刪除</button>
      </div>
    </div>
  `).join("");
}

function toggleIslandBody(idx) {
  const body = document.getElementById(`body-${idx}`);
  if (body) {
    body.style.display = body.style.display === "none" ? "flex" : "none";
  }
}

function onIslandNameChange(idx, val) {
  appState.islands[idx].name = val || (idx === 0 ? "中央島" : `島嶼 ${idx}`);
  document.getElementById(`title-header-${idx}`).textContent = appState.islands[idx].name;
  update3DScene();
}

function onIslandColorChange(idx, val) {
  appState.islands[idx].color = val;
  document.getElementById(`color-preview-${idx}`).style.background = val;
  update3DScene();
}

function onIslandDescChange(idx, val) {
  appState.islands[idx].description = val;
}

/* ==========================================================================
   3. ITEM MODAL (ADD / EDIT)
   ========================================================================= */

function openAddItemModal(islIdx) {
  editingIslandIndex = islIdx;
  editingItemIndex = -1;
  document.getElementById("item-modal-title").textContent = `新增內容至【${appState.islands[islIdx].name}】`;
  document.getElementById("item-input-title").value = "";
  document.getElementById("item-input-content").value = "";
  document.getElementById("item-input-url").value = "";
  modalImageData = "";
  showModalImagePreview("");
  setItemModalType("text");
  document.getElementById("modal-item-editor").style.display = "grid";
}

function openEditItemModal(islIdx, itemIdx) {
  editingIslandIndex = islIdx;
  editingItemIndex = itemIdx;
  const item = appState.islands[islIdx].items[itemIdx];
  document.getElementById("item-modal-title").textContent = `編輯內容：${item.title}`;
  document.getElementById("item-input-title").value = item.title || "";
  document.getElementById("item-input-content").value = item.content || "";
  document.getElementById("item-input-url").value = item.url || "";
  modalImageData = item.image || "";
  showModalImagePreview(modalImageData);
  setItemModalType(item.type || "text");
  document.getElementById("modal-item-editor").style.display = "grid";
}

function closeItemModal() {
  document.getElementById("modal-item-editor").style.display = "none";
}

function setItemModalType(type) {
  currentItemType = type;
  document.querySelectorAll(".type-tab").forEach(tab => {
    tab.classList.toggle("active", tab.dataset.type === type);
  });
  document.getElementById("field-image-group").style.display = type === "image" ? "block" : "none";
  document.getElementById("field-link-group").style.display = type === "link" ? "block" : "none";
}

function showModalImagePreview(data) {
  const pBox = document.getElementById("item-image-preview-box");
  const eBox = document.getElementById("item-image-empty-box");
  const imgEl = document.getElementById("item-image-preview");
  if (data) {
    imgEl.src = data;
    pBox.style.display = "block";
    eBox.style.display = "none";
  } else {
    pBox.style.display = "none";
    eBox.style.display = "block";
  }
}

function saveItemFromModal() {
  const title = document.getElementById("item-input-title").value.trim();
  if (!title) {
    alert("請輸入項目標題！");
    return;
  }
  const content = document.getElementById("item-input-content").value.trim();
  const url = document.getElementById("item-input-url").value.trim();

  const itemObj = {
    id: editingItemIndex >= 0 ? appState.islands[editingIslandIndex].items[editingItemIndex].id : "item_" + Date.now(),
    type: currentItemType,
    title,
    content,
    url: currentItemType === "link" ? url : "",
    image: currentItemType === "image" ? modalImageData : ""
  };

  if (!appState.islands[editingIslandIndex].items) {
    appState.islands[editingIslandIndex].items = [];
  }

  if (editingItemIndex >= 0) {
    appState.islands[editingIslandIndex].items[editingItemIndex] = itemObj;
  } else {
    appState.islands[editingIslandIndex].items.push(itemObj);
  }

  closeItemModal();
  renderLeftPane();
  update3DScene();
}

function deleteItem(islIdx, itemIdx) {
  if (confirm("確定要刪除此內容項目嗎？")) {
    appState.islands[islIdx].items.splice(itemIdx, 1);
    renderLeftPane();
    update3DScene();
  }
}

/* ==========================================================================
   4. REAL-TIME 3D PREVIEW ENGINE (THREE.JS)
   ========================================================================== */

let scene, cam, renderer, water;
const HUBS = [], BRIDGES = [];
const ISR = 10.5, GAP = 3.2, AP = ISR * Math.cos(Math.PI / 6), DD = 2 * AP + GAP;
const cellPos = ([q, r]) => [(q + r / 2) * DD, r * DD * Math.sin(Math.PI / 3)];

const HEX_PRESETS = [
  [0, 0],    // 0: Center
  [-1, 0],   // 1: Story / Left
  [1, 0],    // 2: Product / Right
  [0, -1],   // 3: Link / Top
  [0, 1],    // 4: Feedback / Bottom
  [-1, 1],   // 5: Ring 1 bottom-left
  [1, -1],   // 6: Ring 1 top-right
  // Ring 2
  [0, -2],   // 7
  [0, 2],    // 8
  [2, 0],    // 9
  [-2, 0],   // 10
  [1, -2],   // 11
  [-1, 2],   // 12
  [2, -1],   // 13
  [-2, 1],   // 14
  [1, 1],    // 15
  [-1, -1],  // 16
  [2, -2],   // 17
  [-2, 2],   // 18
  // Ring 3
  [0, -3], [0, 3], [3, 0], [-3, 0],
  [1, -3], [-1, 3], [2, -3], [-2, 3],
  [3, -1], [-3, 1], [3, -2], [-3, 2],
  [1, 2], [-1, -2], [2, 1], [-2, -1],
  [3, -3], [-3, 3]
];

function getIslandCell(idx) {
  if (idx < HEX_PRESETS.length) return HEX_PRESETS[idx];
  const ring = Math.floor((Math.sqrt(idx) - 1) / 2) + 1;
  const a = (idx * 60) * Math.PI / 180;
  return [Math.round(ring * Math.cos(a)), Math.round(ring * Math.sin(a))];
}

const ISLX = {};
const dynamicGroup = new THREE.Group();
const LAB = [];
const labelsEl = document.getElementById("labels");

let camPitch = 0.55, camYaw = 0, camDist = 26, sbMode = false;
let isDragging = false, dragStart = { x: 0, y: 0 };
const ANIM = [];

function init3DPreview() {
  const container = document.getElementById("stage");
  if (!container) return;

  if (typeof THREE === "undefined") {
    console.error("Three.js not loaded");
    container.innerHTML = '<div style="color:#d97706;padding:24px;font-weight:700;">Three.js 正在載入或載入失敗，請確認檔案正常...</div>';
    return;
  }

  const w = container.clientWidth || Math.floor(window.innerWidth * 0.52) || 800;
  const h = container.clientHeight || Math.floor(window.innerHeight - 64) || 600;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9dd3de);
  scene.fog = new THREE.FogExp2(0x9dd3de, 0.007);

  cam = new THREE.PerspectiveCamera(45, (w > 0 && h > 0) ? (w / h) : 1.33, 0.1, 800);
  renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.innerHTML = "";
  container.appendChild(renderer.domElement);

  const hemi = new THREE.HemisphereLight(0xffffff, 0x446655, 0.75);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff5ea, 1.25);
  sun.position.set(-25, 45, 25);
  sun.castShadow = true;
  scene.add(sun);

  // Animated Water
  const wg = new THREE.PlaneGeometry(600, 600, 60, 60);
  water = new THREE.Mesh(wg, new THREE.MeshLambertMaterial({ color: 0x367f94, flatShading: true }));
  water.rotation.x = -Math.PI / 2; water.position.y = -6; water.receiveShadow = true;
  scene.add(water);

  scene.add(dynamicGroup);

  // Drag interaction
  container.addEventListener("pointerdown", e => {
    isDragging = true;
    dragStart = { x: e.clientX, y: e.clientY };
  });
  window.addEventListener("pointermove", e => {
    if (!isDragging) return;
    camYaw += (e.clientX - dragStart.x) * 0.006;
    camPitch = Math.max(0.18, Math.min(1.35, camPitch - (e.clientY - dragStart.y) * 0.005));
    dragStart = { x: e.clientX, y: e.clientY };
  });
  window.addEventListener("pointerup", () => isDragging = false);
  container.addEventListener("wheel", e => {
    camDist = Math.max(10, Math.min(90, camDist + e.deltaY * 0.02));
  });

  // Buttons
  document.getElementById("btn-toggle-sandbox").onclick = () => {
    sbMode = !sbMode;
    document.getElementById("btn-toggle-sandbox").classList.toggle("btn-primary", sbMode);
  };
  document.getElementById("btn-reset-cam").onclick = () => {
    camPitch = 0.55; camYaw = 0; camDist = 26; sbMode = false;
    document.getElementById("btn-toggle-sandbox").classList.remove("btn-primary");
  };

  if (window.ResizeObserver) {
    const ro = new ResizeObserver(() => onWindowResize());
    ro.observe(container);
  }
  window.addEventListener("resize", onWindowResize);
  setTimeout(onWindowResize, 50);
  setTimeout(onWindowResize, 200);

  tickPreview();
}

function onWindowResize() {
  const container = document.getElementById("stage");
  if (!container || !renderer || !cam) return;
  const w = container.clientWidth || Math.floor(window.innerWidth * 0.52);
  const h = container.clientHeight || Math.floor(window.innerHeight - 64);
  if (w > 0 && h > 0) {
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
    renderer.setSize(w, h);
  }
}

function C(X, deg, r) {
  const a = (deg - 30) * Math.PI / 180;
  return [X.x + Math.cos(a) * r, X.z + Math.sin(a) * r];
}

/* Rebuild 3D scene when state changes */
function update3DScene() {
  if (!scene) return;

  // Clear dynamic group & labels
  while (dynamicGroup.children.length > 0) {
    dynamicGroup.remove(dynamicGroup.children[0]);
  }
  labelsEl.innerHTML = "";
  LAB.length = 0;
  HUBS.length = 0;
  BRIDGES.length = 0;
  ANIM.length = 0;

  const mat = c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 });

  // 1. Calculate Island positions and build hubs
  const islandNodes = appState.islands.map((isl, idx) => {
    const cell = getIslandCell(idx);
    const [x, z] = cellPos(cell);
    return { isl, id: isl.id, idx, cell, x, z };
  });

  // Calculate dynamic bridge pairs between adjacent islands
  const bridgeList = [];
  for (let i = 0; i < islandNodes.length; i++) {
    for (let j = i + 1; j < islandNodes.length; j++) {
      const A = islandNodes[i], B = islandNodes[j];
      const dist = Math.hypot(A.x - B.x, A.z - B.z);
      // In hex grid with step DD, adjacent centers are at distance DD
      if (Math.abs(dist - DD) < 1.0) {
        bridgeList.push([A.id, B.id]);
      }
    }
  }

  // Ensure every non-center island connects to at least its closest neighbor
  for (let i = 1; i < islandNodes.length; i++) {
    const curr = islandNodes[i];
    const hasBridge = bridgeList.some(([a, b]) => a === curr.id || b === curr.id);
    if (!hasBridge) {
      let bestDist = Infinity, bestId = null;
      for (let j = 0; j < islandNodes.length; j++) {
        if (i === j) continue;
        const other = islandNodes[j];
        const dist = Math.hypot(curr.x - other.x, curr.z - other.z);
        if (dist < bestDist) {
          bestDist = dist;
          bestId = other.id;
        }
      }
      if (bestId) {
        bridgeList.push([curr.id, bestId]);
      }
    }
  }

  // Build 3D island hubs
  islandNodes.forEach(({ isl, idx, x, z }) => {
    const topHex = parseInt((isl.color || "#ffffff").replace("#", "0x")) || 0xffffff;
    const g = new THREE.Group(); g.position.set(x, 0, z); dynamicGroup.add(g);
    const topCyl = new THREE.Mesh(new THREE.CylinderGeometry(ISR, ISR, 0.5, 6), mat(topHex));
    topCyl.position.y = -0.25; topCyl.receiveShadow = true; g.add(topCyl);

    const rim = new THREE.Mesh(new THREE.CylinderGeometry(ISR + 0.2, ISR + 0.2, 0.35, 6), mat(0xc8dde2));
    rim.position.y = -0.65; g.add(rim);
    const cliff = new THREE.Mesh(new THREE.CylinderGeometry(ISR * 0.96, ISR * 0.78, 3.8, 6), mat(0xd4c6a9));
    cliff.position.y = -2.6; g.add(cliff);

    const hub = { x, z, r: ISR, ap: ISR * Math.cos(Math.PI / 6), group: g };
    HUBS.push(hub);
    ISLX[isl.id] = { x, z, hub, isl };
  });

  // Build bridges
  bridgeList.forEach(([a, b]) => {
    if (ISLX[a] && ISLX[b]) {
      const A = ISLX[a].hub, B = ISLX[b].hub;
      const dx = B.x - A.x, dz = B.z - A.z, L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L;
      const s = A.ap - 1.2, e = L - B.ap + 1.2, len = Math.max(1, e - s);
      const bg = new THREE.Group(); bg.position.set(A.x + ux * s, 0, A.z + uz * s);
      bg.rotation.y = Math.atan2(ux, uz); dynamicGroup.add(bg);

      const deck = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.16, len), mat(0xdcc9a3));
      deck.position.set(0, 0.35, len / 2); bg.add(deck);

      [-1.25, 1.25].forEach(side => {
        const rail = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.65, len), mat(0xa88a65));
        rail.position.set(side, 0.7, len / 2); bg.add(rail);
      });
    }
  });

  // 2. Build items and labels for each island
  appState.islands.forEach((isl, islIdx) => {
    const X = ISLX[isl.id];
    if (!X) return;
    const isCenter = isl.id === "center";

    // 3D Floating Island Title
    const labelBadge = isCenter ? "★" : (islIdx < 10 ? "0" + islIdx : islIdx);
    add3DLabel(
      `<b>${labelBadge}</b>${isl.name}`,
      isCenter ? "center-isl" : "isl",
      new THREE.Vector3(X.x, 7.2, X.z),
      () => focusIsland(isl)
    );

    // Centerpiece for Center Island
    if (isCenter) {
      const cg = new THREE.Group(); cg.position.set(X.x, 0, X.z); dynamicGroup.add(cg);
      const base1 = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.3, 16), mat(0xe8e2d4));
      base1.position.y = 0.15; cg.add(base1);

      const plinth = new THREE.Group(); plinth.position.y = 1.6; cg.add(plinth);
      const frame = new THREE.Mesh(new THREE.BoxGeometry(2.2, 2.2, 0.35), mat(0xc98b1b));
      plinth.add(frame);

      if (appState.brand.avatar) {
        new THREE.TextureLoader().load(appState.brand.avatar, tex => {
          const avM = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.9), new THREE.MeshBasicMaterial({ map: tex }));
          avM.position.z = 0.19; plinth.add(avM);
          const avB = avM.clone(); avB.rotation.y = Math.PI; avB.position.z = -0.19; plinth.add(avB);
        });
      }
      ANIM.push(t => {
        plinth.rotation.y = t * 0.45;
        plinth.position.y = 1.6 + Math.sin(t * 1.5) * 0.12;
      });
    }

    // Island items
    const items = isl.items || [];
    const n = items.length;
    items.forEach((item, k) => {
      const deg = (k / Math.max(1, n)) * 360 + (isCenter ? 45 : 0);
      const dist = isCenter ? 5.2 : 6.0;
      const [px, pz] = C(X, deg, dist);

      const g = new THREE.Group(); g.position.set(px, 0, pz); dynamicGroup.add(g);
      const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.25, 0.35, 16), mat(0xdceef2));
      ped.position.y = 0.175; g.add(ped);

      const itemG = new THREE.Group(); itemG.position.y = 0.38; g.add(itemG);

      if (item.type === "image") {
        const board = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.9, 0.1), mat(0x333333));
        board.position.y = 0.5; itemG.add(board);
        if (item.image) {
          new THREE.TextureLoader().load(item.image, tex => {
            const plane = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.8), new THREE.MeshBasicMaterial({ map: tex }));
            plane.position.set(0, 0.5, 0.06); itemG.add(plane);
          });
        }
        add3DLabel(`<span class="no">🖼️</span>${item.title}`, "sub img", new THREE.Vector3(px, 2.7, pz), () => previewItemInfo(isl, item));
      } else if (item.type === "link") {
        const arch = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.1, 8, 20), mat(0x2a7082));
        arch.position.y = 0.9; itemG.add(arch);
        ANIM.push(t => arch.rotation.y = t * 0.9);
        add3DLabel(`<span class="no">🔗</span>${item.title}`, "sub link", new THREE.Vector3(px, 2.7, pz), () => previewItemInfo(isl, item));
      } else {
        const baseBox = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.7, 0.12), mat(0xe37f2a));
        baseBox.position.y = 0.45; itemG.add(baseBox);
        add3DLabel(`<span class="no">📝</span>${item.title}`, "sub", new THREE.Vector3(px, 2.7, pz), () => previewItemInfo(isl, item));
      }
    });
  });
}

function add3DLabel(html, cls, anchor, onClick) {
  const b = document.createElement("button");
  b.className = "zl " + cls; b.innerHTML = html;
  if (onClick) b.onclick = onClick;
  labelsEl.appendChild(b);
  LAB.push({ el: b, anchor });
}

function focusIsland(isl) {
  const X = ISLX[isl.id];
  camYaw = Math.atan2(X.x, X.z);
}

function previewItemInfo(isl, item) {
  alert(`【${isl.name} · ${item.title}】\n\n${item.content || '(無內容說明)'}\n${item.url ? '\n超連結：' + item.url : ''}`);
}

const clock = new THREE.Clock();
function tickPreview() {
  requestAnimationFrame(tickPreview);
  const t = clock.getElapsedTime();
  ANIM.forEach(fn => fn(t));

  const targetDist = sbMode ? 52 : camDist;
  const targetPitch = sbMode ? 1.25 : camPitch;
  const cx = Math.sin(camYaw) * Math.cos(targetPitch) * targetDist;
  const cy = Math.sin(targetPitch) * targetDist + (sbMode ? 15 : 2);
  const cz = Math.cos(camYaw) * Math.cos(targetPitch) * targetDist;
  cam.position.set(cx, cy, cz);
  cam.lookAt(0, 1.2, 0);

  const container = document.getElementById("stage");
  if (container) {
    const W = container.clientWidth, H = container.clientHeight;
    LAB.forEach(l => {
      const p = l.anchor.clone().project(cam);
      const inFront = p.z < 1;
      l.el.style.left = `${(p.x * 0.5 + 0.5) * W}px`;
      l.el.style.top = `${(-p.y * 0.5 + 0.5) * H}px`;
      const dist = cam.position.distanceTo(l.anchor);
      l.el.classList.toggle("far", !(inFront && (sbMode ? dist < 95 : dist < 65)));
    });
  }

  renderer.render(scene, cam);
}

/* ==========================================================================
   5. EXPORT PROJECT VIA PYTHON BACKEND
   ========================================================================== */

async function exportProject() {
  if (!appState.targetDir) {
    document.getElementById("modal-folder-picker").style.display = "grid";
    return;
  }

  try {
    const res = await fetch("/api/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(appState)
    });
    const result = await res.json();
    if (result.success) {
      document.getElementById("export-success-path").textContent = appState.targetDir;
      document.getElementById("modal-export-success").style.display = "grid";
    } else {
      alert("匯出失敗：" + (result.error || "未知錯誤"));
    }
  } catch (err) {
    alert("連線後端錯誤，請確認 Python Studio 服務正在運行！");
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
