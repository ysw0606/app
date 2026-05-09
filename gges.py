import streamlit as st
import streamlit.components.v1 as components

# 1. 페이지 레이아웃 최적화
st.set_page_config(
    page_title="Vibe FPS 3D",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. 스타일링: 여백 제거 및 캔버스 가득 채우기
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp { background-color: #ffffff; }
    iframe { width: 100%; height: 85vh; border: none; border-radius: 15px; }
    </style>
""", unsafe_allow_html=True)

# 3. 게임 소스 코드
game_source = """
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@800&display=swap" rel="stylesheet">
    <style>
        body { margin: 0; overflow: hidden; font-family: 'JetBrains Mono', monospace; background: #f0f0f0; }
        #ui-layer { position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 10; }
        .interactive { pointer-events: all; }
        
        .overlay { position: absolute; width: 100%; height: 100%; background: white; 
                    display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 20; }
        
        #crosshair { position: absolute; top: 50%; left: 50%; width: 14px; height: 14px; 
                     border: 2px solid #ff4b4b; border-radius: 50%; transform: translate(-50%, -50%); }
        
        #hud { position: absolute; bottom: 30px; left: 30px; color: #000; }
        
        .btn { padding: 15px 50px; font-size: 1.5rem; font-weight: 800; border: 4px solid #000; 
               background: white; cursor: pointer; transition: 0.2s; }
        .btn:hover { background: #000; color: #fff; }

        #damage-flash { position: absolute; width: 100%; height: 100%; background: rgba(255,0,0,0.3); opacity: 0; pointer-events: none; transition: 0.1s; }
    </style>
</head>
<body>
    <div id="damage-flash"></div>
    <div id="ui-layer">
        <div id="crosshair"></div>
        <div id="hud">
            <div id="weapon-name" style="font-size: 1.2rem;">AUTO-RIFLE (1)</div>
            <div style="font-size: 2.5rem; font-weight: 900;">HP <span id="hp">100</span> | <span id="score">0</span> / 5</div>
        </div>

        <div id="start-menu" class="overlay interactive">
            <h1 style="font-size: 5rem; margin-bottom: 10px;">VIBE 3D</h1>
            <p style="margin-bottom: 30px;">WASD: Move | Mouse: Aim & Shoot | ESC: Unlock Mouse</p>
            <button class="btn" onclick="requestStart()">CONNECT MISSION</button>
        </div>
    </div>

    <script>
        let scene, camera, renderer, ai, aiOutline;
        let isPlaying = false;
        let score = 0, hp = 100;
        let moveForward = false, moveBackward = false, moveLeft = false, moveRight = false;

        // 게임 시작 함수
        function requestStart() {
            document.getElementById('start-menu').style.display = 'none';
            document.body.requestPointerLock();
            isPlaying = true;
            animate(); // 루프 시작
        }

        // 초기화
        function init() {
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0xffffff);
            
            camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.y = 1.6;
            camera.rotation.order = 'YXZ';

            renderer = new THREE.WebGLRenderer({ antialias: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            document.body.appendChild(renderer.domElement);

            // 조명
            scene.add(new THREE.AmbientLight(0xffffff, 0.8));
            const light = new THREE.DirectionalLight(0xffffff, 0.5);
            light.position.set(10, 20, 10);
            scene.add(light);

            // 바닥
            const grid = new THREE.GridHelper(200, 50, 0x000000, 0xdddddd);
            scene.add(grid);

            // AI 생성
            const aiGroup = new THREE.Group();
            const body = new THREE.Mesh(new THREE.BoxGeometry(1.2, 2.2, 1.2), new THREE.MeshStandardMaterial({color: 0x000000}));
            const outline = new THREE.Mesh(new THREE.BoxGeometry(1.3, 2.3, 1.3), new THREE.MeshBasicMaterial({color: 0xff4b4b, side: THREE.BackSide}));
            aiGroup.add(body, outline);
            aiGroup.position.set(0, 1.1, -15);
            scene.add(aiGroup);
            ai = aiGroup;

            // 이벤트 리스너
            document.addEventListener('keydown', e => handleKey(e.code, true));
            document.addEventListener('keyup', e => handleKey(e.code, false));
            document.addEventListener('mousemove', handleMouseMove);
            document.addEventListener('mousedown', shoot);
            
            renderer.render(scene, camera); // 첫 프레임 렌더링
        }

        function handleKey(code, isDown) {
            if(code === 'KeyW') moveForward = isDown;
            if(code === 'KeyS') moveBackward = isDown;
            if(code === 'KeyA') moveLeft = isDown;
            if(code === 'KeyD') moveRight = isDown;
            if(code === 'Digit1') document.getElementById('weapon-name').innerText = "MACHINE GUN (1)";
            if(code === 'Digit2') document.getElementById('weapon-name').innerText = "PISTOL (2)";
            if(code === 'Digit3') document.getElementById('weapon-name').innerText = "SNIPER (3)";
        }

        function handleMouseMove(e) {
            if (document.pointerLockElement === document.body && isPlaying) {
                camera.rotation.y -= e.movementX * 0.002;
                camera.rotation.x = Math.max(-1.5, Math.min(1.5, camera.rotation.x - e.movementY * 0.002));
            }
        }

        function shoot() {
            if(!isPlaying || document.pointerLockElement !== document.body) return;
            
            const raycaster = new THREE.Raycaster();
            const dir = new THREE.Vector3();
            camera.getWorldDirection(dir);
            raycaster.set(camera.position, dir);

            const hits = raycaster.intersectObjects(ai.children);
            if(hits.length > 0) {
                score++;
                document.getElementById('score').innerText = score;
                ai.position.set((Math.random()-0.5)*30, 1.1, (Math.random()-0.5)*30);
                if(score >= 5) {
                    alert("VICTORY! 5 ROUNDS CLEARED.");
                    location.reload();
                }
            }
        }

        function animate() {
            if(!isPlaying) return;
            requestAnimationFrame(animate);

            // 이동 로직
            const speed = 0.15;
            const dir = new THREE.Vector3();
            camera.getWorldDirection(dir);
            dir.y = 0; dir.normalize();
            const side = new THREE.Vector3().crossVectors(new THREE.Vector3(0,1,0), dir).normalize();

            if(moveForward) camera.position.addScaledVector(dir, speed);
            if(moveBackward) camera.position.addScaledVector(dir, -speed);
            if(moveLeft) camera.position.addScaledVector(side, speed);
            if(moveRight) camera.position.addScaledVector(side, -speed);

            // AI 추격 및 공격
            const aiDir = new THREE.Vector3().subVectors(camera.position, ai.position).normalize();
            ai.position.x += aiDir.x * 0.05;
            ai.position.z += aiDir.z * 0.05;
            ai.lookAt(camera.position.x, 1.1, camera.position.z);

            if(Math.random() < 0.01) { // 1% 확률로 플레이어 피격
                hp -= 2;
                document.getElementById('hp').innerText = hp;
                document.getElementById('damage-flash').style.opacity = "1";
                setTimeout(() => document.getElementById('damage-flash').style.opacity = "0", 50);
                if(hp <= 0) { alert("FAILED"); location.reload(); }
            }

            renderer.render(scene, camera);
        }

        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        init();
    </script>
</body>
</html>
"""

# 4. Streamlit 실행 (높이를 800으로 설정하여 캔버스 확보)
components.html(game_source, height=800, scrolling=False)
