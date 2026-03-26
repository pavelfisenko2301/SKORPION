const canvas = document.getElementById("sceneCanvas");
const ctx = canvas.getContext("2d");
const photoInput = document.getElementById("photoInput");
const resetFocusBtn = document.getElementById("resetFocusBtn");
const useDemoBtn = document.getElementById("useDemoBtn");
const downloadVideoBtn = document.getElementById("downloadVideoBtn");
const downloadLink = document.getElementById("downloadLink");
const statusText = document.getElementById("statusText");
const focusBadge = document.getElementById("focusBadge");

const scene = {
    image: null,
    focus: { x: 0.63, y: 0.72 },
    draggingFocus: false,
    isRecording: false,
    downloadUrl: null,
    timeOffset: performance.now()
};

const CHARACTERS = [
    {
        key: "mita-soft",
        label: "Милая Мита",
        colorMain: "#ff8fc3",
        colorAccent: "#ffd7ea",
        colorHair: "#7a3e59",
        colorArms: "#ffe0ee",
        start: { x: -0.18, y: 0.72 },
        speed: 0.26,
        bounce: 0.02,
        scale: 0.92,
        side: "left"
    },
    {
        key: "mita-run",
        label: "Бегущая Мита",
        colorMain: "#ffb36f",
        colorAccent: "#ffe2c2",
        colorHair: "#8f5030",
        colorArms: "#fff1dd",
        start: { x: 1.2, y: 0.68 },
        speed: 0.34,
        bounce: 0.03,
        scale: 0.82,
        side: "right"
    },
    {
        key: "kepochka",
        label: "Кепочка",
        colorMain: "#73b7ff",
        colorAccent: "#d7ecff",
        colorHair: "#34537f",
        colorArms: "#eff7ff",
        start: { x: -0.2, y: 0.48 },
        speed: 0.22,
        bounce: 0.018,
        scale: 0.76,
        side: "left"
    }
];

function clamp(value, min, max) {
    return Math.min(Math.max(value, min), max);
}

function easeOutCubic(value) {
    return 1 - Math.pow(1 - value, 3);
}

function easeInOutSine(value) {
    return -(Math.cos(Math.PI * value) - 1) / 2;
}

function setStatus(text) {
    statusText.textContent = text;
}

function updateBadge() {
    focusBadge.textContent = `Точка объятий: ${Math.round(scene.focus.x * 100)}% / ${Math.round(scene.focus.y * 100)}%`;
}

function generateDemoImage() {
    const offscreen = document.createElement("canvas");
    offscreen.width = 768;
    offscreen.height = 1024;
    const ictx = offscreen.getContext("2d");

    const gradient = ictx.createLinearGradient(0, 0, offscreen.width, offscreen.height);
    gradient.addColorStop(0, "#f7f0e2");
    gradient.addColorStop(0.48, "#ebe5dc");
    gradient.addColorStop(1, "#d5d1c8");
    ictx.fillStyle = gradient;
    ictx.fillRect(0, 0, offscreen.width, offscreen.height);

    ictx.fillStyle = "#ece7de";
    ictx.fillRect(0, 180, offscreen.width, 320);
    ictx.fillStyle = "#f2efe8";
    for (let x = 0; x < offscreen.width; x += 56) {
        for (let y = 180; y < 500; y += 56) {
            ictx.beginPath();
            ictx.arc(x + 28, y + 28, 16, 0, Math.PI * 2);
            ictx.fill();
        }
    }

    ictx.fillStyle = "#cfc6bb";
    ictx.fillRect(0, 830, offscreen.width, 194);

    ictx.fillStyle = "#6b6b71";
    roundRect(ictx, 330, 620, 370, 220, 36);
    ictx.fill();
    ictx.fillStyle = "#ffffff";
    for (let i = 0; i < 5; i += 1) {
        ictx.beginPath();
        ictx.moveTo(380 + i * 60, 690);
        ictx.lineTo(395 + i * 60, 740);
        ictx.lineTo(450 + i * 60, 742);
        ictx.lineTo(405 + i * 60, 770);
        ictx.lineTo(422 + i * 60, 820);
        ictx.lineTo(380 + i * 60, 788);
        ictx.lineTo(338 + i * 60, 820);
        ictx.lineTo(355 + i * 60, 770);
        ictx.lineTo(310 + i * 60, 742);
        ictx.lineTo(365 + i * 60, 740);
        ictx.closePath();
        ictx.fill();
    }

    ictx.fillStyle = "#3d302d";
    roundRect(ictx, 315, 390, 250, 280, 26);
    ictx.fill();
    ictx.fillStyle = "#ffffff";
    ictx.fillRect(336, 408, 208, 214);
    ictx.fillStyle = "#f2d34f";
    ictx.fillRect(350, 480, 52, 100);
    ictx.fillStyle = "#da6c2a";
    ictx.fillRect(525, 490, 26, 90);

    ictx.strokeStyle = "#302926";
    ictx.lineWidth = 8;
    ictx.beginPath();
    ictx.moveTo(40, 572);
    ictx.lineTo(190, 572);
    ictx.lineTo(235, 816);
    ictx.lineTo(16, 816);
    ictx.closePath();
    ictx.stroke();
    ictx.strokeStyle = "#737573";
    ictx.lineWidth = 6;
    ictx.beginPath();
    ictx.moveTo(82, 586);
    ictx.lineTo(160, 812);
    ictx.moveTo(150, 586);
    ictx.lineTo(90, 812);
    ictx.stroke();
    ictx.fillStyle = "#ffd019";
    ictx.fillRect(65, 620, 122, 120);

    ictx.fillStyle = "#f1d279";
    ictx.fillRect(8, 850, 166, 162);
    ictx.fillStyle = "#d3cec8";
    ictx.fillRect(106, 872, 114, 128);
    ictx.fillStyle = "#64706a";
    ictx.fillRect(0, 892, 82, 132);

    ictx.save();
    ictx.translate(468, 710);
    ictx.rotate(-0.15);
    ictx.fillStyle = "#101114";
    roundRect(ictx, -174, -98, 260, 124, 44);
    ictx.fill();
    ictx.strokeStyle = "#7be0c0";
    ictx.lineWidth = 6;
    ictx.beginPath();
    ictx.moveTo(-120, -38);
    ictx.lineTo(-52, 8);
    ictx.lineTo(20, -28);
    ictx.lineTo(92, 14);
    ictx.stroke();
    ictx.fillStyle = "#f2c3a7";
    ictx.beginPath();
    ictx.ellipse(-78, 42, 82, 60, -0.28, 0, Math.PI * 2);
    ictx.fill();
    ictx.fillStyle = "#101114";
    ictx.fillRect(-156, 16, 42, 112);
    ictx.fillRect(-86, 10, 42, 132);
    ictx.fillRect(-116, 44, 36, 110);
    ictx.fillStyle = "#f6d93a";
    ictx.fillRect(-86, 86, 42, 34);
    ictx.fillRect(-156, 92, 42, 30);
    ictx.fillStyle = "#202226";
    ictx.fillRect(-172, -18, 32, 78);
    ictx.fillRect(44, -36, 30, 124);
    ictx.fillStyle = "#f2c3a7";
    ictx.beginPath();
    ictx.ellipse(52, 40, 60, 34, 1.18, 0, Math.PI * 2);
    ictx.fill();
    ictx.fillStyle = "#101114";
    ictx.beginPath();
    ictx.arc(40, -76, 76, 0, Math.PI * 2);
    ictx.fill();
    ictx.fillStyle = "#f4cdb8";
    ictx.beginPath();
    ictx.arc(42, -82, 58, 0, Math.PI * 2);
    ictx.fill();
    ictx.fillStyle = "#101114";
    ictx.fillRect(84, -102, 20, 32);
    ictx.fillStyle = "#101114";
    ictx.beginPath();
    ictx.arc(18, -92, 4, 0, Math.PI * 2);
    ictx.arc(54, -92, 4, 0, Math.PI * 2);
    ictx.fill();
    ictx.strokeStyle = "#cb7b7f";
    ictx.lineWidth = 3;
    ictx.beginPath();
    ictx.arc(36, -68, 18, 0.2, Math.PI - 0.2);
    ictx.stroke();
    ictx.restore();

    const img = new Image();
    img.src = offscreen.toDataURL("image/png");
    return img;
}

function roundRect(context, x, y, width, height, radius) {
    context.beginPath();
    context.moveTo(x + radius, y);
    context.lineTo(x + width - radius, y);
    context.quadraticCurveTo(x + width, y, x + width, y + radius);
    context.lineTo(x + width, y + height - radius);
    context.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
    context.lineTo(x + radius, y + height);
    context.quadraticCurveTo(x, y + height, x, y + height - radius);
    context.lineTo(x, y + radius);
    context.quadraticCurveTo(x, y, x + radius, y);
    context.closePath();
}

function drawBackgroundFrame(progress) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const vignette = ctx.createRadialGradient(
        canvas.width * 0.5,
        canvas.height * 0.42,
        120,
        canvas.width * 0.5,
        canvas.height * 0.52,
        canvas.width * 0.78
    );
    vignette.addColorStop(0, "rgba(255,247,243,0)");
    vignette.addColorStop(1, "rgba(15,16,28,0.3)");

    if (scene.image) {
        const scale = 1.02 + easeInOutSine(progress) * 0.06;
        const cropWidth = canvas.width / scale;
        const cropHeight = canvas.height / scale;
        const driftX = (scene.focus.x - 0.5) * 110 * easeInOutSine(progress);
        const driftY = (scene.focus.y - 0.5) * 130 * easeInOutSine(progress);
        const sx = clamp(scene.image.width * scene.focus.x - cropWidth / 2 - driftX, 0, scene.image.width - cropWidth);
        const sy = clamp(scene.image.height * scene.focus.y - cropHeight / 2 - driftY, 0, scene.image.height - cropHeight);
        ctx.drawImage(scene.image, sx, sy, cropWidth, cropHeight, 0, 0, canvas.width, canvas.height);
    } else {
        ctx.fillStyle = "#f7f0e2";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    }

    ctx.fillStyle = "rgba(255, 235, 244, 0.12)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = vignette;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const glow = ctx.createRadialGradient(
        canvas.width * scene.focus.x,
        canvas.height * scene.focus.y,
        12,
        canvas.width * scene.focus.x,
        canvas.height * scene.focus.y,
        280
    );
    glow.addColorStop(0, "rgba(255,232,190,0.55)");
    glow.addColorStop(1, "rgba(255,232,190,0)");
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
}

function characterState(character, progress) {
    const arrival = clamp(progress / character.speed, 0, 1);
    const eased = easeOutCubic(arrival);
    const holdProgress = clamp((progress - character.speed) / 0.2, 0, 1);
    const targetX = scene.focus.x + (character.side === "left" ? -0.095 : 0.102);
    const targetY = scene.focus.y + 0.03;
    const x = character.start.x + (targetX - character.start.x) * eased;
    const y = character.start.y + (targetY - character.start.y) * eased - Math.sin(progress * 36 + targetX * 10) * character.bounce * (1 - holdProgress * 0.7);
    return { x, y, arrival, holdProgress };
}

function drawCharacter(character, progress) {
    const state = characterState(character, progress);
    const px = state.x * canvas.width;
    const py = state.y * canvas.height;
    const scale = canvas.width * 0.00082 * character.scale;
    const squeeze = 1 - state.holdProgress * 0.06;
    const lean = character.side === "left" ? 0.08 : -0.08;
    const headBob = Math.sin(progress * 10 + character.scale * 4) * 2;

    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(lean * (1 - state.holdProgress * 0.5));
    ctx.scale(scale, scale);

    ctx.fillStyle = "rgba(0,0,0,0.14)";
    ctx.beginPath();
    ctx.ellipse(0, 156, 92, 22, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.save();
    ctx.scale(1, squeeze);

    ctx.fillStyle = character.colorMain;
    roundRect(ctx, -74, -32, 148, 142, 42);
    ctx.fill();

    ctx.fillStyle = character.colorAccent;
    roundRect(ctx, -54, -6, 108, 92, 28);
    ctx.fill();

    ctx.fillStyle = character.colorHair;
    ctx.beginPath();
    ctx.arc(0, -86 + headBob, 68, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#ffe9df";
    ctx.beginPath();
    ctx.arc(0, -90 + headBob, 54, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = character.colorHair;
    ctx.beginPath();
    ctx.arc(-44, -104 + headBob, 15, 0, Math.PI * 2);
    ctx.arc(44, -104 + headBob, 15, 0, Math.PI * 2);
    ctx.fill();

    if (character.key === "kepochka") {
        ctx.fillStyle = "#1e75d9";
        roundRect(ctx, -56, -138 + headBob, 112, 26, 12);
        ctx.fill();
        ctx.beginPath();
        ctx.ellipse(28, -120 + headBob, 44, 14, -0.15, 0, Math.PI * 2);
        ctx.fill();
    }

    ctx.fillStyle = "#36232a";
    ctx.beginPath();
    ctx.arc(-16, -96 + headBob, 4.5, 0, Math.PI * 2);
    ctx.arc(16, -96 + headBob, 4.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "#d66b8f";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.arc(0, -74 + headBob, 16, 0.18, Math.PI - 0.18);
    ctx.stroke();

    ctx.strokeStyle = character.colorArms;
    ctx.lineCap = "round";
    ctx.lineWidth = 16;
    const armReach = 50 + state.holdProgress * 50;
    const armLift = 4 + state.holdProgress * 18;
    if (character.side === "left") {
        ctx.beginPath();
        ctx.moveTo(-64, 8);
        ctx.quadraticCurveTo(armReach * 0.2, -armLift, armReach, -14);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(-58, 42);
        ctx.quadraticCurveTo(armReach * 0.15, 38, armReach - 6, 42);
        ctx.stroke();
    } else {
        ctx.beginPath();
        ctx.moveTo(64, 8);
        ctx.quadraticCurveTo(-armReach * 0.2, -armLift, -armReach, -14);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(58, 42);
        ctx.quadraticCurveTo(-armReach * 0.15, 38, -armReach + 6, 42);
        ctx.stroke();
    }

    ctx.strokeStyle = character.colorHair;
    ctx.lineWidth = 18;
    ctx.beginPath();
    ctx.moveTo(-26, 110);
    ctx.lineTo(-24, 162);
    ctx.moveTo(26, 110);
    ctx.lineTo(24, 162);
    ctx.stroke();

    ctx.restore();
    ctx.restore();
}

function drawHugAura(progress) {
    const hugStart = 0.28;
    const hugStrength = clamp((progress - hugStart) / 0.24, 0, 1);
    const focusX = scene.focus.x * canvas.width;
    const focusY = scene.focus.y * canvas.height;

    if (hugStrength > 0) {
        const glow = ctx.createRadialGradient(focusX, focusY, 12, focusX, focusY, 220);
        glow.addColorStop(0, `rgba(255, 244, 224, ${0.66 * hugStrength})`);
        glow.addColorStop(0.5, `rgba(255, 182, 206, ${0.18 * hugStrength})`);
        glow.addColorStop(1, "rgba(255, 182, 206, 0)");
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    }

    for (let i = 0; i < 14; i += 1) {
        const seed = i / 14;
        const local = (progress * 0.8 + seed) % 1;
        const pulse = local < 0.5 ? local / 0.5 : (1 - local) / 0.5;
        const opacity = pulse * 0.55 * clamp((progress - 0.12) / 0.2, 0, 1);
        if (opacity <= 0.02) {
            continue;
        }
        const angle = seed * Math.PI * 2 + progress * 1.7;
        const radius = 50 + pulse * 130 + Math.sin(progress * 4 + seed * 12) * 10;
        drawHeart(
            focusX + Math.cos(angle) * radius,
            focusY - 40 + Math.sin(angle) * radius * 0.55,
            11 + pulse * 10,
            `rgba(255, ${Math.round(140 + seed * 90)}, ${Math.round(185 + seed * 40)}, ${opacity})`
        );
    }
}

function drawHeart(x, y, size, fill) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size / 24, size / 24);
    ctx.beginPath();
    ctx.moveTo(0, 8);
    ctx.bezierCurveTo(0, -2, -14, -8, -14, 4);
    ctx.bezierCurveTo(-14, 12, -5, 18, 0, 24);
    ctx.bezierCurveTo(5, 18, 14, 12, 14, 4);
    ctx.bezierCurveTo(14, -8, 0, -2, 0, 8);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.restore();
}

function drawFocusMarker() {
    const x = scene.focus.x * canvas.width;
    const y = scene.focus.y * canvas.height;
    ctx.save();
    ctx.strokeStyle = "rgba(255,255,255,0.92)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(x, y, 18, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x - 28, y);
    ctx.lineTo(x + 28, y);
    ctx.moveTo(x, y - 28);
    ctx.lineTo(x, y + 28);
    ctx.stroke();
    ctx.fillStyle = "rgba(255, 110, 175, 0.92)";
    ctx.beginPath();
    ctx.arc(x, y, 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
}

function drawCaption(progress) {
    const opacity = clamp((progress - 0.12) / 0.16, 0, 1) * clamp((1 - progress) / 0.12, 0, 1);
    if (opacity <= 0) {
        return;
    }

    ctx.save();
    ctx.globalAlpha = opacity;
    ctx.fillStyle = "rgba(22, 20, 34, 0.5)";
    roundRect(ctx, 52, 58, 448, 104, 28);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "700 34px system-ui, sans-serif";
    ctx.fillText("Мита и друзья бегут обнимать", 80, 103);
    ctx.font = "500 24px system-ui, sans-serif";
    ctx.fillStyle = "rgba(255,255,255,0.86)";
    ctx.fillText("своего любимого ребёночка", 80, 140);
    ctx.restore();
}

function renderFrame(progress, showFocus = true) {
    drawBackgroundFrame(progress);
    drawCaption(progress);
    CHARACTERS.forEach((character) => drawCharacter(character, progress));
    drawHugAura(progress);
    if (showFocus) {
        drawFocusMarker();
    }
}

function animationLoop(now) {
    if (scene.isRecording) {
        requestAnimationFrame(animationLoop);
        return;
    }
    const elapsed = ((now - scene.timeOffset) % 8000) / 8000;
    renderFrame(elapsed, true);
    requestAnimationFrame(animationLoop);
}

function updateFocusFromPointer(event) {
    const rect = canvas.getBoundingClientRect();
    const x = clamp((event.clientX - rect.left) / rect.width, 0.06, 0.94);
    const y = clamp((event.clientY - rect.top) / rect.height, 0.12, 0.92);
    scene.focus = { x, y };
    updateBadge();
}

canvas.addEventListener("pointerdown", (event) => {
    scene.draggingFocus = true;
    updateFocusFromPointer(event);
    setStatus("Точка объятий сохранена. Теперь можно скачать видео.");
});

canvas.addEventListener("pointermove", (event) => {
    if (!scene.draggingFocus) {
        return;
    }
    updateFocusFromPointer(event);
});

window.addEventListener("pointerup", () => {
    scene.draggingFocus = false;
});

resetFocusBtn.addEventListener("click", () => {
    scene.focus = { x: 0.63, y: 0.72 };
    updateBadge();
    setStatus("Точка объятий сброшена к рекомендованному положению.");
});

useDemoBtn.addEventListener("click", () => {
    const demo = generateDemoImage();
    demo.addEventListener("load", () => {
        scene.image = demo;
        setStatus("Демо-кадр загружен. Можно двигать точку объятий и тестировать экспорт.");
    }, { once: true });
});

photoInput.addEventListener("change", (event) => {
    const [file] = event.target.files || [];
    if (!file) {
        return;
    }

    const reader = new FileReader();
    reader.addEventListener("load", () => {
        const image = new Image();
        image.addEventListener("load", () => {
            scene.image = image;
            setStatus("Фотография загружена. Кликните по ребёнку в зоне объятий для точной постановки сцены.");
        }, { once: true });
        image.src = reader.result;
    }, { once: true });
    reader.readAsDataURL(file);
});

async function recordVideo() {
    if (!scene.image) {
        setStatus("Сначала загрузите фотографию или включите демо-кадр.");
        return;
    }

    if (typeof MediaRecorder === "undefined") {
        setStatus("В этом браузере запись canvas в видео не поддерживается.");
        return;
    }

    if (scene.downloadUrl) {
        URL.revokeObjectURL(scene.downloadUrl);
        scene.downloadUrl = null;
    }

    scene.isRecording = true;
    downloadVideoBtn.disabled = true;
    downloadLink.hidden = true;
    setStatus("Рендерим видео... Это занимает несколько секунд.");

    const stream = canvas.captureStream(30);
    const mimeType = MediaRecorder.isTypeSupported("video/webm;codecs=vp9")
        ? "video/webm;codecs=vp9"
        : "video/webm";
    const recorder = new MediaRecorder(stream, { mimeType });
    const chunks = [];

    recorder.addEventListener("dataavailable", (event) => {
        if (event.data.size > 0) {
            chunks.push(event.data);
        }
    });

    const stopPromise = new Promise((resolve) => {
        recorder.addEventListener("stop", resolve, { once: true });
    });

    recorder.start();

    const fps = 30;
    const totalFrames = 8 * fps;
    for (let frame = 0; frame < totalFrames; frame += 1) {
        const progress = frame / totalFrames;
        renderFrame(progress, false);
        await new Promise((resolve) => setTimeout(resolve, 1000 / fps));
    }

    recorder.stop();
    await stopPromise;

    const blob = new Blob(chunks, { type: mimeType });
    const url = URL.createObjectURL(blob);
    scene.downloadUrl = url;
    downloadLink.href = url;
    downloadLink.hidden = false;
    downloadLink.click();
    setStatus("Видео готово. Если скачивание не началось автоматически, используйте ссылку под превью.");
    scene.isRecording = false;
    downloadVideoBtn.disabled = false;
}

downloadVideoBtn.addEventListener("click", recordVideo);

const demoImage = generateDemoImage();
demoImage.addEventListener("load", () => {
    scene.image = demoImage;
    updateBadge();
    setStatus("Демо-кадр уже загружен. Можно заменить его своей фотографией и сразу создать видео.");
    requestAnimationFrame(animationLoop);
}, { once: true });
