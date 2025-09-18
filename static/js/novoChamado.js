// SPINNER
    const form = document.getElementById('login-form');
    const spinner = document.getElementById('spinner-overlay');

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      spinner.style.display = 'flex';
      requestAnimationFrame(() => {
        setTimeout(() => {
          form.submit();
        }, 3000);
      });
    });
    

// TEMA
    (function(){
      const THEMES = {
        blue: {
          '--bg1':'#0f2027','--bg2':'#203a43','--bg3':'#2c5364','--bg4':'#0d1b2a',
          '--accent':'#17e6d0','--accent-text':'#012','--card-bg':'rgba(11,29,35,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        purple: {
          '--bg1':'#16001b','--bg2':'#290036','--bg3':'#1a021f','--bg4':'#2b0022ff',
          '--accent':'#5a003ed7','--accent-text':'#fff','--card-bg':'rgba(30,10,30,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        green: {
          '--bg1':'#002424','--bg2':'#003028ff','--bg3':'#144d45ff','--bg4':'#00300fff',
          '--accent':'#00a078ff','--accent-text':'#013','--card-bg':'rgba(2,30,26,0.62)','--input-bg':'rgba(255,255,255,0.04)'
        },
        sunset: {
          '--bg1':'#636363ff','--bg2':'#616161e1','--bg3':'#c5c5c5e8','--bg4':'#777777ff',
          '--accent':'#4d4d4dff','--accent-text':'#ffffffff','--card-bg':'rgba(40, 18, 10, 0.93)','--input-bg':'rgba(92, 92, 92, 0.23)'
        },
        dark: {
          '--bg1':'#07090cff','--bg2':'#191a1dff','--bg3':'#282e2eff','--bg4':'#080b0cff',
          '--accent':'#d1d1d1','--accent-text':'#02102b','--card-bg':'rgba(8,12,14,0.66)','--input-bg':'rgba(255,255,255,0.03)'
        }
      };

      const root = document.documentElement;
      const themeToggle = document.getElementById('themeToggle');
      const panel = document.getElementById('themePanel');

      function applyTheme(name){
        const theme = THEMES[name];
        if(!theme) return;
        Object.keys(theme).forEach(varName => {
          root.style.setProperty(varName, theme[varName]);
        });
        localStorage.setItem('site-theme', name);
      }

      // Carrega tema salvo
      const saved = localStorage.getItem('site-theme') || 'blue';
      applyTheme(saved);

      // Abre/fecha painel
      themeToggle.addEventListener('click', () => {
        panel.classList.toggle('open');
        panel.setAttribute('aria-hidden', !panel.classList.contains('open'));
      });

      // Fecha ao clicar fora
      document.addEventListener('click', (e) => {
        if(!panel.contains(e.target) && !themeToggle.contains(e.target)){
          panel.classList.remove('open');
          panel.setAttribute('aria-hidden','true');
        }
      });

      // Clica no swatch
      document.querySelectorAll('.theme-swatch').forEach(el => {
        el.addEventListener('click', () => {
          const t = el.dataset.theme;
          applyTheme(t);
          el.animate([{ transform: 'scale(0.92)' }, { transform: 'scale(1)' }], { duration:160 });
        });
      });

    })();


// FECHAR POPUS
function fecharPopups() {
  document.getElementById("helpPopup").style.display = "none";
  document.getElementById("avisoPopup").style.display = "none";
}


// Botão de ajuda
document.getElementById("helpBtn").addEventListener("click", function(event) {
  event.stopPropagation(); // Impede o clique de fechar imediatamente o popup
  const helpPopup = document.getElementById("helpPopup");
  const avisoPopup = document.getElementById("avisoPopup");

  // Fecha o outro popup
  avisoPopup.style.display = "none";

  // Alterna visibilidade da ajuda
  helpPopup.style.display = helpPopup.style.display === "block" ? "none" : "block";
});

// Botão de aviso
document.getElementById("avisoBtn").addEventListener("click", function(event) {
  event.stopPropagation();
  const helpPopup = document.getElementById("helpPopup");
  const avisoPopup = document.getElementById("avisoPopup");

  helpPopup.style.display = "none";

  // Alterna visibilidade do aviso
  avisoPopup.style.display = avisoPopup.style.display === "block" ? "none" : "block";
});

// Fechar popups ao clicar fora
document.addEventListener("click", function(event) {
  const helpBtn = document.getElementById("helpBtn");
  const avisoBtn = document.getElementById("avisoBtn");
  const helpPopup = document.getElementById("helpPopup");
  const avisoPopup = document.getElementById("avisoPopup");

  const isClickInsideHelp = helpBtn.contains(event.target) || helpPopup.contains(event.target);
  const isClickInsideAviso = avisoBtn.contains(event.target) || avisoPopup.contains(event.target);

  if (!isClickInsideHelp && !isClickInsideAviso) {
    fecharPopups();
  }
});



//SOBREPOSIÇÃO GUIA
document.addEventListener("DOMContentLoaded", function () {
  const helpBtn = document.getElementById("helpBtn");
  const helpPopup = document.getElementById("helpPopup");
  const helpOverlay = document.getElementById("helpOverlay");

  helpBtn.addEventListener("click", () => {
    helpPopup.style.display = "block";
    helpOverlay.classList.remove("hidden");
  });

  helpOverlay.addEventListener("click", () => {
    helpPopup.style.display = "none";
    helpOverlay.classList.add("hidden");
  });
});

function fecharGuia() {
    document.getElementById('helpPopup').style.display = "none";
    document.getElementById('helpOverlay').classList.add('hidden');
}


//SOBREPOSIÇÃO AVISO
document.addEventListener("DOMContentLoaded", function () {
  // Aviso
  const avisoBtn = document.getElementById("avisoBtn");
  const avisoPopup = document.getElementById("avisoPopup");
  const avisoOverlay = document.getElementById("avisoOverlay");

  avisoBtn.addEventListener("click", () => {
    avisoPopup.style.display = "block";
    avisoOverlay.classList.remove("hidden");
  });

  avisoOverlay.addEventListener("click", () => {
    avisoPopup.style.display = "none";
    avisoOverlay.classList.add("hidden");
  });
});


function fecharAviso() {
  document.getElementById('avisoPopup').style.display = "none";
  document.getElementById('avisoOverlay').classList.add('hidden');
}

// DICIONARIO
// document.addEventListener("DOMContentLoaded", () => {
//   const palavrasProibidas = [
//                             "sexo", "pornô", "pornografia", "pênis", "vagina", "boquete", "buceta", "xereca", "xota",
//                             "gozar", "gozada", "pau", "rola", "foder", "foda", "fodas", "fudido", "fudida", "transar",
//                             "masturbação", "punheta", "siririca", "anal", "oral", "safado", "safada", "tesão", "tarado", "tarada",
//                             "bunda", "rabo", "rabeta", "suruba", "orgasmo", "putaria", "pelado", "pelada", "nudismo", "nude", "nudes",

//                             "idiota", "imbecil", "burro", "otário", "otaria", "arrombado", "arrombada",
//                             "desgraçado", "desgraçada", "filho da puta", "filha da puta", "fdp", "escroto", "escrota",
//                             "besta", "merda", "bosta", "porra", "caralho", "cacete", "vai se foder", "vai tomar no cu",
//                             "corno", "corna", "vagabunda", "vagabundo", "canalha", "nojento", "nojenta",

//                             "preto", "preto imundo", "macaco", "viadinho", "veado", "bicha", "boiola", "gorda", "gordo",
//                             "aleijado", "retardado", "mongol", "tardado", "deficiente", "aleijada", "maluco", "louco",
//                             "vadia", "puta", "crioulo", "nêgo", "neguinho", "neguinha", "favelado", "pobre de merda",

//                             "f0da", "f0der", "f0dase", "f*da", "f*dase", "p0rra", "c@ralho", "v@gina", "p3nis", "b*sta",
//                             "vsf", "vai se ferrar", "vai se lascar", "vai pra merda", "vai à merda", "toma no c*", "pau no cu",
//                             ]
//   const form = document.querySelector("#login-form");
//   const descricao = document.querySelector("#descricao");

//   form.addEventListener("submit", (e) => {
//     const texto = descricao.value.toLowerCase();

//     const encontrou = palavrasProibidas.some(palavra => texto.includes(palavra));
//     if (encontrou) {
//       alert("A descrição contém palavras não permitidas. Por favor, revise o texto.");
//       e.preventDefault(); // bloqueia envio do formulário
//     }
//   });
// });